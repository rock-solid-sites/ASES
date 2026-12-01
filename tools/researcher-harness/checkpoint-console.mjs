// Experimental Codex Cloud integration for the existing P3 controller.
const oid = value => typeof value === "string" && /^[0-9a-f]{40}$/.test(value);
const ref = value => typeof value === "string" && value.split("/").every(
  part => /^[A-Za-z0-9_-]+$/.test(part),
);
const path = value => typeof value === "string" && value.length <= 400 && value.split("/").every(
  part => part !== "." && part !== ".." && /^[A-Za-z0-9_. ()+-]+$/.test(part),
);
const entry = value => value === null || (
  ["100644", "100755"].includes(value?.mode) && oid(value.sha)
);
const withinScope = (changes, paths) => Array.isArray(changes) && changes.length > 0 &&
  changes.length <= 64 && changes.every((change, i) =>
    path(change?.path) && paths.includes(change.path) &&
    entry(change.before) && entry(change.after) &&
    JSON.stringify(change.before) !== JSON.stringify(change.after) &&
    (i === 0 || changes[i - 1].path < change.path),
  );

function encodePosition(position) {
  if (!position || typeof position !== "object") return null;
  const { question, reasoning, next, rejected } = position;
  const summary = { question, reasoning, next };
  if (Object.hasOwn(position, "rejected")) summary.rejected = rejected;
  if (Object.keys(position).length !== Object.keys(summary).length ||
      Object.values(summary).some(value => typeof value !== "string" || !value.trim())) return null;
  const text = JSON.stringify(summary, null, 2);
  return text.length <= 2000 ? text : null;
}

function receipt(result, intent, transferHead, position) {
  const identity = { operation: "checkpoint", status: result.status, commit: intent.commit, tree: intent.tree };
  if (result.status === "complete") {
    return { ...identity, receiptId: result.receiptId, ...(position && { position }) };
  }
  return { ...result, ...identity, ...(transferHead && { transferHead }), ...(position && { position }) };
}

function retainedIntent(records, scope, approval) {
  if (!Array.isArray(records?.items) || records.truncated || records.next ||
      records.next_cursor || records.hasMore || records.items.some(
        item => typeof item?.id !== "string" || typeof item.body !== "string",
      )) throw Error("incomplete-comment-collection");
  const key = [scope.issueId, scope.repository, scope.branch, approval.commit].join(":");
  const mark = `RSRH-CHECKPOINT intent ${key}\n`;
  const matches = records.items.filter(item => item.body.startsWith(mark));
  if (matches.length === 0) return null;
  if (matches.length !== 1) throw Error("checkpoint-record-conflict");
  const { id, body } = matches[0];
  const split = body.indexOf("\n", mark.length);
  try {
    const [repository, branch, issueId, base, commit, tree, files] = JSON.parse(body.slice(mark.length, split));
    const resume = body.slice(split + 1);
    const position = JSON.parse(resume);
    const fromPair = pair => pair === null ? null : { mode: pair[0], sha: pair[1] };
    const changes = files.map(([name, before, after]) => ({
      path: name, before: fromPair(before), after: fromPair(after),
    }));
    if (repository === scope.repository && branch === scope.branch && issueId === scope.issueId &&
        base === approval.base && commit === approval.commit && oid(tree) &&
        withinScope(changes, scope.paths) && encodePosition(position) === resume) {
      return { id, intent: { repository, branch, issueId, base, commit, tree, changes }, resume, position };
    }
  } catch {
    // Malformed or conflicting records cannot supply a recovery position.
  }
  throw Error("checkpoint-record-conflict");
}

// scope, approval, io and mode are supplied by the trusted caller. The request
// carries data only. After an uncertain attempt, the researcher uses recover.
// Only the caller may select resume-pointer after reconciling the prior attempt.
export async function researcherCheckpoint({ scope, approval, request, mode = "start" }, io, checkpoint) {
  const stop = (status, phase, reason, observed = {}) => ({
    operation: "checkpoint", status, phase, reason, commit: approval?.commit, ...observed,
  });
  const starting = mode === "start";
  if (!["start", "recover", "resume-pointer"].includes(mode) ||
      !scope || !/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(scope.repository) ||
      !ref(scope.branch) || !ref(scope.transferBranch) || scope.branch === scope.transferBranch ||
      typeof scope.issueId !== "string" || !/^[0-9a-f-]{36}$/.test(scope.issueId) ||
      !Array.isArray(scope.paths) || !scope.paths.length || !scope.paths.every(path) ||
      !oid(approval?.base) || !oid(approval?.commit) || approval.base === approval.commit ||
      request?.commit !== approval.commit ||
      Object.keys(request).sort().join(",") !== (starting ? "commit,position" : "commit")) {
    return stop("blocked", "validation", "request-or-approval-mismatch");
  }

  if (!starting) {
    let retained;
    try {
      retained = retainedIntent(await io.listComments(), scope, approval);
      if (!retained) {
        const [head, transferHead] = await Promise.all([io.getRef(), io.getTransferRef()]);
        return stop("partial", "reconcile", "no-verified-intent", { head, transferHead });
      }
    } catch (error) {
      const reason = ["incomplete-comment-collection", "checkpoint-record-conflict"].includes(error?.message)
        ? error.message : "observation-unavailable";
      return stop("blocked", "reconcile", reason);
    }
    const { intent, resume, position, id } = retained;
    const result = await checkpoint({ ...intent, resume }, intent, io, mode);
    return receipt(result, intent, null, result.status !== "blocked" && result.intentId === id ? position : null);
  }

  const resume = encodePosition(request.position);
  if (!resume) return stop("blocked", "validation", "invalid-position");
  let local;
  try {
    local = await io.describeCommit(approval.commit);
  } catch {
    return stop("blocked", "source", "local-commit-unavailable");
  }
  if (local?.parent !== approval.base || !oid(local.tree) || !withinScope(local.changes, scope.paths)) {
    return stop("blocked", "source", "commit-outside-approval");
  }
  const { repository, branch, issueId } = scope;
  const { tree, changes } = local;
  const intent = { repository, branch, issueId, base: approval.base, commit: approval.commit, tree, changes };
  let head, transferHead;
  try {
    [head, transferHead] = await Promise.all([io.getRef(), io.getTransferRef()]);
  } catch {
    return stop("blocked", "transfer", "observation-unavailable");
  }
  if (head !== intent.base) return stop("blocked", "transfer", "destination-head-conflict", { head, transferHead });
  if (transferHead !== intent.base && transferHead !== intent.commit) {
    return stop("blocked", "transfer", "transfer-head-conflict", { head, transferHead });
  }
  if (transferHead !== intent.commit) {
    try {
      await io.transfer(intent.commit);
    } catch {
      // The transport reply is advisory. Only the fresh ref read can settle it.
    }
    try {
      transferHead = await io.getTransferRef();
    } catch {
      transferHead = null;
    }
    if (transferHead !== intent.commit) {
      return stop("partial", "transfer", "transfer-outcome-unsettled", { head, transferHead });
    }
  }
  return receipt(await checkpoint({ ...intent, resume }, intent, io), intent, transferHead);
}

// Translate the Codex connector envelopes to the existing P3 adapter contract.
// Native Git transfers the exact commit through the authorized transfer ref.
export function codexCheckpointIO(tools, scope, connectorAdapter, { linkId, worktree }) {
  const checked = async response => {
    const value = await response;
    if (value?.isError) throw Error("connector-call-failed");
    return value;
  };
  const github = async response => ({ result: (await checked(response)).structuredContent });
  const workNotes = async response => ({ text: (await checked(response)).content?.[0]?.text });
  const toolsForP3 = {
    mcp__GitHub__fetch: args => github(tools.mcp__codex_apps__github_fetch(args)),
    mcp__GitHub__update_ref: args => github(tools.mcp__codex_apps__github_update_ref(args)),
    mcp__Work_Notes__list_comments: args => workNotes(tools.mcp__codex_apps__work_notes_list_comments(args)),
    mcp__Work_Notes__add_comment: args => workNotes(tools.mcp__codex_apps__work_notes_add_comment(args)),
  };
  const io = connectorAdapter(toolsForP3, { ...scope, linkId });
  const transferIO = connectorAdapter(toolsForP3, { ...scope, branch: scope.transferBranch, linkId });
  const quote = value => "'" + value.replaceAll("'", "'\\''") + "'";
  async function git(args) {
    const result = await tools.exec_command({
      cmd: "GIT_TERMINAL_PROMPT=0 timeout 25s git --no-replace-objects " + args.map(quote).join(" "),
      workdir: worktree, yield_time_ms: 30000, max_output_tokens: 24000,
    });
    if (result.exit_code !== 0) throw Error("git-operation-unsettled");
    return result.output;
  }
  return {
    ...io,
    getTransferRef: transferIO.getRef,
    async describeCommit(commit) {
      if (!oid(commit)) throw Error("invalid-commit");
      const [parent, tree] = (await git(["show", "-s", "--no-notes", "--no-show-signature", "--format=%P%n%T", commit, "--"])).trimEnd().split("\n");
      if (!oid(parent) || !oid(tree)) return { parent, tree, changes: [] };
      const rows = (await git([
        "diff-tree", "--no-ext-diff", "--no-textconv", "--no-commit-id", "--raw",
        "--no-abbrev", "--no-renames", "-r", "-z", parent, commit, "--",
      ])).split("\0");
      if (rows.pop() !== "" || rows.length % 2 !== 0) throw Error("incomplete-diff");
      const changes = [];
      const fromGit = (mode, sha) => mode === "000000" && /^0{40}$/.test(sha) ? null : { mode, sha };
      for (let index = 0; index < rows.length; index += 2) {
        const match = /^:(\d{6}) (\d{6}) ([0-9a-f]{40}) ([0-9a-f]{40}) [AMDT]$/.exec(rows[index]);
        if (!match) throw Error("unsupported-diff-entry");
        const [, oldMode, newMode, oldSha, newSha] = match;
        changes.push({ path: rows[index + 1], before: fromGit(oldMode, oldSha), after: fromGit(newMode, newSha) });
      }
      changes.sort((a, b) => a.path < b.path ? -1 : Number(a.path > b.path));
      return { parent, tree, changes };
    },
    transfer: commit => git([
      "push", "--porcelain", "--no-follow-tags", "--recurse-submodules=no",
      `https://github.com/${scope.repository}.git`, `${commit}:refs/heads/${scope.transferBranch}`,
    ]),
  };
}

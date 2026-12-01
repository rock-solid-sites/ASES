import assert from "node:assert/strict";
import { test } from "node:test";
import { checkpoint } from "./checkpoint.mjs";
import { researcherCheckpoint } from "./checkpoint-console.mjs";

const oid = digit => digit.repeat(40);
const scope = {
  repository: "example/research",
  branch: "qualify/checkpoint",
  transferBranch: "qualify/transfer",
  issueId: "00000000-0000-0000-0000-000000000001",
  paths: ["evidence.md"],
};
const approval = { base: oid("a"), commit: oid("b") };
const position = {
  question: "Which observation would resolve the remaining claim?",
  reasoning: "The existing evidence excludes an unconditional conclusion.",
  next: "Check the claim under the remaining assumption.",
  rejected: "Replaying the prior check leaves the assumption unresolved.",
};
const request = { commit: approval.commit, position };
const inputs = { scope, approval, request };

function fixture({ path = "evidence.md", transfer = "success" } = {}) {
  const tree = oid("c");
  const beforeTree = oid("d");
  const after = { mode: "100644", sha: oid("e") };
  const changes = [{ path, before: null, after }];
  const comments = [];
  const writes = [];
  let head = approval.base;
  let transferHead = approval.base;
  const io = {
    describeCommit: async () => ({ parent: approval.base, tree, changes }),
    getTransferRef: async () => transferHead,
    transfer: async sha => {
      writes.push(["transfer", sha]);
      if (transfer !== "unobserved") transferHead = sha;
      if (transfer !== "success") throw Error("lost transfer response");
    },
    getRef: async () => head,
    getCommit: async sha => sha === approval.commit
      ? { sha, tree: { sha: tree }, parents: [{ sha: approval.base }] }
      : { sha, tree: { sha: beforeTree } },
    getTree: async sha => ({
      sha, truncated: false, tree: sha === tree ? [{ path, type: "blob", ...after }] : [],
    }),
    updateRef: async (base, sha) => {
      assert.equal(base, head);
      writes.push(["publish", sha]);
      head = sha;
    },
    listComments: async () => ({ items: [...comments] }),
    appendComment: async body => {
      const id = String(comments.length + 1);
      comments.push({ id, body });
      writes.push(["comment", id]);
      return id;
    },
  };
  return { io, writes, comments, tree };
}

test("save transfers the caller-approved commit, then returns the P3 receipt", async () => {
  const { io, writes, tree } = fixture();
  assert.deepEqual(await researcherCheckpoint(inputs, io, checkpoint), {
    operation: "checkpoint", status: "complete", commit: approval.commit, tree, receiptId: "2",
  });
  assert.deepEqual(writes, [
    ["transfer", approval.commit], ["comment", "1"],
    ["publish", approval.commit], ["comment", "2"],
  ]);
});

test("a fresh read-only recovery restores the position without a local checkout or request body", async () => {
  const { io, writes, tree } = fixture();
  await researcherCheckpoint(inputs, io, checkpoint);
  const previousWrites = [...writes];
  const readOnly = { getRef: io.getRef, getCommit: io.getCommit, getTree: io.getTree, listComments: io.listComments };
  const restore = { scope, approval, request: { commit: approval.commit }, mode: "recover" };
  assert.deepEqual(await researcherCheckpoint(restore, readOnly, checkpoint), {
    operation: "checkpoint", status: "complete", commit: approval.commit, tree, receiptId: "2", position,
  });
  assert.deepEqual(writes, previousWrites);
});

test("researcher-supplied routing, approval or completion fields are rejected before transfer", async () => {
  for (const override of [{ branch: "main" }, { base: oid("f") }, { commit: oid("f") }, { researchComplete: true }]) {
    const result = await researcherCheckpoint({ ...inputs, request: { ...request, ...override } }, {}, checkpoint);
    assert.equal(result.status, "blocked");
    assert.equal(result.phase, "validation");
  }
});

test("a changed path outside caller scope is rejected before transfer or publication", async () => {
  const { io, writes } = fixture({ path: "unapproved.md" });
  const result = await researcherCheckpoint(inputs, io, checkpoint);
  assert.equal(result.status, "blocked");
  assert.equal(result.reason, "commit-outside-approval");
  assert.deepEqual(writes, []);
});

test("a lost transfer response proceeds only when an independent read finds the exact commit", async () => {
  const observed = fixture({ transfer: "observed" });
  assert.equal((await researcherCheckpoint(inputs, observed.io, checkpoint)).status, "complete");
  assert.equal(observed.writes.filter(([op]) => op === "transfer").length, 1);
  const unobserved = fixture({ transfer: "unobserved" });
  const result = await researcherCheckpoint(inputs, unobserved.io, checkpoint);
  assert.equal(result.status, "partial");
  assert.equal(result.reason, "transfer-outcome-unsettled");
  assert.deepEqual(unobserved.writes, [["transfer", approval.commit]]);
  const restore = { scope, approval, request: { commit: approval.commit }, mode: "recover" };
  assert.equal((await researcherCheckpoint(restore, unobserved.io, checkpoint)).status, "partial");
  assert.deepEqual(unobserved.writes, [["transfer", approval.commit]]);
});

test("a verified intent retains the active position through an interrupted publication", async () => {
  const { io, writes } = fixture();
  const getRef = io.getRef;
  const publish = io.updateRef;
  io.updateRef = async (...args) => {
    await publish(...args);
    io.getRef = async () => { throw Error("interruption"); };
  };
  assert.equal((await researcherCheckpoint(inputs, io, checkpoint)).status, "partial");
  io.getRef = getRef;
  const previousWrites = [...writes];
  const restore = { scope, approval, request: { commit: approval.commit }, mode: "recover" };
  const result = await researcherCheckpoint(restore, io, checkpoint);
  assert.equal(result.status, "partial");
  assert.equal(result.reason, "pointer-outcome-unsettled-no-auto-retry");
  assert.deepEqual(result.position, position);
  assert.deepEqual(writes, previousWrites);
  assert.equal((await researcherCheckpoint({ ...restore, mode: "resume-pointer" }, io, checkpoint)).status, "complete");
  assert.deepEqual(writes.slice(previousWrites.length), [["comment", "2"]]);
});

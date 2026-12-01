'use strict';
const fs = require('node:fs');
const digestPattern = /^sha256:[0-9a-f]{64}$/;
const versionPattern = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;

function validate(approved) {
  if (!approved || approved.schema !== 1 ||
      approved.repository !== 'colbymchenry/codegraph' ||
      approved.platform !== 'linux-x64' ||
      approved.asset !== 'codegraph-linux-x64.tar.gz' ||
      approved.signer_workflow !== 'colbymchenry/codegraph/.github/workflows/release.yml' ||
      typeof approved.version !== 'string' || !versionPattern.test(approved.version) ||
      approved.tag !== 'v'+approved.version ||
      !digestPattern.test('sha256:'+approved.sha256) ||
      !Number.isSafeInteger(approved.extraction) || approved.extraction < 1)
    throw new Error('Invalid approved CodeGraph manifest');
  return approved;
}

function compare(approved, upstream) {
  validate(approved);
  if (!upstream || typeof upstream.tag_name !== 'string' ||
      !upstream.tag_name.startsWith('v') || !versionPattern.test(upstream.tag_name.slice(1)) ||
      upstream.draft !== false || upstream.prerelease !== false || !Array.isArray(upstream.assets))
    throw new Error('Upstream stable release identity not verified');
  const assets = upstream.assets.filter(a=>a.name === approved.asset);
  const digest = assets.length === 1 && digestPattern.test(assets[0].digest) ? assets[0].digest : null;
  const expected = 'sha256:'+approved.sha256;
  const tag = upstream.tag_name;
  let kind;
  if (!digest) kind = 'unverified-asset';
  else if (tag === approved.tag) kind = digest === expected ? 'match' : 'changed-asset';
  else {
    const a = approved.version.split('.').map(BigInt), b = tag.slice(1).split('.').map(BigInt);
    const diff = b.findIndex((n,i)=>n!==a[i]);
    kind = diff >= 0 && b[diff]>a[diff] ? 'new-release' : 'older-upstream';
  }
  return {kind,tag,digest,expected,release:'https://github.com/colbymchenry/codegraph/releases/tag/'+tag};
}

async function check({github,context,core,approved}) {
  validate(approved);
  const upstream = (await github.rest.repos.getLatestRelease({owner:'colbymchenry',repo:'codegraph'})).data;
  const result = compare(approved,upstream);
  const explanation = {
    match:'Approved release matches upstream stable release and asset digest.',
    'new-release':'New stable release requires qualification; approved engine unchanged.',
    'changed-asset':'Asset changed under the same tag. Do not adopt or reuse version-only cache identity without explicit review.',
    'older-upstream':'Upstream latest is older than approved. Investigate; do not downgrade.',
    'unverified-asset':'Expected asset missing, duplicated or without a valid SHA-256 digest. No release identity verified.'
  }[result.kind];
  const status = [
    'Approved: '+approved.tag+' / '+result.expected,
    'Upstream: '+result.tag+' / '+(result.digest??'unverified asset'),
    explanation,'Release: '+result.release
  ].join('\n');
  core.info(status);
  if (context.eventName === 'issues')
    await github.rest.issues.createComment({...context.repo,issue_number:context.issue.number,body:status});
  if (result.kind === 'match') return result;
  const title = 'CodeGraph upstream release review: '+approved.tag+' → '+result.tag+' ('+result.kind+')';
  // Full identities, not shortened digest or title alone, distinguish two different events.
  const marker = '<!-- codegraph-release-review:v1 '+approved.tag+' '+result.expected+' '+result.tag+' '+(result.digest??'unverified')+' '+result.kind+' -->';
  const issues = await github.paginate(github.rest.issues.listForRepo,{...context.repo,state:'all',per_page:100});
  if (!issues.some(i=>!i.pull_request && i.user?.login==='github-actions[bot]' && typeof i.body==='string' && i.body.includes(marker))) {
    await github.rest.issues.create({...context.repo,title,body:marker+'\n'+status+
      '\nQualify the exact upstream bundle on actual Peritus research, verify cache and dispatch, and synchronize dependent recipes. No automatic adoption or deletion.'});
  } else core.info('Existing release review receipt; no duplicate.');
  if (result.kind === 'unverified-asset') throw new Error('Release asset identity could not be verified');
  return result;
}

module.exports = {validate,compare,check,readApproved:()=>validate(JSON.parse(fs.readFileSync('.github/codegraph-release.json','utf8')))};

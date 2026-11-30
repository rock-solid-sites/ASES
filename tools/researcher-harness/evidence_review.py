#!/usr/bin/env python3
"""Read-only coordinator review over actual preflight and existing source metadata."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts' / 'knowledge_index'))
from indexer import metadata
from graph_view import public_projection

SHA = re.compile(r'[0-9a-f]{40}')
PREFIX = 'https://github.com/rock-solid-sites/ASES/blob/main/'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def read_json(path):
    with open(path, 'rb') as f:
        raw = f.read((256 << 10) + 1)
    if len(raw) > 256 << 10:
        raise ValueError('input exceeds cap')
    return json.loads(raw)


def git(root, *args):
    env = dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    return subprocess.check_output(['git', '--no-replace-objects', '-C', str(root), *args],
                                   env=env, timeout=5, stderr=subprocess.PIPE)


def tree_blob(root, revision, path):
    raw = git(root, 'ls-tree', '-z', revision, '--', ':(literal)' + path)
    if not raw:
        return None
    head, tail = raw.split(b'\t', 1)
    mode, kind, blob = head.decode().split()
    if tail != path.encode() + b'\0' or mode not in ('100644', '100755') or kind != 'blob' or not SHA.fullmatch(blob):
        raise ValueError('not an exact regular file')
    return blob


def section(raw, first, last):
    lines = raw.split('\n')
    heading = ''
    for line in lines[:first]:
        if re.match(r'^#{1,6} ', line):
            heading = line[:200]
    a, b = first, last
    while a > 1 and lines[a-2].strip() and not lines[a-2].startswith(('#', '```', '~~~', '---')):
        a -= 1
    while b < len(lines) and lines[b].strip() and not lines[b].startswith(('#', '```', '~~~', '---')):
        b += 1
    if b-a >= 80 or len('\n'.join(lines[a-1:b]).encode()) > 8192:
        a, b = first, last
    return {'HeadingHint': heading, 'First': a, 'Last': b}


def inspect(args):
    if not SHA.fullmatch(args.baseline) or git(args.root, 'cat-file', '-t', args.baseline) != b'commit\n':
        raise ValueError('exact locally available comparison commit required')
    run = subprocess.run([str(Path(args.console).resolve()), str(args.root), str(args.packet)],
                         capture_output=True, timeout=180)
    report = json.loads(run.stdout)
    if run.returncode != 0 or report['Preparation'] != 'mechanically-checked' or report['Execution'] != 'not-authorized-by-console':
        raise ValueError('preflight blocked; inspect original console report')
    issues, items, notices, edges, navigation = [], [], [], [], []
    if len(args.navigation) > 12:
        raise ValueError('too many navigation inputs; narrow scope')
    if tree_blob(args.root, args.baseline, 'skills/current/README.md') != report['IndexBlob']:
        issues.append('skill index differs at comparison baseline')
    for skill in report['Skills']:
        if tree_blob(args.root, args.baseline, 'skills/current/' + skill['Name'] + '/SKILL.md') != skill['Blob']:
            issues.append('skill differs at comparison baseline: ' + skill['Name'])
    for i, x in enumerate(report['Evidence']):
        raw = git(args.root, 'cat-file', 'blob', x['Blob']).decode()
        fm, warning = metadata(raw.replace('\r\n', '\n').replace('\r', '\n'))
        base = tree_blob(args.root, args.baseline, x['Path'])
        status, authority = fm.get('status'), fm.get('authority')
        if not isinstance(status, str):
            status = 'unspecified'
        if not isinstance(authority, str):
            authority = 'unspecified'
        historic = status.lower() in ('historical', 'deprecated', 'archived', 'superseded') or x['Path'].startswith('docs/historical/')
        replacements = fm.get('superseded_by', [])
        governing = status in ('Active', 'Validated') and authority == 'Canonical' and not historic and not replacements and not warning and base == x['Blob']
        if x['Kind'] == 'method':
            allowed = ['governing'] if governing else []
        elif historic or replacements or base != x['Blob']:
            allowed = ['historical']
        elif warning or status not in ('Active', 'Validated', 'Experimental', 'Draft'):
            allowed = ['context-only']
        elif status == 'Draft' or fm.get('document_type') == 'Research Protocol':
            allowed = ['prospective'] if x['Kind'] == 'limit' else ['context-only']
        else:
            allowed = ['scoped']
        if not allowed:
            issues.append(f'evidence {i}: governing source not eligible at selected baseline')
        items.append(dict(ID=str(i), Evidence=x, Status=status, Authority=authority, MetadataWarning=warning,
                          BaselineBlob=base, Supersedes=fm.get('supersedes', []), SupersededBy=replacements,
                          AllowedUses=allowed, PassageHint=section(raw, x['First'], x['Last'])))
    coverage = []
    if args.index:
        db = Path(args.index).resolve(strict=True)
        projection = public_projection(db)
        paths = {x['Evidence']['Path'] for x in items}
        id_paths = {n['id']: unquote(n['source_uri'][len(PREFIX):]) for n in projection['nodes'] if n['source_uri'].startswith(PREFIX) and unquote(n['source_uri'][len(PREFIX):]) in paths}
        ids = set(id_paths)
        with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as con:
            for item in items:
                x = item['Evidence']
                data = git(args.root, 'cat-file', 'blob', x['Blob']).decode()
                expected = hashlib.sha256(data.replace('\r\n', '\n').replace('\r', '\n').encode()).hexdigest()
                matches = []
                for identifier in sorted(k for k, p in id_paths.items() if p == x['Path']):
                    row = con.execute('SELECT source_revision FROM nodes WHERE id=? AND visibility=?', (identifier, 'public')).fetchone()
                    if row:
                        matches.append({'ID': identifier, 'DigestMatches': row[0] == expected})
                coverage.append({'EvidenceID': item['ID'], 'Nodes': matches})
        for e in projection['edges']:
            if (e['from'] in ids or e['to'] in ids) and (e['relation'] in ('supersedes', 'challenges') or e['assessment'] == 'disputed'):
                edges.append(e)
        if len(edges) > 32:
            raise ValueError('too many relevant graph warnings; narrow scope')
        for item in items:
            if item['Evidence']['Kind'] == 'method' and any(id_paths.get(e['to']) == item['Evidence']['Path'] and e['relation'] == 'supersedes' for e in edges):
                issues.append('potential supersession in selected graph; resolve governing sources before review')
                break
    for nav in args.navigation:
        n = read_json(nav)
        if n['Truncated']:
            issues.append('truncated navigation: ' + n['Slug'])
        if not re.fullmatch(r'[0-9a-f]{64}', n['ContentSHA256']):
            raise ValueError('missing navigation content identity')
        navigation.append({k: n[k] for k in ('PageID', 'Revision', 'ContentSHA256')})
        if n['ReviewNotices']:
            notice = {k: n[k] for k in ('PageID', 'Slug', 'Revision', 'ContentSHA256', 'ReviewNotices')}
            notices.append(dict(ID=digest(notice), **notice))
    view = dict(Baseline=args.baseline, Task=report['Task'], Skills=report['Skills'], IndexBlob=report['IndexBlob'],
                Evidence=items, GraphWarnings=edges, PendingNotices=notices, Issues=issues,
                GraphScope='selected public snapshot' if args.index else 'not supplied', GraphCoverage=coverage,
                NavigationScope=navigation,
                Limits='Selected scope only; labels and relationships are not scientific truth. Review is coordinator-declared; no execution authority.')
    return dict(Inspection=view, InspectionSHA256=digest(view))


def confirm(result, decisions):
    v = result['Inspection']
    issues = list(v['Issues'])
    if decisions.get('InspectionSHA256') != result['InspectionSHA256']:
        issues.append('inspection changed; review exact current snapshot')
    if not isinstance(decisions.get('Scope'), str) or not decisions['Scope'].strip():
        issues.append('explicit scope and limitations required')
    def check(rows, expected, label):
        if not isinstance(rows, dict) or set(rows) != set(expected):
            issues.append(label + ': missing or unexpected disposition')
            return {}
        for key, allowed in expected.items():
            row = rows[key]
            if not isinstance(row, dict) or set(row) != {'Use', 'Reason'} or row.get('Use') not in allowed or not isinstance(row.get('Reason'), str) or not row['Reason'].strip():
                issues.append(label + ': unresolved ' + key)
        return rows
    uses = check(decisions.get('Evidence'), {x['ID']: x['AllowedUses'] for x in v['Evidence']}, 'evidence')
    check(decisions.get('GraphWarnings'), {x['id']: ['considered-with-limits'] for x in v['GraphWarnings']}, 'graph')
    check(decisions.get('PendingNotices'), {x['ID']: ['outside-scope'] for x in v['PendingNotices']}, 'related work (affected work must be reconciled at owner)')
    out = dict(Preparation='blocked' if issues else 'coordinator-review-recorded', Execution='not-authorized-by-console',
               InspectionSHA256=result['InspectionSHA256'], Issues=issues, Limits=v['Limits'])
    if not issues:
        out['Context'] = dict(Question=v['Task']['Question'], Outcome=v['Task']['Outcome'], Stop=v['Task']['Stop'],
                              Destination=v['Task']['Destination'], Checkpoint=v['Task']['Checkpoint'],
                              Baseline=v['Baseline'], IndexBlob=v['IndexBlob'], Skills=v['Skills'], Scope=decisions['Scope'], Checks=v['Task']['Checks'],
                              Capabilities=v['Task']['Capabilities'], Authority=v['Task']['Authority'], Assumptions=v['Task']['Assumptions'],
                              Evidence=[dict(**x['Evidence'], **uses[x['ID']], Status=x['Status'], Authority=x['Authority']) for x in v['Evidence'] if uses[x['ID']]['Use'] not in ('historical', 'context-only')],
                              NonGoverningContext=[dict(**x['Evidence'], **uses[x['ID']], Status=x['Status'], Authority=x['Authority']) for x in v['Evidence'] if uses[x['ID']]['Use'] in ('historical', 'context-only')],
                              GraphScope=v['GraphScope'], GraphCoverage=v['GraphCoverage'], NavigationScope=v['NavigationScope'],
                              GraphWarnings=[dict(Record=x, **decisions['GraphWarnings'][x['id']]) for x in v['GraphWarnings']],
                              RelatedWork=[dict(Record=x, **decisions['PendingNotices'][x['ID']]) for x in v['PendingNotices']])
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('console', 'root', 'packet', 'baseline'):
        p.add_argument(name)
    p.add_argument('--index')
    p.add_argument('--navigation', action='append', default=[])
    p.add_argument('--decisions')
    args = p.parse_args()
    try:
        result = inspect(args)
        out = confirm(result, read_json(args.decisions)) if args.decisions else result
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 2 if out.get('Preparation') == 'blocked' or (not args.decisions and result['Inspection']['Issues']) else 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as e:
        print(str(e), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())

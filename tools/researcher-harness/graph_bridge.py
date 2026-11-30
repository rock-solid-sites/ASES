#!/usr/bin/env python3
"""Consume existing public graph projections; preserve relationship receipts."""
import json
import sqlite3
import sys
from pathlib import Path
from index_bridge import export, MAX_HITS

MAX_EDGES = 32
MAX_REPORT = 64 << 10


def related(db, seed, term, public_projection, neighborhood):
    db = Path(db).resolve(strict=True)
    if not db.is_file() or not seed or len(seed.encode('utf-8')) > 1024:
        raise ValueError('expected existing closed public snapshot and bounded seed ID')
    projection = public_projection(db)
    if not any(n['id'] == seed for n in projection['nodes']):
        raise ValueError('seed not found in public projection')
    nodes, edges = neighborhood(projection, [seed], maximum=MAX_HITS + 1)
    direct = {seed}
    for e in projection['edges']:
        if e['from'] == seed or e['to'] == seed:
            direct.update((e['from'], e['to']))
    rows = [(n['id'], n['title'], n['source_uri']) for n in nodes if n['id'] != seed]
    # Reuse the existing digest/namespace/visibility export contract. The query
    # is a passage hint for the Go console, not a lexical filter on neighbors.
    hits = json.loads(export(db, term, lambda *args, **kwargs: rows))
    node_cap = len(direct) > len(nodes)
    hits['Truncated'] = hits['Truncated'] or node_cap
    report = dict(Seed=seed, Assessment='recorded public graph relationships; navigation only; preserve direction and review status',
                  Nodes=nodes, Relationships=edges[:MAX_EDGES], IndexExport=hits,
                  Truncated=node_cap or len(edges) > MAX_EDGES or hits['Truncated'])
    payload = json.dumps(report, ensure_ascii=False)
    if len(payload.encode('utf-8')) > MAX_REPORT:
        raise ValueError('relationship report exceeds cap; use a narrower source view')
    return payload


def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: graph_bridge.py CLOSED_PUBLIC_INDEX.sqlite SEED_ID PASSAGE_HINT')
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts' / 'knowledge_index'))
    from graph_view import public_projection, neighborhood
    try:
        print(related(sys.argv[1], sys.argv[2], sys.argv[3], public_projection, neighborhood))
    except (OSError, ValueError, sqlite3.Error) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == '__main__':
    main()

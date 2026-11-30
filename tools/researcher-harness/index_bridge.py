#!/usr/bin/env python3
"""Thin adapter for the existing experimental Knowledge Index, not a new index."""
import json
import re
import sqlite3
import sys
from pathlib import Path

MAX_HITS = 12
MAX_BYTES = 32 << 10
PREFIX = 'https://github.com/rock-solid-sites/ASES/blob/main/'
SYSTEM = 'github:rock-solid-sites/ASES'


def export(db, term, query):
    db = Path(db).resolve(strict=True)
    if not db.is_file() or len(term.encode('utf-8')) > 512 or not re.search(r'\w', term):
        raise ValueError('expected existing snapshot and bounded literal query')
    # Caller supplies a closed, authorized public snapshot. The existing query
    # API does not have a LIMIT or snapshot transaction argument.
    rows = query(db, term, include_private=False)
    hits = []
    with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as con:
        for identifier, title, url in rows:
            row = con.execute('SELECT source_revision FROM nodes WHERE id=? AND title=? AND source_uri=? AND kind=? AND source_system=? AND visibility=?',
                              (identifier, title, url, 'source', SYSTEM, 'public')).fetchone()
            if not row or not url.startswith(PREFIX) or not url.endswith('.md'):
                continue
            if not isinstance(row[0], str) or not re.fullmatch(r'[0-9a-f]{64}', row[0]):
                raise ValueError('missing indexed content digest')
            hits.append(dict(ID=identifier, Title=title, URI=url, Digest=row[0]))
            if len(hits) > MAX_HITS:
                break
    payload = json.dumps(dict(Query=term, Hits=hits[:MAX_HITS], Truncated=len(hits) > MAX_HITS), ensure_ascii=False)
    if len(payload.encode('utf-8')) > MAX_BYTES:
        raise ValueError('export exceeds byte cap; narrow query')
    return payload


def main():
    if len(sys.argv) != 3:
        raise SystemExit('usage: index_bridge.py CLOSED_PUBLIC_INDEX.sqlite QUERY')
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts' / 'knowledge_index'))
    from indexer import query
    try:
        print(export(sys.argv[1], sys.argv[2], query))
    except (OSError, ValueError, sqlite3.Error) as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == '__main__':
    main()

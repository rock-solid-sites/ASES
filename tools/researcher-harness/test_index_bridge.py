import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from index_bridge import export

# Exact query and schema contract from the upstream prototype, exercised with
# real SQLite FTS5. No copied production search implementation is shipped.
def query(db, term, include_private=False):
    import re
    if not isinstance(term, str) or len(term) > 512:
        raise ValueError('invalid search text')
    tokens = re.findall(r'\w+', term, flags=re.UNICODE)
    if not tokens:
        return []
    expression = ' '.join('"' + token + '"' for token in tokens)
    with sqlite3.connect(db) as con:
        sql = 'SELECT n.id,n.title,n.source_uri FROM search s JOIN nodes n ON n.id=s.id WHERE search MATCH ?'
        if not include_private:
            sql += " AND n.visibility='public'"
        return con.execute(sql + ' ORDER BY rank', (expression,)).fetchall()


class BridgeTests(unittest.TestCase):
    def test_public_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'index.sqlite'
            content = 'physical limit\n'
            digest = hashlib.sha256(content.encode()).hexdigest()
            with sqlite3.connect(db) as con:
                con.executescript('''CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL,
 source_uri TEXT NOT NULL, source_system TEXT NOT NULL, visibility TEXT NOT NULL,
 source_revision TEXT, authority TEXT, content TEXT NOT NULL);
CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED,title,content);''')
                for i, visibility, system, kind in [('public','public','github:rock-solid-sites/ASES','source'),('private','private','github:rock-solid-sites/ASES','source'),('foreign','public','github:other/repo','source'),('concept','public','github:rock-solid-sites/ASES','concept')]:
                    url = 'https://github.com/rock-solid-sites/ASES/blob/main/' + i + '.md'
                    con.execute('INSERT INTO nodes VALUES (?,?,?,?,?,?,?,?,?)',(i,kind,i,url,system,visibility,digest,'',content))
                    con.execute('INSERT INTO search VALUES (?,?,?)',(i,i,content))
            before = db.read_bytes()
            out = json.loads(export(db, 'physical limit', query))
            self.assertEqual([h['ID'] for h in out['Hits']], ['public'])
            self.assertEqual(out['Hits'][0]['Digest'], digest)
            self.assertEqual(db.read_bytes(), before)
            self.assertEqual(json.loads(export(db, 'absent', query))['Hits'], [])
            with self.assertRaises(FileNotFoundError):
                export(Path(tmp)/'missing.sqlite', 'physical', query)
            with self.assertRaises(ValueError):
                export(db, '', query)
            with sqlite3.connect(db) as con:
                con.execute("UPDATE nodes SET source_revision='HEAD' WHERE id='public'")
            with self.assertRaises(ValueError):
                export(db, 'physical', query)


if __name__ == '__main__':
    unittest.main()

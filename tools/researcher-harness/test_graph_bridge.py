import hashlib
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from graph_bridge import related

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts' / 'knowledge_index'))
from graph_view import public_projection, neighborhood


def database(db):
    with sqlite3.connect(db) as con:
        con.executescript('''CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL,
 source_uri TEXT NOT NULL, source_system TEXT NOT NULL, visibility TEXT NOT NULL,
 source_revision TEXT, authority TEXT, content TEXT NOT NULL);
CREATE TABLE edges (id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES nodes(id),
 target_id TEXT NOT NULL REFERENCES nodes(id), relation TEXT NOT NULL, visibility TEXT NOT NULL,
 review_status TEXT NOT NULL, assessment TEXT NOT NULL, evidence_refs TEXT NOT NULL, explanation TEXT NOT NULL);''')


def node(con, identifier, title, path, content, visibility='public'):
    from urllib.parse import quote
    digest = hashlib.sha256(content.encode()).hexdigest()
    con.execute('INSERT INTO nodes VALUES (?,?,?,?,?,?,?,?,?)', (identifier, 'source', title,
        'https://github.com/rock-solid-sites/ASES/blob/main/' + quote(path),
        'github:rock-solid-sites/ASES', visibility, digest, 'Derived', content))


def edge(con, identifier, source, target, evidence):
    con.execute('INSERT INTO edges VALUES (?,?,?,?,?,?,?,?,?)', (identifier, source, target,
        'depends_on', 'public', 'candidate', 'observed', json.dumps(evidence), 'recorded dependency'))


class GraphBridgeTests(unittest.TestCase):
    def test_projection(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'index.sqlite'
            database(db)
            with sqlite3.connect(db) as con:
                for key, visibility in [('seed','public'),('other','public'),('hidden','private'),('blocked','public')]:
                    node(con, key, key, key+'.md', key+' unrelated words', visibility)
                edge(con, 'allowed', 'other', 'seed', ['other'])
                edge(con, 'private-endpoint', 'seed', 'hidden', ['seed'])
                edge(con, 'private-evidence', 'seed', 'blocked', ['hidden'])
            before = db.read_bytes()
            out = json.loads(related(db, 'seed', 'no lexical overlap', public_projection, neighborhood))
            self.assertEqual([h['ID'] for h in out['IndexExport']['Hits']], ['other'])
            self.assertEqual([e['id'] for e in out['Relationships']], ['allowed'])
            self.assertEqual(out['Relationships'][0]['from'], 'other')
            self.assertEqual(out['Relationships'][0]['review_status'], 'candidate')
            self.assertFalse(out['Truncated'])
            self.assertEqual(db.read_bytes(), before)
            with self.assertRaises(ValueError):
                related(db, 'hidden', 'hint', public_projection, neighborhood)
            with self.assertRaises(ValueError):
                related(db, 'seed', '', public_projection, neighborhood)

    def test_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'index.sqlite'
            database(db)
            with sqlite3.connect(db) as con:
                node(con, 'seed', 'seed', 'seed.md', 'seed')
                for i in range(15):
                    key = f'n{i:02}'
                    node(con, key, key, key+'.md', key)
                    edge(con, key, 'seed', key, ['seed'])
            out = json.loads(related(db, 'seed', 'hint', public_projection, neighborhood))
            self.assertEqual(len(out['IndexExport']['Hits']), 12)
            self.assertTrue(out['IndexExport']['Truncated'])
            self.assertTrue(out['Truncated'])


if __name__ == '__main__':
    unittest.main()

import gzip
import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from import_dblp import run_import, stream_records

ROOT = Path(__file__).resolve().parents[1]

class ImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.dir = Path(self.temp.name)
        self.db = self.dir / 'test.db'
        self.fixture = ROOT / 'data/practice.xml'

    def tearDown(self):
        self.temp.cleanup()

    def test_counts_and_nested_title(self):
        result = run_import(self.fixture, self.db)
        self.assertEqual(result['database_totals'], dict(papers=3, scholars=3, venues=2, paper_authors=4))
        self.assertEqual(result['foreign_key_errors'], 0)
        with closing(sqlite3.connect(self.db)) as c:
            self.assertEqual(c.execute('SELECT title FROM papers WHERE dblp_key=?', ('example/a',)).fetchone()[0], 'Streaming XML in Practice')
            self.assertIsNone(c.execute('SELECT publication_year FROM papers WHERE dblp_key=?', ('example/c',)).fetchone()[0])
            self.assertEqual(c.execute('SELECT name_signature FROM paper_authors JOIN scholars USING(scholar_id) WHERE paper_id=(SELECT paper_id FROM papers WHERE dblp_key=?) ORDER BY author_position', ('example/a',)).fetchall(), [('Alex Example',), ('Sam Example',)])

    def test_repeat_is_idempotent(self):
        run_import(self.fixture, self.db)
        result = run_import(self.fixture, self.db)
        self.assertEqual((result['inserted'], result['duplicate']), (0, 3))
        self.assertEqual(result['database_totals']['papers'], 3)

    def test_gzip_and_limit(self):
        gz = self.dir / 'practice.xml.gz'
        with gzip.open(gz, 'wb') as f:
            f.write(self.fixture.read_bytes())
        self.assertEqual(run_import(gz, self.db, limit=2)['database_totals']['papers'], 2)

    def test_missing_key_is_skipped(self):
        x = self.dir / 'input.xml'
        x.write_text('<dblp><article><title>Missing key</title></article></dblp>')
        self.assertEqual(run_import(x, self.db)['invalid'], 1)

    def test_local_dtd_entities(self):
        (self.dir / 'dblp.dtd').write_text('<!ENTITY sample "Caf&#233;">')
        x = self.dir / 'input.xml'
        x.write_text('<!DOCTYPE dblp SYSTEM "dblp.dtd"><dblp><article key="x"><title>&sample;</title></article></dblp>')
        self.assertEqual(list(stream_records(x))[0]['title'], 'Café')

    def test_external_resource_blocked(self):
        x = self.dir / 'input.xml'
        x.write_text('<!DOCTYPE dblp SYSTEM "https://example.invalid/other.dtd"><dblp/>')
        with self.assertRaises((OSError, ValueError)):
            list(stream_records(x))

if __name__ == '__main__':
    unittest.main()


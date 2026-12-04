import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class SchemaTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.executescript((ROOT / 'schema.sql').read_text(encoding='utf-8'))

    def tearDown(self):
        self.db.close()

    def test_duplicate_publication_key_rejected(self):
        sql = 'INSERT INTO papers(dblp_key,title,record_type) VALUES(?,?,?)'
        self.db.execute(sql, ('example/a', 'Example', 'article'))
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(sql, ('example/a', 'Duplicate', 'article'))

    def test_invalid_author_reference_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute('INSERT INTO paper_authors VALUES(1,1,1)')

# TODO: write importer tests for fixture: three publications (not the www record),
# three distinct name signatures, four authorship links, two venues, nested title,
# missing year, repeated import and malformed XML; test trusted DTD named entities.

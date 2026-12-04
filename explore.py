"""Small teaching example for the synthetic fixture only; not a DBLP dump importer."""
from pathlib import Path
import sqlite3
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


def main():
    # This example initializes the relational schema and reads a small XML fixture.
    # ElementTree.parse is NOT appropriate for loading the full DBLP dataset.
    with sqlite3.connect(ROOT / 'practice.db') as connection:
        connection.executescript((ROOT / 'schema.sql').read_text(encoding='utf-8'))
        print('Database tables:', connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
        ).fetchall())
    root = ET.parse(ROOT / 'data' / 'practice.xml').getroot()
    for record in root:
        title = record.find('title')
        title_text = ''.join(title.itertext()) if title is not None else ''
        print(record.tag, record.get('key'), title_text)


if __name__ == '__main__':
    main()

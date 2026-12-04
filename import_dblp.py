"""Reference implementation for learning. Use only trusted DBLP XML and its official DTD."""
import argparse
import gzip
import json
import sqlite3
import time
from pathlib import Path
from lxml import etree

ROOT = Path(__file__).resolve().parent
PUBLICATION_TYPES = {'article', 'inproceedings', 'incollection', 'proceedings',
                     'book', 'phdthesis', 'mastersthesis', 'data'}

class LocalDTD(etree.Resolver):
    def __init__(self, dtd):
        self.dtd = dtd

    def resolve(self, url, public_id, context):
        if self.dtd and url.replace('\\', '/').rsplit('/', 1)[-1] == 'dblp.dtd':
            return self.resolve_filename(str(self.dtd), context)
        raise OSError(f'External resource not allowed: {url}')


def text_of(node):
    return ' '.join(''.join(node.itertext()).split()) if node is not None else ''


def stream_records(xml_path, limit=None, dtd=None):
    """Yield publication dictionaries, freeing processed top-level elements."""
    xml_path = Path(xml_path).resolve()
    dtd = Path(dtd).resolve() if dtd else xml_path.parent / 'dblp.dtd'
    parser = etree.XMLPullParser(events=('end',), load_dtd=True,
                                 resolve_entities=True, no_network=True,
                                 huge_tree=True, base_url=str(xml_path))
    parser.resolvers.add(LocalDTD(dtd if dtd.is_file() else None))
    opener = gzip.open if xml_path.suffix == '.gz' else open
    emitted = 0
    def drain():
        nonlocal emitted
        for _, elem in parser.read_events():
            parent = elem.getparent()
            if parent is None or parent.tag != 'dblp':
                continue
            record = None
            if elem.tag in PUBLICATION_TYPES:
                year = text_of(elem.find('year'))
                record = dict(key=elem.get('key'), title=text_of(elem.find('title')),
                              year=int(year) if year.isdecimal() and len(year) == 4 else None,
                              kind=elem.tag, venue=text_of(elem.find('journal')) or text_of(elem.find('booktitle')),
                              authors=[a for n in elem.findall('author') if (a := text_of(n))])
            elem.clear()
            while elem.getprevious() is not None:
                del parent[0]
            if record is not None:
                emitted += 1
                yield record
                if limit is not None and emitted >= limit:
                    return
    with opener(xml_path, 'rb') as source:
        while chunk := source.read(1024 * 1024):
            parser.feed(chunk)
            yield from drain()
            if limit is not None and emitted >= limit:
                return
        root = parser.close()
        if root.tag != 'dblp':
            raise ValueError('Expected a dblp root element')
        yield from drain()


def load_record(conn, record):
    """Insert a complete record in the caller's transaction; skip duplicate keys."""
    if not record['key'] or not record['title']:
        return 'invalid'
    if conn.execute('SELECT 1 FROM papers WHERE dblp_key=?', (record['key'],)).fetchone():
        return 'duplicate'
    venue_id = None
    if record['venue']:
        kind = 'journal' if record['kind'] == 'article' else 'other'
        conn.execute('INSERT OR IGNORE INTO venues(name,kind) VALUES (?,?)', (record['venue'], kind))
        venue_id = conn.execute('SELECT venue_id FROM venues WHERE name=? AND kind=?', (record['venue'], kind)).fetchone()[0]
    cursor = conn.execute('INSERT INTO papers(dblp_key,title,publication_year,record_type,venue_id) VALUES (?,?,?,?,?)',
                          (record['key'], record['title'], record['year'], record['kind'], venue_id))
    for position, name in enumerate(record['authors'], 1):
        conn.execute('INSERT OR IGNORE INTO scholars(name_signature) VALUES (?)', (name,))
        scholar_id = conn.execute('SELECT scholar_id FROM scholars WHERE name_signature=?', (name,)).fetchone()[0]
        conn.execute('INSERT INTO paper_authors(paper_id,author_position,scholar_id) VALUES (?,?,?)',
                     (cursor.lastrowid, position, scholar_id))
    return 'inserted'


def run_import(xml, db, limit=None, dtd=None, batch=5000):
    start = time.perf_counter()
    counts = dict(inserted=0, duplicate=0, invalid=0)
    db = Path(db)
    db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db)
    try:
        conn.execute('PRAGMA foreign_keys=ON')
        conn.executescript((ROOT / 'schema.sql').read_text(encoding='utf-8'))
        conn.execute('PRAGMA journal_mode=WAL')
        for i, record in enumerate(stream_records(xml, limit, dtd), 1):
            counts[load_record(conn, record)] += 1
            if i % batch == 0:
                conn.commit()
                print(f'Processed {i:,} publication records', flush=True)
        conn.commit()
        totals = {t: conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]
                  for t in ('papers','scholars','venues','paper_authors')}
        fk_errors = sum(1 for _ in conn.execute('PRAGMA foreign_key_check'))
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    elapsed = time.perf_counter() - start
    return dict(input=str(xml), limit=limit, records_examined=sum(counts.values()), **counts,
                database_totals=totals, foreign_key_errors=fk_errors,
                seconds=round(elapsed, 3), records_per_second=round(sum(counts.values()) / elapsed, 2),
                database_bytes=db.stat().st_size)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('xml', type=Path)
    p.add_argument('--db', type=Path, default=Path('dblp.db'))
    p.add_argument('--dtd', type=Path)
    p.add_argument('--limit', type=int)
    p.add_argument('--batch', type=int, default=5000)
    p.add_argument('--metrics', type=Path, default=Path('results/import.json'))
    args = p.parse_args()
    if (args.limit is not None and args.limit < 1) or args.batch < 1:
        p.error('limit and batch must be positive')
    result = run_import(args.xml, args.db, args.limit, args.dtd, args.batch)
    args.metrics.parent.mkdir(parents=True, exist_ok=True)
    args.metrics.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()

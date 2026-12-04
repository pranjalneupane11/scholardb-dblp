"""Execute example SELECT queries, export separate CSVs and print summaries."""
import argparse
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('db', type=Path)
    p.add_argument('--out', type=Path, default=Path('results/analysis'))
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(args.db.resolve().as_uri() + '?mode=ro', uri=True) as conn:
        for i, query in enumerate((ROOT / 'queries.sql').read_text().split(';'), 1):
            query = '\n'.join(line for line in query.splitlines() if not line.strip().startswith('--')).strip()
            if not query:
                continue
            cursor = conn.execute(query)
            headers = [c[0] for c in cursor.description]
            rows = cursor.fetchall()
            path = args.out / f'query_{i}.csv'
            with path.open('w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            print(f'{path}: {len(rows)} rows; preview: {rows[:3]}')

if __name__ == '__main__':
    main()

# ScholarDB - DBLP Big Data Preprocessing

Cloud Computing and Big Data | CSCI 4871
Youngstown State University
Author: Pranjal Neupane
Instructor: Feng "George" Yu
December 2026

## Project Overview

ScholarDB transforms the official DBLP XML dataset into a structured
SQLite relational database using Python, streaming XML parsing,
data validation, batch transactions and SQL analysis.

## Features

- Streaming processing of compressed XML
- Relational database with four interconnected tables
- Preservation of publication keys and author order
- Duplicate detection and missing-field validation
- Batch database transactions
- Five SQL analytical queries with CSV exports
- Automated tests and database integrity validation

## Technologies

- Python 3.12.10
- SQLite
- lxml
- SQL
- Git and GitHub

## System Architecture

DBLP XML/GZIP -> Streaming Parser -> Data Validation ->
SQLite Database -> SQL Analysis -> CSV Results

## Database Tables

- papers: Publication metadata
- scholars: Distinct author name signatures
- venues: Publication venue labels
- paper_authors: Ordered publication-author relationships

## Experimental Results

| Dataset | Imported | Seconds | Records/sec |
|---|---:|---:|---:|
| 10,000 | 10,000 | 0.410 | 24388.91 |
| 100,000 | 96,846 | 6.672 | 14988.43 |
| 1,000,000 | 996,846 | 145.039 | 6894.71 |
| Full dataset | 8,914,624 | 2195.674 | 4061.52 |

### Full Dataset Results

- Records examined: 8,917,778
- Publications imported: 8,914,624
- Scholar name signatures: 4,370,774
- Publication venues: 21,328
- Authorship relationships: 30,856,193
- Invalid records: 3,154
- Duplicate records: 0
- Foreign-key errors: 0
- Database size: 3,361,497,088 bytes
- Successful import rate: 99.96%

## SQL Analysis

1. Annual publication counts
2. Most prolific author name signatures
3. Most frequent publication venues
4. Data completeness audit
5. Research collaboration trends from 2020 to 2025

Average authors per publication increased from 3.75 in 2020
to 4.48 in 2025. The percentage of publications with at least
two authors increased from 90.22% to 93.03%.

## Installation

Python 3.10 or newer is required.

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

## Download Official Dataset

    curl.exe -L --fail https://dblp.org/xml/dblp.xml.gz -o data/dblp.xml.gz
    curl.exe -L --fail https://dblp.org/xml/dblp.dtd -o data/dblp.dtd

Dated releases: https://dblp.org/xml/release/

## Run Automated Tests

    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

## Run Full Dataset Import

    .\.venv\Scripts\python.exe import_dblp.py data/dblp.xml.gz --dtd data/dblp.dtd --db results/dblp_full.db --metrics results/dblp_full.json

Use a fresh database for reproducible performance measurements.

## Run SQL Analysis

    .\.venv\Scripts\python.exe analyze.py results/dblp_full.db --out results/analysis

## Validation Results

- Eight automated tests passed.
- Five analytical SQL queries executed successfully.
- SQLite quick_check returned ok.
- Zero foreign-key violations were reported.
- All six annual publication count cross-checks passed.

## Experimental Environment

- Operating system: Windows
- Processor: AMD Ryzen 7 8745HX
- Memory: Approximately 32 GB
- Python: 3.12.10

Dataset checksums and detailed methodology are documented
in the accompanying ACM-format project report.

## Limitations

- Author name signatures are not resolved researcher identities.
- Unsupported record types are excluded.
- Records without publication keys or titles are rejected.
- Missing publication years and venues remain nullable.
- Performance depends on hardware and database size.
- Peak memory usage was not measured.
- Only trusted DBLP XML and its official DTD should be used.

## Repository Contents

- import_dblp.py: Streaming XML importer
- schema.sql: Relational database schema
- queries.sql: Analytical SQL queries
- analyze.py: SQL analysis and CSV export
- explore.py: Database exploration utility
- tests/: Automated tests
- results/: Experimental metrics and analysis outputs
- docs/: Project report

Large datasets, generated databases and virtual environments
are excluded from Git. They can be recreated using the
instructions above.

## Contributions and AI Assistance

This course project was developed with AI assistance.
The author performed local environment setup, official dataset
acquisition, execution, troubleshooting, benchmarking, SQL
analysis and validation. AI assistance was used for code,
documentation, analysis query development and report preparation.

All reported experimental results were obtained through actual
execution on the author's computer.

## References

- DBLP: https://dblp.org/
- DBLP Dataset: https://dblp.org/xml/
- DBLP Metadata License: https://dblp.org/db/about/copyright.html
- Python SQLite: https://docs.python.org/3/library/sqlite3.html
- lxml: https://lxml.de/parsing.html

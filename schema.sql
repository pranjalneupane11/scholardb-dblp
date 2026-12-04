PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS venues (
    venue_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    kind TEXT NOT NULL,
    UNIQUE(name, kind)
);
CREATE TABLE IF NOT EXISTS papers (
    paper_id INTEGER PRIMARY KEY,
    dblp_key TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    publication_year INTEGER,
    record_type TEXT NOT NULL,
    venue_id INTEGER REFERENCES venues(venue_id)
);
-- Name signatures are not persistent DBLP person identifiers. Preserve exact spelling.
CREATE TABLE IF NOT EXISTS scholars (
    scholar_id INTEGER PRIMARY KEY,
    name_signature TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS paper_authors (
    paper_id INTEGER NOT NULL REFERENCES papers(paper_id) ON DELETE CASCADE,
    author_position INTEGER NOT NULL CHECK(author_position > 0),
    scholar_id INTEGER NOT NULL REFERENCES scholars(scholar_id),
    PRIMARY KEY(paper_id, author_position)
);
CREATE INDEX IF NOT EXISTS idx_papers_year ON papers(publication_year);
CREATE INDEX IF NOT EXISTS idx_authorship_scholar ON paper_authors(scholar_id);

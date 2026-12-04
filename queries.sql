-- Annual publication counts
SELECT publication_year, COUNT(*) AS papers
FROM papers WHERE publication_year IS NOT NULL
GROUP BY publication_year ORDER BY publication_year;
-- Most prolific author name signatures
SELECT s.name_signature, COUNT(DISTINCT pa.paper_id) AS papers
FROM scholars s JOIN paper_authors pa USING(scholar_id)
GROUP BY s.scholar_id ORDER BY papers DESC, s.name_signature LIMIT 10;
-- Venue counts
SELECT v.name, v.kind, COUNT(*) AS papers FROM papers p JOIN venues v USING(venue_id)
GROUP BY v.venue_id ORDER BY papers DESC, v.name LIMIT 10;
-- Completeness audit
SELECT COUNT(*) AS total, SUM(publication_year IS NULL) AS missing_year,
SUM(venue_id IS NULL) AS missing_venue FROM papers;
-- Research collaboration trends from 2020 to 2025
WITH author_counts AS (
    SELECT p.paper_id, p.publication_year,
           COUNT(pa.scholar_id) AS authors
    FROM papers p
    LEFT JOIN paper_authors pa ON p.paper_id = pa.paper_id
    WHERE p.publication_year BETWEEN 2020 AND 2025
    GROUP BY p.paper_id, p.publication_year
)
SELECT publication_year,
       COUNT(*) AS publications,
       ROUND(AVG(authors), 2) AS avg_authors,
       ROUND(100.0 * SUM(CASE WHEN authors >= 2
           THEN 1 ELSE 0 END) / COUNT(*), 2)
           AS collaboration_percentage
FROM author_counts
GROUP BY publication_year
ORDER BY publication_year;

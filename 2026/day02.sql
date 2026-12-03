-- Advent of Code 2026 - day 2 (SQLite) - the walk entirely as recursive CTEs.
-- Run: sqlite3 -init day02.sql :memory: < input
-- Part 1: one row per program step. Part 2 greedy: take colour c iff no other
-- colour with count>0 has a larger distance from the current position; the six
-- colours have distinct distances 1..6, so exactly one c survives each step.
CREATE TABLE prog(line TEXT);
.import --csv /dev/stdin prog
WITH RECURSIVE
q(s) AS (VALUES(1),(2),(3),(4),(5),(6)),
walk1(pos, tot, i) AS (
  SELECT 0, 0, 1
  UNION ALL
  SELECT (pos + ((instr('roygbv', substr((SELECT line FROM prog), i, 1)) - 1 - pos - 1) % 6 + 6) % 6 + 1) % 6,
         tot + ((instr('roygbv', substr((SELECT line FROM prog), i, 1)) - 1 - pos - 1) % 6 + 6) % 6 + 1,
         i + 1
  FROM walk1
  WHERE i <= length((SELECT line FROM prog))
),
walk2(pos, tot, r, o, y, g, b, v, n) AS (
  SELECT 0, 0,
         length(l)-length(replace(l,'r','')), length(l)-length(replace(l,'o','')), length(l)-length(replace(l,'y','')),
         length(l)-length(replace(l,'g','')), length(l)-length(replace(l,'b','')), length(l)-length(replace(l,'v','')),
         length(l)
  FROM (SELECT line AS l FROM prog)
  UNION ALL
  SELECT (pos + ((c.s - 1 - pos - 1) % 6 + 6) % 6 + 1) % 6,
         tot + ((c.s - 1 - pos - 1) % 6 + 6) % 6 + 1,
         r - (c.s = 1), o - (c.s = 2), y - (c.s = 3), g - (c.s = 4), b - (c.s = 5), v - (c.s = 6),
         n - 1
  FROM walk2, q AS c
  WHERE n > 0
    AND (CASE c.s WHEN 1 THEN r WHEN 2 THEN o WHEN 3 THEN y
                   WHEN 4 THEN g WHEN 5 THEN b WHEN 6 THEN v END) > 0
    AND NOT EXISTS (SELECT 1 FROM q AS t
      WHERE (CASE t.s WHEN 1 THEN r WHEN 2 THEN o WHEN 3 THEN y
                       WHEN 4 THEN g WHEN 5 THEN b WHEN 6 THEN v END) > 0
        AND ((t.s - 1 - pos - 1) % 6 + 6) % 6 + 1 > ((c.s - 1 - pos - 1) % 6 + 6) % 6 + 1)
)
SELECT tot FROM walk1 WHERE i = length((SELECT line FROM prog)) + 1
UNION ALL
SELECT tot FROM walk2 WHERE n = 0;

.quit

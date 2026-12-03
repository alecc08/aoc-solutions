# Advent of Code — solutions

Solutions to [Advent of Code](https://adventofcode.com) puzzles. Each year is a folder,
each puzzle has one file per language I tried it in.

Puzzle input is not included and neither is the puzzle text — Advent of Code asks people
not to redistribute either. Put your own input in `2026/data/dayNN.txt` and pipe it in.

## The rules I set myself

A star for the day is only the first attempt. After that, each puzzle gets re-solved under
a constraint I pick in advance, and the constraint is chosen to be awkward on purpose:

- **Solve it in a language I have not used for it before.** Some are ordinary (Python),
  some are the wrong tool for the job (SQLite for a walk over a string), some are barely
  languages at all (Bash builtins, SQL, `jq` filters).
- **No host code.** Some variants are only allowed the language's own primitives: no sort,
  no awk, no external tools, no Python wrapping the SQL. The SQLite day is the extreme
  case: the entire puzzle, including the greedy part, is one statement.
- **Shortest that still works.** One variant per day is written to be as small as possible,
  and the byte and line counts below are the real ones, from these files.
- **Fastest that still works.** One variant per day is written for runtime, not clarity —
  usually by finding the closed form instead of replaying the simulation.
- **Every variant has to earn its place.** Each one is re-run against my own input and must
  print the same two answers the site accepted. A variant that disagrees is a bug, and gets
  fixed or deleted, never kept.

**Running tally after 2 days: 5 languages** — Python, Bash, jq, Rust, SQLite — across
6 solutions, with more planned below.

## What each one cost

Measured on one machine (Intel i7-14700F), wall clock including interpreter startup, best
of 5 runs, with Python 3.14.8 · bash 5.3.20 · jq 1.8.2 · SQLite 3.50.4 · rustc 1.100.1
(`-O`). Timings are quoted next to the byte counts on purpose: the interesting number is
what a 7-line `jq` expression costs against a 48-line Rust program, not whose laptop is faster.

| day | file | language | size | lines | best | the constraint |
|---|---|---|---|---|---|---|
| 01 | `day01.py` | Python | 307 B | 15 | 14.0 ms | the plain one; the baseline everything else is judged against |
| 01 | `day01.sh` | Bash | 1109 B | 39 | 48.1 ms | **builtins only** — no `sort`, no `awk`, no `expr`, no subprocesses; three selection passes over an associative array |
| 01 | `day01.jq` | jq | 340 B | 7 | 13.9 ms | **shortest** — one `jq` expression, no shell around it |
| 02 | `day02.py` | Python | 599 B | 25 | 10.1 ms | the plain one |
| 02 | `day02.rs` | Rust | 1745 B | 48 | 0.5 ms | **fastest** — batch a whole colour in one closed-form step instead of replaying it |
| 02 | `day02.sql` | SQLite | 1975 B | 43 | 9.0 ms | **wrong tool, no host code** — both walks are recursive CTEs, the greedy choice is a correlated `NOT EXISTS`, input read by `.import --csv /dev/stdin` |

## Running them

| file | command | needs |
|---|---|---|
| `day01.py` | `python3 day01.py < input` | Python 3.10+ |
| `day01.sh` | `bash day01.sh < input` | bash 4+ (associative arrays) |
| `day01.jq` | `jq -Rsr -f day01.jq < input` | jq |
| `day02.py` | `python3 day02.py < input` | Python 3.10+ |
| `day02.rs` | `rustc -O -o day02 day02.rs && ./day02 < input` | rustc |
| `day02.sql` | `sqlite3 -init day02.sql :memory: < input` | sqlite3 |

Every program reads the input on **stdin** and prints the answer for part 1 then part 2,
one per line.

## Notes on the approaches

- **day 01** is a counting problem: tally the values, rank them, multiply the top three and
  the bottom three. The interesting part is that ties at the cut line make the answer
  ambiguous, so the ranking is made total by breaking ties on value.
- **day 02** is a walk over six states. Part 1 replays it. Part 2 is greedy: always take
  the colour that is furthest ahead of you. The Rust version batches a whole colour at
  once — after `n` uses of one colour the position and the distance both advance by a
  closed form, so the loop only re-picks when a colour runs out. The SQLite version does
  both walks as recursive CTEs with no host code at all; it is the version I am happiest
  with, and the one that taught me that an unqualified column in a correlated subquery
  binds to the *innermost* `FROM`.

## Constraints I have lined up for the rest of the month

nushell dataframe pipeline and Go with a hand-written scanner (d3) · a `Makefile` where the
dependency graph *is* the algorithm, and C++23 with the logic in templates (d4) · Lua on
headless nvim, Rust + rayon (d5) · PostScript run by ghostscript (d6) · Guile Scheme
written point-free, at most 10 characters per part (d7) · `dc` reverse-polish with no
variables (d8) · a declarative z3 model with no algorithm at all (d9) · Perl golf (d10) ·
Whitespace (d11) · TeX and a Piet interpreter (d12).

<!-- BEGIN GENERATED (tools/publish_solutions.py) -->
**After 2 days: 6 solutions in 5 languages** — Bash, Python, Rust, SQLite, jq.

| day | file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|---|
| 01 | `day01.py` | Python | 365 B | 15 | 12.0 ms | the plain one - readable Python, the baseline the others are judged against |
| 01 | `day01.jq` | jq | 385 B | 7 | 11.4 ms | shortest that still works - one jq expression, no shell around it |
| 01 | `day01.sh` | Bash | 1137 B | 39 | 47.9 ms | builtins only - no sort, no awk, no expr, no subprocesses |
| 02 | `day02.py` | Python | 657 B | 25 | 14.5 ms | the plain one - readable Python, the baseline the others are judged against |
| 02 | `day02.rs` | Rust | 1730 B | 48 | 1.8 ms | fastest that works - batch each colour in one closed-form step |
| 02 | `day02.sql` | SQLite | 1963 B | 43 | 12.1 ms | wrong tool, no host code - the whole puzzle is one statement |

Measured on one machine (Intel i7-14700F), wall clock including interpreter startup, best of 5 runs, with Python 3.14.8 · bash 5.3.20 · jq 1.8.2 · SQLite 3.50.4 · rustc 1.100.1. Every row was produced by running the file in this repo, so the numbers cannot drift from the code. The point of the table is the shape of the code: what a 365-byte program costs against a 1963-byte one.
<!-- END GENERATED -->

# Advent of Code — solutions

Solutions to [Advent of Code](https://adventofcode.com) puzzles. Each year is a folder,
each puzzle has one file per language I tried it in.

Puzzle input is not included and neither is the puzzle text — Advent of Code asks people
not to redistribute either. Put your own input in `2026/data/dayNN.txt` and pipe it in.

## The rules I set myself

The starred solve is only the first attempt. After that, each puzzle gets re-solved under
a constraint I pick in advance, and the constraint is chosen to be awkward on purpose:

- **A language I have not used for that puzzle before.** Some are ordinary (Python), some
  are the wrong tool for the job (SQLite for a walk over a string), some are barely
  languages at all (Bash builtins, `jq` filters, SQL).
- **No host code.** Some variants may only use the language's own primitives: no `sort`, no
  `awk`, no subprocesses, no Python wrapping the SQL. Day 2 in SQLite is the extreme case —
  the entire puzzle, including the greedy part, is one statement.
- **Shortest that still works**, and **fastest that still works**: one variant per day is
  written to be as small as possible, another for runtime rather than clarity (usually by
  finding the closed form instead of replaying the simulation).
- **Every variant has to earn its place.** Each one is re-run against my own input and must
  print the same two answers I already got accepted. A variant that disagrees is a bug and
  gets fixed or deleted, never kept.

The `Constraint:` line in each file is what the table's last column is built from, so the
table can never claim a rule the code does not actually follow.

<!-- BEGIN GENERATED (tools/publish_solutions.py) -->
**After 7 days: 19 solutions in 12 languages** — Bash, C, C++, Go, Lua, Make, Python, Rust, SQLite, Scheme, Tcl, jq.

| day | file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|---|
| 01 | `day01.py` | Python | 365 B | 15 | 7.4 ms | the plain one - readable Python, the baseline the others are judged against |
| 01 | `day01.jq` | jq | 385 B | 7 | 6.2 ms | shortest that still works - one jq expression, no shell around it |
| 01 | `day01.sh` | Bash | 1137 B | 39 | 26.5 ms | builtins only - no sort, no awk, no expr, no subprocesses |
| 02 | `day02.py` | Python | 657 B | 25 | 9.6 ms | the plain one - readable Python, the baseline the others are judged against |
| 02 | `day02.rs` | Rust | 1730 B | 48 | 2.0 ms | fastest that works - batch each colour in one closed-form step |
| 02 | `day02.sql` | SQLite | 1963 B | 43 | 9.0 ms | wrong tool, no host code - the whole puzzle is one statement |
| 03 | `day03.tcl` | Tcl | 1406 B | 41 | 859.4 ms | wrong tool, right answer - pure Tcl 8.6, no packages, one array keyed x,y |
| 03 | `day03.go` | Go | 1766 B | 78 | 96.1 ms | fastest that works - hand-written byte scanner, standard library only |
| 03 | `day03.py` | Python | 2244 B | 81 | 67.7 ms | the plain one - readable Python, the baseline the others are judged against |
| 04 | `day04.py` | Python | 1525 B | 72 | 64.1 ms | — |
| 04 | `day04.mk` | Make | 2024 B | 56 | 5744.3 ms | — |
| 04 | `day04.cpp` | C++ | 3755 B | 101 | 2.8 ms | — |
| 05 | `day05.py` | Python | 1062 B | 41 | 19.4 ms | — |
| 05 | `day05.lua` | Lua | 1880 B | 65 | 17.6 ms | Lua 5.4 only - no libraries, one table used as a set, integer arithmetic |
| 05 | `day05.rs` | Rust | 3172 B | 103 | 6.7 ms | fastest that works - std::thread::scope, zero crates (rayon would need a registry) |
| 06 | `day06.py` | Python | 2292 B | 85 | 10.8 ms | — |
| 07 | `day07.py` | Python | 2943 B | 98 | 19.7 ms | — |
| 07 | `day07.scm` | Scheme | 4830 B | 123 | 38.5 ms | srfi-1/13 + rnrs io ports only; exact integers; association lists |
| 07 | `day07.c` | C | 6824 B | 167 | 1.7 ms | fastest runtime - one-pass parse, open-addressed name hash, sparse int64 rows |

Measured on one machine (Intel i7-14700F), wall clock including interpreter startup, best of 5 runs, with Python 3.14.10 · bash 5.3.20 · jq 1.8.2 · SQLite 3.54.1 · rustc 1.100.1. Every row was produced by running the file in this repo, so the numbers cannot drift from the code. The point is the shape of the code, not the benchmark: the 12 languages here span 365-6824 bytes, and the widest runtime gap (day07.c at 1.7 ms against day04.mk at 5744.3 ms) is the difference between a closed form and a simulation.
<!-- END GENERATED -->

## Running them

| suffix | command | needs |
|---|---|---|
| `.py` | `python3 day01.py < input` | Python 3.10+ |
| `.sh` | `bash day01.sh < input` | bash 4+ (associative arrays) |
| `.jq` | `jq -Rsr -f day01.jq < input` | jq |
| `.rs` | `rustc -O -o day02 day02.rs && ./day02 < input` | rustc |
| `.sql` | `sqlite3 -init day02.sql :memory: < input` | sqlite3 |

Every program reads the input on **stdin** and prints the answer for part 1 then part 2,
one per line.

## Notes on the approaches

- **day 01** is a counting problem: tally the values, rank them, multiply the top three and
  the bottom three. The interesting part is that ties at the cut line make the answer
  ambiguous, so the ranking is made total by breaking ties on value.
- **day 02** is a walk over six states. Part 1 replays it. Part 2 is greedy: always take the
  colour that is furthest ahead of you. The Rust version batches a whole colour at once —
  after `n` uses of one colour the position and the distance both advance by a closed form,
  so the loop only re-picks when a colour runs out. The SQLite version does both walks as
  recursive CTEs with no host code at all; it is the version I am happiest with, and the one
  that taught me that an unqualified column in a correlated subquery binds to the
  *innermost* `FROM`.

## Constraints lined up for the rest of the month

nushell dataframe pipeline and Go with a hand-written scanner (d3) · a `Makefile` where the
dependency graph *is* the algorithm, and C++23 with the logic in templates (d4) · Lua on
headless nvim, Rust + rayon (d5) · PostScript run by ghostscript (d6) · Guile Scheme written
point-free, at most 10 characters per part (d7) · `dc` reverse-polish with no variables (d8)
· a declarative z3 model with no algorithm at all (d9) · Perl golf (d10) · Whitespace (d11) ·
TeX and a Piet interpreter (d12).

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
**After 6 days: 16 solutions in 10 languages** — Bash, C++, Go, Lua, Make, Python, Rust, SQLite, Tcl, jq.

| day | file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|---|
| 01 | `day01.py` | Python | 365 B | 15 | 8.0 ms | the plain one - readable Python, the baseline the others are judged against |
| 01 | `day01.jq` | jq | 385 B | 7 | 9.2 ms | shortest that still works - one jq expression, no shell around it |
| 01 | `day01.sh` | Bash | 1137 B | 39 | 43.5 ms | builtins only - no sort, no awk, no expr, no subprocesses |
| 02 | `day02.py` | Python | 657 B | 25 | 9.1 ms | the plain one - readable Python, the baseline the others are judged against |
| 02 | `day02.rs` | Rust | 1730 B | 48 | 2.5 ms | fastest that works - batch each colour in one closed-form step |
| 02 | `day02.sql` | SQLite | 1963 B | 43 | 8.6 ms | wrong tool, no host code - the whole puzzle is one statement |
| 03 | `day03.tcl` | Tcl | 1406 B | 41 | 860.6 ms | wrong tool, right answer - pure Tcl 8.6, no packages, one array keyed x,y |
| 03 | `day03.go` | Go | 1766 B | 78 | 101.3 ms | fastest that works - hand-written byte scanner, standard library only |
| 03 | `day03.py` | Python | 2244 B | 81 | 68.3 ms | the plain one - readable Python, the baseline the others are judged against |
| 04 | `day04.py` | Python | 1525 B | 72 | 91.8 ms | — |
| 04 | `day04.mk` | Make | 2024 B | 56 | 11073.5 ms | — |
| 04 | `day04.cpp` | C++ | 3755 B | 101 | 3.3 ms | — |
| 05 | `day05.py` | Python | 1062 B | 41 | 17.2 ms | — |
| 05 | `day05.lua` | Lua | 1880 B | 65 | 18.6 ms | Lua 5.4 only - no libraries, one table used as a set, integer arithmetic |
| 05 | `day05.rs` | Rust | 3172 B | 103 | 10.8 ms | fastest that works - std::thread::scope, zero crates (rayon would need a registry) |
| 06 | `day06.py` | Python | 2292 B | 85 | 12.1 ms | — |

Measured on one machine (Intel i7-14700F), wall clock including interpreter startup, best of 5 runs, with Python 3.14.10 · bash 5.3.20 · jq 1.8.2 · SQLite 3.50.4 · rustc 1.100.1. Every row was produced by running the file in this repo, so the numbers cannot drift from the code. The point is the shape of the code, not the benchmark: the 10 languages here span 365-3755 bytes, and the widest runtime gap (day02.rs at 2.5 ms against day04.mk at 11073.5 ms) is the difference between a closed form and a simulation.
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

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
**After 12 days: 35 solutions in 21 languages** — Bash, Blender, C, C++, Go, Java, JavaScript, Lua, Make, Perl, PostScript, Python, Python+matplotlib, Python+z3, Rust, SQLite, Scheme, Tcl, TypeScript, awk, jq.

### Day 01

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day01.py` | Python | 365 B | 15 | 10.1 ms | the plain one - readable Python, the baseline the others are judged against |
| `day01.jq` | jq | 385 B | 7 | 5.8 ms | shortest that still works - one jq expression, no shell around it |
| `day01.sh` | Bash | 1137 B | 39 | 24.3 ms | builtins only - no sort, no awk, no expr, no subprocesses |

### Day 02

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day02.py` | Python | 657 B | 25 | 10.9 ms | the plain one - readable Python, the baseline the others are judged against |
| `day02.rs` | Rust | 1730 B | 48 | 1.9 ms | fastest that works - batch each colour in one closed-form step |
| `day02.sql` | SQLite | 1963 B | 43 | 8.5 ms | wrong tool, no host code - the whole puzzle is one statement |

### Day 03

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day03.tcl` | Tcl | 1406 B | 41 | 869.3 ms | wrong tool, right answer - pure Tcl 8.6, no packages, one array keyed x,y |
| `day03.go` | Go | 1766 B | 78 | 96.2 ms | fastest that works - hand-written byte scanner, standard library only |
| `day03.py` | Python | 2244 B | 81 | 69.0 ms | the plain one - readable Python, the baseline the others are judged against |

### Day 04

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day04.py` | Python | 1525 B | 72 | 71.7 ms | — |
| `day04.mk` | Make | 2024 B | 56 | 11732.4 ms | — |
| `day04.cpp` | C++ | 3755 B | 101 | 2.8 ms | — |

### Day 05

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day05.py` | Python | 1062 B | 41 | 17.5 ms | — |
| `day05.lua` | Lua | 1880 B | 65 | 16.3 ms | Lua 5.4 only - no libraries, one table used as a set, integer arithmetic |
| `day05.rs` | Rust | 3172 B | 103 | 6.3 ms | fastest that works - std::thread::scope, zero crates (rayon would need a registry) |

### Day 06

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day06.py` | Python | 2292 B | 85 | 15.1 ms | — |
| `day06.anim` | Python+matplotlib | 5041 B | 149 | 6269.0 ms | one file; prints both answers on stdout and renders the reconstruction |
| `day06.ps` | PostScript | 5310 B | 143 | 36.7 ms | — |

### Day 07

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day07.py` | Python | 2943 B | 98 | 20.7 ms | — |
| `day07.scm` | Scheme | 4830 B | 123 | 34.5 ms | srfi-1/13 + rnrs io ports only; exact integers; association lists |
| `day07.c` | C | 6824 B | 167 | 2.6 ms | fastest runtime - one-pass parse, open-addressed name hash, sparse int64 rows |

### Day 08

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day08.py` | Python | 1399 B | 48 | 7.6 ms | — |
| `day08.awk` | awk | 2004 B | 59 | 2.9 ms | weird language - every number in the position trace is pushed and |
| `day08.anim` | Python+matplotlib | 3722 B | 109 | 3934.4 ms | one file; prints both answers on stdout and renders the string |

### Day 09

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day09.py` | Python | 6808 B | 225 | 609.1 ms | — |
| `day09.z3` | Python+z3 | 6950 B | 228 | 1801.2 ms | z3 declarative model - part 2 is stated, not algorithmised: one Bool |
| `day09.bpy` | Blender | 9507 B | 308 | 4131.0 ms | wrong tool - every pipe cell becomes a 3D object at its grid |

### Day 10

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day10.py` | Python | 7215 B | 244 | 328.1 ms | — |
| `day10.pl` | Perl | 7318 B | 210 | 2699.9 ms | Perl only, and lean on $_ / globals the way The Language Wall |
| `day10.js` | JavaScript | 7333 B | 198 | 131.1 ms | — |
| `day10.rs` | Rust | 11104 B | 336 | 78.5 ms | — |

### Day 11

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day11.py` | Python | 2684 B | 88 | 255.3 ms | — |
| `day11.ts` | TypeScript | 3612 B | 105 | 111.5 ms | — |

### Day 12

| file | language | size | lines | best | the rule I gave myself |
|---|---|---|---|---|---|
| `day12.py` | Python | 6326 B | 229 | 301.3 ms | — |
| `day12.java` | Java | 8147 B | 179 | 347.7 ms | — |

Measured on one machine (Intel i7-14700F), wall clock including interpreter startup, best of 5 runs, with Python 3.14.10 · bash 5.3.20 · jq 1.8.2 · SQLite 3.54.1 · rustc 1.100.1. Every row was produced by running the file in this repo, so the numbers cannot drift from the code. The point is the shape of the code, not the benchmark: the 21 languages here span 365-11104 bytes, and the widest runtime gap (day02.rs at 1.9 ms against day04.mk at 11732.4 ms) is the difference between a closed form and a simulation.
<!-- END GENERATED -->

## Running them

| suffix | command | needs |
|---|---|---|
| `.py` | `python3 2026/day01.py < input` | Python 3.10+ |
| `.sh` | `bash 2026/day01.sh < input` | bash 4+ (associative arrays) |
| `.jq` | `jq -Rsr -f 2026/day01.jq < input` | jq |
| `.rs` | `rustc -O -o day02 2026/day02.rs && ./day02 < input` | rustc |
| `.sql` | `sqlite3 -init 2026/day02.sql :memory: < input` *(pipe, not `<`)* | sqlite3 |
| `.go` | `go run 2026/day03.go < input` | Go 1.21+ |
| `.tcl` | `tclsh 2026/day03.tcl < input` | Tcl 8.6 |
| `.cpp` | `g++ -O3 -std=c++23 -o day04 2026/day04.cpp && ./day04 < input` | g++ (C++23) |
| `.mk` | `make -s -f 2026/day04.mk run < input` | GNU Make |
| `.lua` | `lua 2026/day05.lua < input` | Lua 5.4 |
| `.c` | `gcc -O3 -o day07 2026/day07.c && ./day07 < input` | gcc |
| `.scm` | `guile 2026/day07.scm < input` | GNU Guile 3 |

Every program reads the input on **stdin** and prints the answer for part 1 then part 2,
one per line.

## Notes on the approaches

- **day 01** — Counting and ranking: tally the values, rank them, multiply the top three and
  the bottom three. Ties at the cut line make the answer ambiguous unless the ordering is made
  total by breaking ties on value.
- **day 02** — Six-state walk: Part 1 replays it; Part 2 is greedy (always take the colour
  furthest ahead). The Rust version batches each colour in closed form, and the SQLite version
  runs both walks as recursive CTEs with no host code at all.
- **day 03** — Squares on a point grid: Part 1 counts axis-aligned squares using row bitsets
  `(m & (m >> d)).bit_count()` in $O(H^2)$; Part 2 allows arbitrary rotations by taking each
  point pair as a side, rotating $\pm 90^\circ$, and dividing by 4.
- **day 04** — Periodic barcode conflicts with wildcards: Part 1 checks each line independently;
  Part 2 joins the entire document into one long barcode, requiring per-colour position bitmasks
  to avoid an $O(n^2)$ blow-up. Re-implemented in C++23 with compile-time template fold trees
  and in GNU Make where the dependency graph executes the search.
- **day 05** — Shortest button-press reachability: BFS over screen states; Part 2 relaxes the
  press limit and caps the display at four digits. The Rust version encodes buttons as an enum
  and runs both parts concurrently with `std::thread::scope`.
- **day 06** — Grid reconstruction from an adjacency list: locate the degree-2 corners, run two
  BFS passes from adjacent corners to recover every node's $(r, c)$ coordinates, then apply
  the dihedral symmetries in Part 2 to find the right orientation.
- **day 07** — Named 2D locations defined by offsets and midpoints: Part 1 resolves by memoized
  chasing from known coordinates, but Part 2's target references undefined `between` operands,
  turning the document into a simultaneous linear constraint system solved by Gaussian
  elimination. The C version uses a single-pass parser, open-addressed hash table, and sparse
  `int64` rows (1.7 ms).

## Difficulties encountered

- **Day 2 (SQLite):** Unqualified columns inside a correlated `NOT EXISTS (… FROM q AS t …)`
  bind to the innermost `FROM`, silently disabling the filter and exploding recursion. Also,
  `sqlite3 -init file :memory:` must receive input through a **pipe** rather than `< file`
  (redirection causes the interactive loop to re-read stdin as SQL).
- **Day 3 (wording trap):** Part 1's "grid-aligned square" meant axis-aligned only (deliberately
  excluding $45^\circ$ diamonds), which wasn't obvious until checking the worked examples carefully.
- **Day 4 (algorithm + toolchain):** Joining all lines into one 20k-char barcode broke naive
  per-line $O(n^2)$ solvers. On the toolchain side, a `gcc` snapshot upgrade made a single
  8192-term C++ fold-expression un-compilable (fixed by splitting into a binary fold tree with
  leaf folds $\le 64$), and GNU Make silently skipped bare pattern rules on phony targets
  (fixed with static pattern rules).
- **Day 7 (Part 2 twist + Guile):** Part 2 shipped no worked example and its target's `between`
  operands were undefined anywhere in the input, breaking dependency-chaining solvers until
  reformulated as a full linear system. In GNU Guile, `srfi-69` hash tables threw a backend
  type error in this build, so the Scheme version uses association lists instead.
- **Missing local toolchains:** `zig`, `nushell`, `dc`, and `gnuplot` weren't installed on this
  box, so those planned variants were swapped to Rust, Tcl, and `awk` respectively.

## Constraints lined up for the rest of the month

`awk` reverse-polish stack machine (d8) · a declarative z3 model with no search loop (d9) ·
Perl golf (d10) · Whitespace (d11) · TeX and a Piet interpreter (d12).

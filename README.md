# Advent of Code — solutions

Solutions to [Advent of Code](https://adventofcode.com) puzzles. Each year is a folder,
each puzzle has one file per language I tried it in.

Puzzle input is not included and neither is the puzzle text — Advent of Code asks people
not to redistribute either. Put your own input in `2026/data/dayNN.txt` and pipe it in.

## Layout

```
2026/
  day01.py    day01.sh    day01.jq
  day02.py    day02.rs    day02.sql
```

Every program reads the input on **stdin** and prints the answer for part 1 then part 2,
one per line.

## Running them

| file | command | needs |
|---|---|---|
| `day01.py` | `python3 day01.py < input` | Python 3.10+ |
| `day01.sh` | `bash day01.sh < input` | bash 4+ (associative arrays) |
| `day01.jq` | `jq -Rsr -f day01.jq < input` | jq |
| `day02.py` | `python3 day02.py < input` | Python 3.10+ |
| `day02.rs` | `rustc -O -o day02 day02.rs && ./day02 < input` | rustc |
| `day02.sql` | `sqlite3 -init day02.sql :memory: < input` | sqlite3 |

Some days are solved more than once on purpose: the second version is usually the one
where the algorithm actually matters, and the rest are there because a different language
made me think about the problem differently.

## Notes on the approaches

- **day 01** is a counting problem: tally the values, rank them, multiply the top three and
  the bottom three. The interesting part is that ties at the cut line make the answer
  ambiguous, so the ranking is made total by breaking ties on value.
- **day 02** is a walk over six states. Part 1 replays it. Part 2 is greedy: always take
  the colour that is furthest ahead of you. The Rust version batches a whole colour at
  once — after `n` uses of one colour the position and the distance both advance by a
  closed form, so the loop only re-picks when a colour runs out. The SQLite version does
  both walks as recursive CTEs with no host code at all.

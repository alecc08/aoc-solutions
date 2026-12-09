#!/usr/bin/env python3
"""Advent of Code 2026 - day 9 (z3): the pipe loop as a pure constraint model.

Constraint: z3 declarative model - part 2 is stated, not algorithmised: one Bool
per candidate edge, degree equations per cell, and the single giant loop enforced
by lazy subtour cuts that z3's own search discharges. No hand-written loop walk.
"""
import sys
from collections import Counter, defaultdict

DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
OPP = {'U': 'D', 'D': 'U', 'L': 'R', 'R': 'L'}
SHAPE_DIRS = {'|': {'U', 'D'}, '-': {'L', 'R'}, 'F': {'D', 'R'},
              '7': {'D', 'L'}, 'L': {'U', 'R'}, 'J': {'U', 'L'}}
DIRS_SHAPE = {frozenset(v): k for k, v in SHAPE_DIRS.items()}
BASE = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}

LARGER = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""

SIX = """...#..
......
F...F.
L..7..
......
...#.."""

EXAMPLES = [(LARGER, 1853455, 2663193), (SIX, 290521, 662985)]


def deduce(rows):
    grid = [list(r) for r in rows]
    h, w = len(grid), len(grid[0])
    changed = True
    while changed:
        changed = False
        for r in range(h):
            for c in range(w):
                if grid[r][c] != '.':
                    continue
                forced, blocked = set(), set()
                for d, (dr, dc) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < h and 0 <= nc < w):
                        blocked.add(d)
                        continue
                    ch = grid[nr][nc]
                    if ch == '#':
                        blocked.add(d)
                    elif ch == '.':
                        pass
                    elif OPP[d] in SHAPE_DIRS[ch]:
                        forced.add(d)
                    else:
                        blocked.add(d)
                avail = set(DIRS) - blocked
                if len(forced) == 2:
                    grid[r][c] = DIRS_SHAPE[frozenset(forced)]
                    changed = True
                elif len(avail) == 2:
                    grid[r][c] = DIRS_SHAPE[frozenset(avail)]
                    changed = True
    return grid


def part1(rows):
    grid = deduce(rows)
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BASE:
                total += BASE[ch] * (1 + r + 1000 * c)
    return total


def part2(rows):
    from z3 import Bool, Sum, If, Or, Not, sat, Solver, is_true
    grid = deduce(rows)
    h, w = len(grid), len(grid[0])

    def inb(r, c):
        return 0 <= r < h and 0 <= c < w

    forced = set()
    for r in range(h):
        for c in range(w):
            X = grid[r][c]
            if X not in SHAPE_DIRS:
                continue
            for d in SHAPE_DIRS[X]:
                dr, dc = DIRS[d]
                nr, nc = r + dr, c + dc
                if inb(nr, nc) and grid[nr][nc] != '#':
                    forced.add((min((r, c), (nr, nc)), max((r, c), (nr, nc))))
    free, seen = [], set()
    for r in range(h):
        for c in range(w):
            if grid[r][c] != '.':
                continue
            for d, (dr, dc) in DIRS.items():
                nr, nc = r + dr, c + dc
                if inb(nr, nc) and grid[nr][nc] == '.':
                    e = (min((r, c), (nr, nc)), max((r, c), (nr, nc)))
                    if e not in forced and e not in seen:
                        seen.add(e)
                        free.append(e)
    req = Counter()
    for (a, b) in forced:
        for cell in (a, b):
            if grid[cell[0]][cell[1]] == '.':
                req[cell] += 1
    need = {}
    for r in range(h):
        for c in range(w):
            if grid[r][c] == '.':
                need[(r, c)] = 2 - req[(r, c)]
    cell_free = defaultdict(list)
    for i, (a, b) in enumerate(free):
        cell_free[a].append(i)
        cell_free[b].append(i)

    s = Solver()
    x = [Bool(f"e{i}") for i in range(len(free))]
    for cell, nd in need.items():
        ids = cell_free[cell]
        if nd == 0:
            s.add(Not(Or([x[i] for i in ids])))
        else:
            s.add(Sum([If(x[i], 1, 0) for i in ids]) == nd)

    def chosen():
        m = s.model()
        return [i for i in range(len(free)) if is_true(m[x[i]])]

    def comps(E):
        adj = defaultdict(list)
        for (a, b) in E:
            adj[a].append(b)
            adj[b].append(a)
        seen2 = set()
        out = []
        for r in range(h):
            for c in range(w):
                if grid[r][c] == '#':
                    continue
                cell = (r, c)
                if cell in seen2:
                    continue
                stk = [cell]
                seen2.add(cell)
                comp = []
                while stk:
                    xx = stk.pop()
                    comp.append(xx)
                    for y in adj[xx]:
                        if y not in seen2:
                            seen2.add(y)
                            stk.append(y)
                out.append(comp)
        return out

    alln = sum(1 for r in range(h) for c in range(w) if grid[r][c] != '#')
    for _ in range(400):
        if s.check() != sat:
            return None
        ch = chosen()
        E = set(forced)
        for i in ch:
            E.add(free[i])
        cs = comps(E)
        if len(cs) == 1:
            break
        proper = [comp for comp in cs if len(comp) < alln]
        if not proper:
            return None
        for comp in proper:
            S = set(comp)
            inS = [i for i in range(len(free)) if free[i][0] in S and free[i][1] in S]
            f_inS = sum(1 for (a, b) in forced if a in S and b in S)
            if inS:
                s.add(Sum([If(x[i], 1, 0) for i in inS]) <= len(S) - 1 - f_inS)
    else:
        return None

    ch = chosen()
    dirs = {cell: set() for cell in need}
    for (a, b) in forced:
        for cell, o in ((a, b), (b, a)):
            if grid[cell[0]][cell[1]] == '.':
                for d, (dr, dc) in DIRS.items():
                    if (cell[0] + dr, cell[1] + dc) == o:
                        dirs[cell].add(d)
    for i in ch:
        a, b = free[i]
        for d, (dr, dc) in DIRS.items():
            if (a[0] + dr, a[1] + dc) == b:
                dirs[a].add(d)
            if (b[0] + dr, b[1] + dc) == a:
                dirs[b].add(d)
    out = [list(r) for r in grid]
    for cell, ds in dirs.items():
        out[cell[0]][cell[1]] = DIRS_SHAPE[frozenset(ds)]
    total = 0
    for r in range(h):
        for c in range(w):
            chx = out[r][c]
            if chx in BASE:
                total += BASE[chx] * (1 + r + 1000 * c)
    return total


def main():
    data = sys.stdin.read()
    rows = [l for l in data.splitlines() if l.strip()]
    print(part1(rows))
    print(part2(rows))


if __name__ == '__main__':
    main()

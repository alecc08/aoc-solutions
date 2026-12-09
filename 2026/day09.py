# Advent of Code 2026 - day 9 (Python)
import sys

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

    def inb(r, c):
        return 0 <= r < h and 0 <= c < w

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
                    if not inb(nr, nc):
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
    from collections import Counter, defaultdict
    from ortools.sat.python import cp_model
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
    free, seen_e = [], set()
    for r in range(h):
        for c in range(w):
            if grid[r][c] != '.':
                continue
            for d, (dr, dc) in DIRS.items():
                nr, nc = r + dr, c + dc
                if inb(nr, nc) and grid[nr][nc] == '.':
                    e = (min((r, c), (nr, nc)), max((r, c), (nr, nc)))
                    if e not in forced and e not in seen_e:
                        seen_e.add(e)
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
    cell_edges = defaultdict(list)
    for i, (a, b) in enumerate(free):
        cell_edges[a].append(i)
        cell_edges[b].append(i)
    N = len(free)
    mdl = cp_model.CpModel()
    x = [mdl.NewBoolVar(f'e{i}') for i in range(N)]
    for cell, nd in need.items():
        mdl.Add(sum(x[i] for i in cell_edges[cell]) == nd)
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 120
    solver.parameters.num_workers = 8

    def solve():
        st = solver.Solve(mdl)
        if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return None
        return [i for i in range(N) if solver.Value(x[i])]

    def comps_of(E):
        adj = defaultdict(list)
        for (a, b) in E:
            adj[a].append(b)
            adj[b].append(a)
        seen = set()
        comps = []
        for r in range(h):
            for c in range(w):
                if grid[r][c] == '#':
                    continue
                cell = (r, c)
                if cell in seen:
                    continue
                stk = [cell]
                seen.add(cell)
                comp = []
                while stk:
                    xx = stk.pop()
                    comp.append(xx)
                    for y in adj[xx]:
                        if y not in seen:
                            seen.add(y)
                            stk.append(y)
                comps.append(comp)
        return comps

    chosen = solve()
    if chosen is None:
        return None
    allcells = {(r, c) for r in range(h) for c in range(w) if grid[r][c] != '#'}
    for _ in range(600):
        E = set(forced)
        for i in chosen:
            E.add(free[i])
        comps = comps_of(E)
        if len(comps) == 1:
            break
        proper = [comp for comp in comps if len(comp) < len(allcells)]
        if not proper:
            return None
        for comp in proper:
            S = set(comp)
            inS = [i for i in range(N) if free[i][0] in S and free[i][1] in S]
            f_inS = sum(1 for (a, b) in forced if a in S and b in S)
            mdl.Add(sum(x[i] for i in inS) <= len(S) - 1 - f_inS)
        chosen = solve()
        if chosen is None:
            return None
    dirs = {cell: set() for cell in need}
    for (a, b) in forced:
        for cell, o in ((a, b), (b, a)):
            if grid[cell[0]][cell[1]] == '.':
                for d, (dr, dc) in DIRS.items():
                    if (cell[0] + dr, cell[1] + dc) == o:
                        dirs[cell].add(d)
    for i in chosen:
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
            ch = out[r][c]
            if ch in BASE:
                total += BASE[ch] * (1 + r + 1000 * c)
    return total


def main():
    data = sys.stdin.read()
    rows = [l for l in data.splitlines() if l.strip()]
    print(part1(rows))
    print(part2(rows))


if __name__ == '__main__':
    main()

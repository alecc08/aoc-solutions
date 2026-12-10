# Advent of Code 2026 - day 10 (Python)
import sys
import heapq
from collections import deque

EX1 = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

EXAMPLES = [(EX1, "48384", "11424")]

def hungarian(cost):
    n = len(cost)
    m = len(cost[0])
    INF = 10**18
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
            j1 = 0
            r0 = cost[i0 - 1]
            ui0 = u[i0]
            for j in range(1, m + 1):
                if not used[j]:
                    cur = r0[j - 1] - ui0 - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    return -v[0]

def solve_p1_region(grid):
    h, w = len(grid), len(grid[0])
    robots = []
    shelters = []
    for r in range(h):
        for c in range(w):
            ch = grid[r][c]
            if ch == '@':
                robots.append((r, c))
            elif ch == 'S':
                shelters.append((r, c))
    s_idx = {pos: i for i, pos in enumerate(shelters)}
    k, m = len(robots), len(shelters)
    INF = 10**9
    cost = [[INF] * m for _ in range(k)]
    for i, (sr, sc) in enumerate(robots):
        dist = [[-1] * w for _ in range(h)]
        dist[sr][sc] = 0
        q = deque([(sr, sc)])
        while q:
            r, c = q.popleft()
            d = dist[r][c]
            if (r, c) in s_idx:
                cost[i][s_idx[(r, c)]] = d
            nd = d + 1
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if 0 <= nr < h and 0 <= nc < w and dist[nr][nc] == -1 and grid[nr][nc] != '#':
                    dist[nr][nc] = nd
                    q.append((nr, nc))
    return hungarian(cost)

def solve_p2_region(grid):
    h, w = len(grid), len(grid[0])
    robots = [(r, c) for r in range(h) for c in range(w) if grid[r][c] == '@']
    k = len(robots)
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    comps = []
    goals = []
    nxt_all = []
    prev_all = []
    d1_all = []
    for sr, sc in robots:
        cells = [(sr, sc)]
        idx = {(sr, sc): 0}
        q = deque([(sr, sc)])
        goal = -1
        while q:
            r, c = q.popleft()
            if grid[r][c] == 'S':
                goal = idx[(r, c)]
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != '#' and (nr, nc) not in idx:
                    idx[(nr, nc)] = len(cells)
                    cells.append((nr, nc))
                    q.append((nr, nc))
        n = len(cells)
        nxt = [[0] * n for _ in range(4)]
        prv = [[[] for _ in range(n)] for _ in range(4)]
        for u, (r, c) in enumerate(cells):
            for d, (dr, dc) in enumerate(dirs):
                v = idx.get((r + dr, c + dc), u)
                nxt[d][u] = v
                prv[d][v].append(u)
        d1 = [-1] * n
        d1[goal] = 0
        q = deque([goal])
        while q:
            u = q.popleft()
            nd = d1[u] + 1
            for d in range(4):
                for pu in prv[d][u]:
                    if d1[pu] == -1:
                        d1[pu] = nd
                        q.append(pu)
        goals.append(goal)
        nxt_all.append(nxt)
        prev_all.append(prv)
        d1_all.append(d1)
        comps.append(n)
    start_state = (0,) * k
    goal_state = tuple(goals)
    if start_state == goal_state:
        return 0
    pair_d = []
    if k >= 3:
        for i in range(k):
            ni, pi, gi = comps[i], prev_all[i], goals[i]
            for j in range(i + 1, k):
                nj, pj, gj = comps[j], prev_all[j], goals[j]
                dist = [-1] * (ni * nj)
                gidx = gi * nj + gj
                dist[gidx] = 0
                q = deque([gidx])
                while q:
                    cur = q.popleft()
                    u, v = divmod(cur, nj)
                    nd = dist[cur] + 1
                    for d in range(4):
                        for pu in pi[d][u]:
                            base = pu * nj
                            for pv in pj[d][v]:
                                nidx = base + pv
                                if dist[nidx] == -1:
                                    dist[nidx] = nd
                                    q.append(nidx)
                pair_d.append((i, j, nj, dist))
    INF = 10**9
    def heur(st):
        if k < 3:
            best = 0
            for i in range(k):
                val = d1_all[i][st[i]]
                if val < 0:
                    return INF
                if val > best:
                    best = val
            return best
        best = 0
        for i, j, nj, dist in pair_d:
            val = dist[st[i] * nj + st[j]]
            if val < 0:
                return INF
            if val > best:
                best = val
        return best
    h0 = heur(start_state)
    pq = [(h0, 0, start_state)]
    best_g = {start_state: 0}
    while pq:
        f, g, st = heapq.heappop(pq)
        if g > best_g.get(st, INF):
            continue
        if st == goal_state:
            return g
        ng = g + 1
        for d in range(4):
            nst = tuple(nxt_all[i][d][st[i]] for i in range(k))
            if nst == st:
                continue
            if ng < best_g.get(nst, INF):
                nh = heur(nst)
                if nh < INF:
                    best_g[nst] = ng
                    heapq.heappush(pq, (ng + nh, ng, nst))
    return -1

def part1(raw):
    blocks = [b.splitlines() for b in raw.strip().split("\n\n") if b.strip()]
    prod = 1
    for g in blocks:
        prod *= solve_p1_region(g)
    return prod

def part2(raw):
    blocks = [b.splitlines() for b in raw.strip().split("\n\n") if b.strip()]
    prod = 1
    for g in blocks:
        prod *= solve_p2_region(g)
    return prod

if __name__ == "__main__":
    raw = sys.stdin.read().strip()
    print(part1(raw))
    print(part2(raw))

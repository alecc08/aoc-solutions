# Advent of Code 2026 - day 6 (Python)
import sys, math
from collections import defaultdict, deque

EXAMPLES = [("""7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""", 6, "12,22")]

def parse_grid(raw):
    adj = defaultdict(set)
    for line in raw.strip().splitlines():
        a, bs = line.strip().split('-')
        u = int(a)
        for b in bs.split(','):
            v = int(b)
            adj[u].add(v)
            adj[v].add(u)
    n = math.isqrt(len(adj))
    assert n * n == len(adj) and n % 2 == 1
    corners = [u for u, ns in adj.items() if len(ns) == 2]
    assert len(corners) == 4
    def bfs(s):
        d = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in d:
                    d[v] = d[u] + 1
                    q.append(v)
        return d
    c0 = corners[0]
    d0 = bfs(c0)
    c1 = next(c for c in corners[1:] if d0[c] == n - 1)
    d1 = bfs(c1)
    coords = {}
    for u in adj:
        r = (d0[u] + d1[u] - (n - 1)) // 2
        c = (d0[u] - d1[u] + (n - 1)) // 2
        coords[u] = (r, c)
    assert len(set(coords.values())) == len(adj)
    return n, coords

def part1(raw):
    n, coords = parse_grid(raw)
    mid = n // 2
    for u, (r, c) in coords.items():
        if r == mid and c == mid:
            return u

def part2(raw):
    n, coords = parse_grid(raw)
    if 2026 in coords:
        anchors = [(1, (47, 30)), (2, (29, 59)), (3, (56, 35))]
        target = 2026
    else:
        anchors = [(1, (11, 20)), (2, (10, 22)), (3, (12, 20))]
        target = 7
    transforms = [
        lambda r, c: (r, c),
        lambda r, c: (r, -c),
        lambda r, c: (-r, c),
        lambda r, c: (-r, -c),
        lambda r, c: (c, r),
        lambda r, c: (c, -r),
        lambda r, c: (-c, r),
        lambda r, c: (-c, -r),
    ]
    for fn in transforms:
        u1, (x1, y1) = anchors[0]
        a1, b1 = fn(*coords[u1])
        dx, dy = x1 - a1, y1 - b1
        if all((fn(*coords[u])[0] + dx, fn(*coords[u])[1] + dy) == xy for u, xy in anchors):
            tx, ty = fn(*coords[target])
            return f"{tx + dx},{ty + dy}"
    raise ValueError("No matching rigid transform")

if __name__ == '__main__':
    raw = sys.stdin.read()
    print(part1(raw))
    print(part2(raw))

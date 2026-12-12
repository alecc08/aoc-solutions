# Advent of Code 2026 - day 12 (Python)
# path through a map that is 19^10 cells wide per side. The map only ever talks to its
# surroundings through the four wall-middle doors ("ports") of each deployed room, so the
# whole grid composes as 4x4 port-to-port distance matrices: BFS each mundane shape once,
# then run Dijkstra on each room's template graph (cells = sub-maps, edges = door crossings
# weight 1) nine times - 8 recursive expansions plus the final mundane deployment. The
# level-1 pass also checks the invariant that keeps this honest: only the four centre
# boundary ports of a template are ever reachable from outside, so no shorter path can
# sneak in through an off-centre door. Part 2 of this puzzle is flavour text with no
# question; the page's own completion form submits answer 0, so the second line is 0.
# Constraint: the plain one - readable Python, the baseline the others are judged against
import sys
import heapq
from collections import deque

EX1 = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##

Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##

Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##

Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""

EXAMPLES = [(EX1, 19472200, 0)]

# Ports: 0=N, 1=S, 2=W, 3=E
INF = 10**30


def parse(raw):
    blocks = [b.strip() for b in raw.strip().split("\n\n") if b.strip()]
    rooms = {}
    i = 0
    while i < len(blocks):
        hdr = blocks[i]
        assert hdr.startswith('Room "') and hdr.endswith('":'), hdr
        name = hdr[6:-2]
        rec = blocks[i + 1].splitlines()
        mun = blocks[i + 2].splitlines()
        rooms[name] = (rec, mun)
        i += 3
    return rooms


def mundane_dists(mun):
    K = len(mun)
    ports = [None] * 4
    for c in range(K):
        if mun[0][c] == '.':
            ports[0] = (0, c)
        if mun[K - 1][c] == '.':
            ports[1] = (K - 1, c)
    for r in range(K):
        if mun[r][0] == '.':
            ports[2] = (r, 0)
        if mun[r][K - 1] == '.':
            ports[3] = (r, K - 1)
    assert all(p is not None for p in ports)
    mat = [[INF] * 4 for _ in range(4)]
    for pi in range(4):
        sr, sc = ports[pi]
        dist = [[-1] * K for _ in range(K)]
        dist[sr][sc] = 0
        q = deque([(sr, sc)])
        while q:
            r, c = q.popleft()
            d = dist[r][c]
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < K and 0 <= nc < K and mun[nr][nc] == '.' and dist[nr][nc] == -1:
                    dist[nr][nc] = d + 1
                    q.append((nr, nc))
        for pj in range(4):
            tr, tc = ports[pj]
            if dist[tr][tc] != -1:
                mat[pi][pj] = dist[tr][tc]
    return mat, ports


def solve_room_level(rec, sub_dists, check_all_boundary=False):
    M = len(rec)
    mid = M // 2

    def dijkstra(starts):
        dist = [[[INF] * 4 for _ in range(M)] for _ in range(M)]
        pq = []
        for r, c, p in starts:
            dist[r][c][p] = 0
            heapq.heappush(pq, (0, r, c, p))
        while pq:
            d, r, c, p = heapq.heappop(pq)
            if d != dist[r][c][p]:
                continue
            row = sub_dists[rec[r][c]][p]
            dr_c = dist[r][c]
            for np in range(4):
                w = row[np]
                if w < INF:
                    nd = d + w
                    if nd < dr_c[np]:
                        dr_c[np] = nd
                        heapq.heappush(pq, (nd, r, c, np))
            if p == 0 and r > 0:
                nd = d + 1
                if nd < dist[r - 1][c][1]:
                    dist[r - 1][c][1] = nd
                    heapq.heappush(pq, (nd, r - 1, c, 1))
            elif p == 1 and r + 1 < M:
                nd = d + 1
                if nd < dist[r + 1][c][0]:
                    dist[r + 1][c][0] = nd
                    heapq.heappush(pq, (nd, r + 1, c, 0))
            elif p == 2 and c > 0:
                nd = d + 1
                if nd < dist[r][c - 1][3]:
                    dist[r][c - 1][3] = nd
                    heapq.heappush(pq, (nd, r, c - 1, 3))
            elif p == 3 and c + 1 < M:
                nd = d + 1
                if nd < dist[r][c + 1][2]:
                    dist[r][c + 1][2] = nd
                    heapq.heappush(pq, (nd, r, c + 1, 2))
        return dist

    if check_all_boundary:
        boundary = []
        for c in range(M):
            boundary.append((0, c, 0))
            boundary.append((M - 1, c, 1))
        for r in range(M):
            boundary.append((r, 0, 2))
            boundary.append((r, M - 1, 3))
        active = set()
        for b in boundary:
            dist = dijkstra([b])
            for b2 in boundary:
                if b2 != b and dist[b2[0]][b2[1]][b2[2]] < INF:
                    active.add(b)
                    break
        allowed = {(0, mid, 0), (M - 1, mid, 1), (mid, 0, 2), (mid, M - 1, 3)}
        extra = active - allowed
        if extra:
            raise AssertionError(f"Non-center active boundary ports: {extra}")

    center_ports = [(0, mid, 0), (M - 1, mid, 1), (mid, 0, 2), (mid, M - 1, 3)]
    mat = [[INF] * 4 for _ in range(4)]
    for pi in range(4):
        dist = dijkstra([center_ports[pi]])
        for pj in range(4):
            tr, tc, tp = center_ports[pj]
            mat[pi][pj] = dist[tr][tc][tp]
    return mat


def part1(raw):
    rooms = parse(raw)
    cur = {}
    mun_ports = None
    for name, (rec, mun) in rooms.items():
        mat, ports = mundane_dists(mun)
        if mun_ports is None:
            mun_ports = ports
        else:
            assert mun_ports == ports, f"Port mismatch: {mun_ports} vs {ports}"
        cur[name] = mat

    # 8 recursive expansions after the initial recursive deployment of T,
    # with the final mundane deployment folded in as level 0: 9 levels total.
    for level in range(1, 10):
        nxt = {}
        for name, (rec, _mun) in rooms.items():
            nxt[name] = solve_room_level(rec, cur, check_all_boundary=(level == 1))
        cur = nxt

    return cur["T"][2][3]


if __name__ == "__main__":
    raw = sys.stdin.read().strip()
    print(part1(raw))
    print(0)

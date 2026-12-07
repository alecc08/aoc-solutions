# Advent of Code 2026 - day 7 (Python)
import re, sys
from collections import defaultdict, deque
from fractions import Fraction

def parse(raw):
    eqs, adj = [], defaultdict(set)
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = re.fullmatch(r'([A-Z]+) is at (-?\d+),(-?\d+)', line)
        if m:
            eqs.append(({m[1]: 1}, int(m[2]), int(m[3])))
            continue
        m = re.fullmatch(r'([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)', line)
        if m:
            eqs.append(({m[1]: 1, m[4]: -1}, int(m[2]), int(m[3])))
            adj[m[1]].add(m[4]); adj[m[4]].add(m[1])
            continue
        m = re.fullmatch(r'([A-Z]+) is between ([A-Z]+) and ([A-Z]+)', line)
        if m:
            eqs.append(({m[1]: 2, m[2]: -1, m[3]: -1}, 0, 0))
            adj[m[1]].update([m[2], m[3]])
            adj[m[2]].update([m[1], m[3]])
            adj[m[3]].update([m[1], m[2]])
            continue
        raise ValueError('bad line: ' + line)
    return eqs, adj

def solve_target(raw, target):
    eqs, adj = parse(raw)
    comp = {target}
    if target in adj:
        q = deque([target])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in comp:
                    comp.add(v); q.append(v)
    pivots = {}
    for terms, rx, ry in eqs:
        if not any(v in comp for v in terms):
            continue
        row = dict(terms)
        while row:
            pv0 = next((v for v in row if v in pivots), None)
            if pv0 is None:
                break
            c = row[pv0]
            prow, prx, pry = pivots[pv0]
            for pv, pc in prow.items():
                nv = row.get(pv, 0) - c * pc
                if nv:
                    row[pv] = nv
                else:
                    row.pop(pv)
            rx -= c * prx
            ry -= c * pry
        if not row:
            continue
        non_t = [v for v in row if v != target]
        pv = non_t[0] if non_t else target
        inv = Fraction(1) / row[pv]
        row = {v: c * inv for v, c in row.items()}
        rx *= inv
        ry *= inv
        if pv == target:
            assert len(row) == 1 and rx.denominator == 1 and ry.denominator == 1
            return f"{rx.numerator},{ry.numerator}"
        pivots[pv] = (row, rx, ry)
    raise ValueError(f'could not determine {target}')

EX1 = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

EX2 = """A is at 0,0
X is between A and B
B is +2,+4 from X"""

EXAMPLES = [(EX1, "10185,13797", None), (EX2, None, "2,4")]

def main():
    raw = sys.stdin.read()
    for t in ('SHOVEL', 'X'):
        try:
            print(solve_target(raw, t))
        except ValueError:
            print('0,0')

if __name__ == '__main__':
    main()

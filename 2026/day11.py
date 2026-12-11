# Advent of Code 2026 - day 11 (Python)
import re
import sys

EX = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""
EXAMPLES = [(EX, 3545, 40)]

LINE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$")
INF = 10 ** 30


def parse(data):
    ops = []
    for line in data.strip().splitlines():
        if not line.strip():
            continue
        add_x, sub_y, op, y = LINE.match(line.strip()).groups()
        ops.append((add_x, sub_y, op, int(y) if op else None))
    return ops


def part1(ops):
    acc = 2026
    for add_x, sub_y, op, y in ops:
        if op and not (acc < y if op == "<" else acc > y):
            continue
        acc = acc + int(add_x) if add_x is not None else int(sub_y) - acc
    return acc


def part2(ops):
    # Backward: sets of acc values (union of intervals) that reach 2026.
    # Forward piece-sweep is ~10^13 pieces; pulled back through the reversed
    # instructions the set stays a sortable union of intervals (peaks ~127k).
    sets = [(2026, 2026)]
    for add_x, sub_y, op, y in reversed(ops):
        nxt = []
        for lo, hi in sets:
            if add_x is not None:
                t = (lo - int(add_x), hi - int(add_x))
            else:
                t = (int(sub_y) - hi, int(sub_y) - lo)
            if op:
                # guard-true branch: intersect with guard region
                glo, ghi = (-INF, y - 1) if op == "<" else (y + 1, INF)
                a, b = max(t[0], glo), min(t[1], ghi)
                if a <= b:
                    nxt.append((a, b))
                # guard-false branch: instruction skipped, whole set passes
                a, b = (max(lo, y), min(hi, INF)) if op == "<" else (max(lo, -INF), min(hi, y))
                if a <= b:
                    nxt.append((a, b))
            else:
                nxt.append(t)
        nxt.sort()
        sets = []
        for lo, hi in nxt:
            if sets and lo <= sets[-1][1] + 1:
                sets[-1] = (sets[-1][0], max(hi, sets[-1][1]))
            else:
                sets.append((lo, hi))
    return sum(hi - lo + 1 for lo, hi in sets)


def main():
    data = sys.stdin.read()
    for ex, e1, e2 in EXAMPLES:
        ops = parse(ex)
        assert part1(ops) == e1, (part1(ops), e1)
        assert part2(ops) == e2, (part2(ops), e2)
    ops = parse(data)
    print(part1(ops))
    print(part2(ops))


if __name__ == "__main__":
    main()

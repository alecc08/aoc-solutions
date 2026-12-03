# Advent of Code 2026 - day 3 (Python)
# Constraint: the plain one - readable Python, the baseline the others are judged against
import sys


def load(text):
    rows = []
    for line in text.splitlines():
        if not line.strip():
            continue
        m = 0
        for i, ch in enumerate(line):
            if ch == '#':
                m |= 1 << i
        rows.append(m)
    return rows


def solve_p1(rows):
    total = 0
    H = len(rows)
    for i in range(H):
        ri = rows[i]
        if ri:
            for j in range(i + 1, H):
                d = j - i
                m = ri & rows[j]
                if m:
                    total += (m & (m >> d)).bit_count()
    return total


def solve_p2(rows):
    pts = []
    for y, m in enumerate(rows):
        while m:
            b = m & -m
            pts.append((b.bit_length() - 1, y))
            m ^= b
    S = set(pts)
    n = len(pts)
    cnt = 0
    for i in range(n):
        ax, ay = pts[i]
        for j in range(i + 1, n):
            bx, by = pts[j]
            dx, dy = bx - ax, by - ay
            if (ax - dy, ay + dx) in S and (bx - dy, by + dx) in S:
                cnt += 1
            if (ax + dy, ay - dx) in S and (bx + dy, by - dx) in S:
                cnt += 1
    return cnt // 4


def main():
    rows = load(sys.stdin.read())
    print(solve_p1(rows))
    print(solve_p2(rows))


E1 = "#...#\n.....\n.....\n.....\n#...#"
E2 = "#.###\n.##.#\n##.##\n.#.#.\n.##.#"
E3 = "#####\n#####\n#####\n#####\n#####"
E4 = "#######\n#######\n#######\n#######\n#######\n#######\n#######"
EXAMPLES = [(E1, 1, None),
            (".#..#\n.....\n.....\n.#..#\n.....", 1, None),
            (".....\n.....\n.##..\n.##..\n.....", 1, None),
            (E2, 1, None),
            ("#..#\n.##.\n.##.\n#..#", 2, None),
            ("#...#\n.....\n..#.#\n.....\n#.#.#", 2, None),
            ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2, None),
            (".##..\n.##.#\n.....\n#.##.\n..##.", 2, None),
            ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5, None),
            (E3, 30, None),
            (E1, None, 1),
            (E2, None, 5),
            (E3, None, 50),
            (E4, None, 196)]

if __name__ == "__main__":
    main()

# Advent of Code 2026 - day 5 (Python)
import sys

EXAMPLES = [("[9] [*9] [/2] [1->9] [oct] [bksp]", 4268)]

def step(v, b):
    if b == "oct": return int(oct(v)[2:])
    if b == "bksp": return v // 10
    if b[0] == "*": return v * int(b[1:])
    if b[0] == "/": return v // int(b[1:])
    if "->" in b:
        a, c = b.split("->")
        return int(str(v).replace(a, c))
    return int(str(v) + b)

def part1(data):
    btns = [t[1:-1] for t in data.strip().split()]
    seen = cur = {0}
    for _ in range(3):
        cur = {step(v, b) for v in cur for b in btns}
        seen |= cur
    return sum(seen)

EXAMPLES_P2 = [("[9] [*9] [/2] [1->9] [oct] [bksp]", 35332647)]

def part2(data):
    btns = [t[1:-1] for t in data.strip().split()]
    seen = {0}
    q = [0]
    for v in q:
        for b in btns:
            nv = step(v, b)
            if nv < 10000 and nv not in seen:
                seen.add(nv)
                q.append(nv)
    return sum(seen)

if __name__ == "__main__":
    raw = sys.stdin.read()
    print(part1(raw))
    print(part2(raw))

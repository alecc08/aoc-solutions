# Advent of Code 2026 - day 8 (Python)
import sys
from math import isqrt

def parse(text):
    seed = start = length = None
    for line in text.splitlines():
        if line.startswith("Seed:"):
            seed = line.split(":", 1)[1].strip()
        elif line.startswith("Password start:"):
            start = int(line.split(":", 1)[1])
        elif line.startswith("Password length:"):
            length = int(line.split(":", 1)[1])
    return seed, start, length

def char_at(seed, p):
    n = len(seed)
    while p >= n:
        d = p - n
        j = (isqrt(8 * d + 1) - 1) // 2
        while n + j * (j + 1) // 2 <= p:
            j += 1
        while j > 1 and n + j * (j - 1) // 2 > p:
            j -= 1
        r = p - (n + j * (j - 1) // 2)
        p = 2 * j - 2 - r
    return seed[p]

def part1(text):
    seed, start, length = parse(text)
    s = list(seed)
    step = 1
    while len(s) < start + length - 1:
        s.extend(reversed(s[step - 1:step - 1 + step]))
        step += 1
    return "".join(s[start - 1:start - 1 + length])

def part2(text):
    seed, start, length = parse(text)
    start += 100000000000000
    return "".join(char_at(seed, start - 1 + i) for i in range(length))

EXAMPLES = [("Seed: abcde\nPassword start: 60\nPassword length: 8\n", "dceacbed", "edebcaac")]

if __name__ == "__main__":
    t = sys.stdin.read()
    print(part1(t))
    print(part2(t))

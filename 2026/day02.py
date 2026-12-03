# Advent of Code 2026 - day 2 (Python)
# Run: python3 day02.py < input
import sys
from collections import Counter
IDX = {c: i for i, c in enumerate("roygbv")}
prog = [c for c in sys.stdin.read() if c in IDX]

def run(seqs):
    pos = tot = 0
    for c in seqs:
        d = (IDX[c] - pos) % 6 or 6
        tot += d
        pos = (pos + d) % 6
    return tot

print(run(prog))
cnt = Counter(prog)
pos = tot = 0
for _ in prog:
    c = max((c for c in IDX if cnt[c]), key=lambda c: (IDX[c] - pos) % 6 or 6)
    cnt[c] -= 1
    d = (IDX[c] - pos) % 6 or 6
    tot += d
    pos = (pos + d) % 6
print(tot)

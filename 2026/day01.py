# Advent of Code 2026 - day 1 (Python)
# Run: python3 day01.py < input
import sys
from collections import Counter

c = Counter(int(x) for x in sys.stdin.read().split())
top = [n for n, _ in c.most_common()]
p1 = 1
for n in top[:3]:
    p1 *= n
p2 = 1
for n in top[::-1][:3]:
    p2 *= n
print(p1)
print(p2)

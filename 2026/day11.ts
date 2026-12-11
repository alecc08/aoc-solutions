// Advent of Code 2026 - day 11 (TypeScript)
//
// The machine: acc starts at the input x, and each instruction either adds a
// constant (acc += v) or reflects (acc = v - acc), optionally guarded by a
// comparison against a constant. Part 1 runs it once with x = 2026.
//
// Part 2 counts every integer x that ends at 2026. Forward, the set of x that
// reach any given value fragments into ~10^13 affine pieces — hopeless. The
// trick is to run the *preimage* backwards instead: keep the set of acc values
// that still finish at 2026, and pull it back through the instructions in
// reverse. Each instruction maps a union of intervals to at most two unions of
// intervals (guard-true and guard-false branches), and sorting+merging keeps
// the family small — the whole answer is one final sum of interval widths.

const INF = 10n ** 30n;

interface Op {
  add: bigint | null; // acc = acc + add
  sub: bigint | null; // acc = sub - acc
  lt: bigint | null;  // guard: if acc < lt
  gt: bigint | null;  // guard: if acc > gt
}

const LINE =
  /acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$/;

function parse(text: string): Op[] {
  const ops: Op[] = [];
  for (const raw of text.split("\n")) {
    const line = raw.trim();
    if (!line) continue;
    const m = LINE.exec(line);
    if (!m) throw new Error(`bad instruction: ${line}`);
    const [, add, sub, op, y] = m;
    ops.push({
      add: add === undefined ? null : BigInt(add),
      sub: sub === undefined ? null : BigInt(sub),
      lt: op === "<" ? BigInt(y!) : null,
      gt: op === ">" ? BigInt(y!) : null,
    });
  }
  return ops;
}

type Interval = [bigint, bigint]; // inclusive

function part1(ops: Op[]): bigint {
  let acc = 2026n;
  for (const { add, sub, lt, gt } of ops) {
    if (lt !== null && !(acc < lt)) continue;
    if (gt !== null && !(acc > gt)) continue;
    acc = add !== null ? acc + add : sub! - acc;
  }
  return acc;
}

function part2(ops: Op[]): bigint {
  let sets: Interval[] = [[2026n, 2026n]];
  for (let i = ops.length - 1; i >= 0; i--) {
    const { add, sub, lt, gt } = ops[i];
    const nxt: Interval[] = [];
    for (const [lo, hi] of sets) {
      // preimage of the interval under the instruction itself
      const t: Interval =
        add !== null ? [lo - add, hi - add] : [sub! - hi, sub! - lo];
      if (lt === null && gt === null) {
        nxt.push(t);
        continue;
      }
      const bound = lt ?? gt!;
      const isLt = lt !== null;
      // guard-true branch: the instruction ran, so t must satisfy the guard
      const glo = isLt ? -INF : bound + 1n;
      const ghi = isLt ? bound - 1n : INF;
      const a = t[0] > glo ? t[0] : glo;
      const b = t[1] < ghi ? t[1] : ghi;
      if (a <= b) nxt.push([a, b]);
      // guard-false branch: instruction skipped, source values pass through
      const flo = isLt ? bound : -INF;
      const fhi = isLt ? INF : bound;
      const c = lo > flo ? lo : flo;
      const d = hi < fhi ? hi : fhi;
      if (c <= d) nxt.push([c, d]);
    }
    nxt.sort((p, q) => (p[0] < q[0] ? -1 : p[0] > q[0] ? 1 : 0));
    const merged: Interval[] = [];
    for (const iv of nxt) {
      const last = merged[merged.length - 1];
      if (last && iv[0] <= last[1] + 1n) {
        if (iv[1] > last[1]) last[1] = iv[1];
      } else {
        merged.push([iv[0], iv[1]]);
      }
    }
    sets = merged;
  }
  let total = 0n;
  for (const [lo, hi] of sets) total += hi - lo + 1n;
  return total;
}

const text = await Bun.stdin.text();
const ops = parse(text);
console.log(part1(ops).toString());
console.log(part2(ops).toString());

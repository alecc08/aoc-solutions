# Advent of Code 2026 - day 8 (awk)
# popped through a tiny postfix stack machine (ev/push/pop); awk supplies only
# strings, control flow and output. dc and gnuplot are not installed, so this
# is the sanctioned RPN-in-awk stand-in for the day's dc plan.
# Constraint: weird language - every number in the position trace is pushed and
function push(x) { st[++sp] = x }
function pop()   { return st[sp--] }
function ev(t,   a, nn, i, op, x) {
  nn = split(t, a, " ")
  sp = 0
  for (i = 1; i <= nn; i++) {
    op = a[i]
    if      (op == "+")  { x = pop(); push(pop() + x) }
    else if (op == "-")  { x = pop(); push(pop() - x) }
    else if (op == "*")  { x = pop(); push(pop() * x) }
    else if (op == "/")  { x = pop(); push(pop() / x) }
    else if (op == "sq") { push(sqrt(pop())) }
    else if (op in V)    { push(V[op]) }
    else                 { push(op + 0) }
  }
  return st[1]
}
# Position p (0-based) of the infinitely extended string, traced backwards
# through the chunk that contains it - the string itself is never built.
function trace(s, p0,   n, j, r, p) {
  n = length(s)
  V["n"] = n
  p = p0
  while (p >= n) {
    V["p"] = p
    j = int(ev("p n - 8 * 1 + sq 1 - 2 /"))
    while (n + j * (j + 1) / 2 <= p) j++
    while (j > 1 && n + j * (j - 1) / 2 > p) j--
    V["j"] = j
    r = ev("p n - j j 1 - * 2 / -")
    V["r"] = r
    p = ev("j 2 * 2 - r -")
  }
  return substr(s, p + 1, 1)
}
$1 == "Seed:" { seed = $2 }
$1 == "Password" && $2 == "start:"  { start = $3 }
$1 == "Password" && $2 == "length:" { len = $3 }
END {
  # Part 1: grow the string until the password window fits, then slice it.
  s = seed; k = 1; need = start + len - 1
  while (length(s) < need) {
    seg = ""
    for (i = 0; i < k; i++) seg = seg substr(s, 2 * k - 1 - i, 1)
    s = s seg
    k++
  }
  print substr(s, start, len)
  # Part 2: same password, start shifted by 100000000000000.
  out = ""
  for (i = 0; i < len; i++)
    out = out trace(seed, start - 1 + 100000000000000 + i)
  print out
}

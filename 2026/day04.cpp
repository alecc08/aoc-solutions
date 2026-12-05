// Advent of Code 2026 - day 4 (C++)
// fold over the six colours answers "is there a conflicting pair at distance d" on
// 64-bit bitmasks, and a second short-circuiting fold tree over 8192 candidate k values
// returns the smallest k that divides no conflict-distance. main() is I/O only.
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using W64 = unsigned long long;

static inline bool atDist(const vector<W64>& bc, const vector<W64>& oth, int d) {
  int wd = d >> 6, bd = d & 63, W = (int)bc.size();
  for (int w = 0; w + wd < W; ++w) {
    W64 s = bc[w + wd] >> bd;
    if (bd && w + wd + 1 < W) s |= bc[w + wd + 1] << (64 - bd);
    if (s & oth[w]) return true;
  }
  return false;
}
template <size_t... I>
static bool conflict(const array<vector<W64>, 6>& B, const array<vector<W64>, 6>& O,
                     int d, index_sequence<I...>) {
  return (atDist(B[I], O[I], d) || ...);
}
static vector<W64> mkO(const vector<W64>& Bc, const vector<W64>& K) {
  vector<W64> v(Bc.size());
  for (size_t w = 0; w < v.size(); ++w) v[w] = K[w] & ~Bc[w];
  return v;
}
template <size_t... I>
static void build(const string& s, array<vector<W64>, 6>& B, array<vector<W64>, 6>& O,
                  index_sequence<I...>) {
  static const char C[6] = {'r', 'o', 'y', 'g', 'b', 'v'};
  int n = (int)s.size(), W = (n + 63) >> 6;
  ((B[I].assign(W, 0), O[I].assign(W, 0)), ...);
  vector<int> col(n, -1);
  for (int i = 0; i < n; ++i) for (int c = 0; c < 6; ++c) if (s[i] == C[c]) col[i] = c;
  for (int i = 0; i < n; ++i) if (col[i] >= 0) B[col[i]][i >> 6] |= W64(1) << (i & 63);
  vector<W64> K(W, 0);
  for (int c = 0; c < 6; ++c) for (int w = 0; w < W; ++w) K[w] |= B[c][w];
  ((O[I] = mkO(B[I], K)), ...);
}
template <size_t K> static bool tryK(const vector<char>& D, int& ans) {
  int k = (int)K + 1;
  for (size_t m = k; m < D.size(); m += k) if (D[m]) return false;
  ans = k;
  return true;
}
// The template scan is a binary split of the candidate range: leaves are short
// (<= 64-term) folds, so the compiler never has to hold one 8192-term expression.
// (A single make_index_sequence<8192> fold compiles in seconds on one gcc snapshot
// and never finishes on the next - the algorithm is the same, the parser chokes.)
template <size_t Begin, size_t... K>
static bool scanLeaf(const vector<char>& D, int& ans, index_sequence<K...>) {
  return (tryK<Begin + K>(D, ans) || ...);
}
template <size_t Begin, size_t N>
static bool scanK(const vector<char>& D, int& ans) {
  if constexpr (N > 64)
    return scanK<Begin, N / 2>(D, ans) || scanK<Begin + N / 2, N - N / 2>(D, ans);
  else
    return scanLeaf<Begin>(D, ans, make_index_sequence<N>{});
}
template <size_t N>
static int firstGood(const vector<char>& D) {
  int ans = -1;
  scanK<0, N>(D, ans);
  return ans;
}
static int minInstr(const string& s) {
  int n = (int)s.size();
  if (!n) return 0;
  array<vector<W64>, 6> B, O;
  build(s, B, O, make_index_sequence<6>{});
  vector<char> D(n + 1, 0);
  for (int d = 1; d < n; ++d) if (conflict(B, O, d, make_index_sequence<6>{})) D[d] = 1;
  int ans = firstGood<8192>(D);
  for (int k = 8193; ans < 0 && k <= n; ++k) {
    bool bad = false;
    for (int m = k; m <= n; m += k) if (D[m]) { bad = true; break; }
    if (!bad) ans = k;
  }
  return ans;
}
int main() {
  ios::sync_with_stdio(false);
  string ln, big, part;
  vector<string> lines;
  while (getline(cin, ln)) {
    part.clear();
    for (char ch : ln) if (ch == '?' || strchr("roygbv", ch)) part += ch;
    if (!part.empty()) { lines.push_back(part); big += part; }
  }
  long long p1 = 0;
  for (auto& l : lines) p1 += minInstr(l);
  cout << p1 << '\n' << minInstr(big) << '\n';
}

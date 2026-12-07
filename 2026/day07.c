// Advent of Code 2026 - day 7 (C)
// (at = fixed value, from = difference, between = 2Z-X-Y = 0); solve each target
// by sparse exact-rational Gaussian elimination over its connected component.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
// Constraint: fastest runtime - one-pass parse, open-addressed name hash, sparse int64 rows

typedef long long ll;
typedef struct { ll n, d; } R;

static ll gcd(ll a, ll b) { if (a < 0) a = -a; if (b < 0) b = -b; while (b) { ll t = a % b; a = b; b = t; } return a ? a : 1; }
static R mk(ll n, ll d) { if (n == 0) return (R){0, 1}; if (d < 0) { n = -n; d = -d; } ll g = gcd(n, d); return (R){n / g, d / g}; }
static R radd(R a, R b) { return mk(a.n * b.d + b.n * a.d, a.d * b.d); }
static R rsub(R a, R b) { return radd(a, (R){-b.n, b.d}); }
static R rmul(R a, R b) { return mk(a.n * b.n, a.d * b.d); }

#define HB 4096
static char *hkey[HB];
static int hval[HB];
static int W = 0;
static unsigned hsh(const char *s) { unsigned h = 5381; while (*s) h = h * 33u + (unsigned char)*s++; return h & (HB - 1); }
static int intern(const char *s) {
    unsigned i = hsh(s);
    while (hkey[i]) { if (!strcmp(hkey[i], s)) return hval[i]; i = (i + 1) & (HB - 1); }
    hkey[i] = (char *)s; hval[i] = W; return W++;
}
static int find_name(const char *s) {
    unsigned i = hsh(s);
    while (hkey[i]) { if (!strcmp(hkey[i], s)) return hval[i]; i = (i + 1) & (HB - 1); }
    return -1;
}

#define MAXEQ 1024
static int ev[MAXEQ][3], ec[MAXEQ][3], en[MAXEQ];
static ll enx[MAXEQ], edx[MAXEQ], eny[MAXEQ], edy[MAXEQ];
static int NE = 0;
#define MAXEDG 4096
static int ea[MAXEDG], eb[MAXEDG], nedg = 0;
static unsigned char *adj;

typedef struct { int *v; R *c; int n, cap; } Row;
static Row *row_new(int cap) { Row *r = malloc(sizeof(Row)); r->cap = cap; r->v = malloc(cap * sizeof(int)); r->c = malloc(cap * sizeof(R)); r->n = 0; return r; }
static void row_put(Row *r, int v, R c) {
    for (int i = 0; i < r->n; i++) if (r->v[i] == v) {
        if (c.n == 0) { memmove(r->v + i, r->v + i + 1, (r->n - i - 1) * sizeof(int)); memmove(r->c + i, r->c + i + 1, (r->n - i - 1) * sizeof(R)); r->n--; }
        else r->c[i] = c;
        return;
    }
    if (c.n == 0) return;
    if (r->n == r->cap) { r->cap *= 2; r->v = realloc(r->v, r->cap * sizeof(int)); r->c = realloc(r->c, r->cap * sizeof(R)); }
    r->v[r->n] = v; r->c[r->n] = c; r->n++;
}
static R row_get(Row *r, int v) { for (int i = 0; i < r->n; i++) if (r->v[i] == v) return r->c[i]; return (R){0, 1}; }

static char *readall(void) {
    size_t cap = 1 << 16, len = 0;
    char *b = malloc(cap);
    for (;;) {
        if (len == cap) { cap <<= 1; b = realloc(b, cap); }
        size_t r = fread(b + len, 1, cap - len, stdin);
        if (r == 0) break;
        len += r;
    }
    b[len] = 0;
    return b;
}

static void parse(char *buf) {
    char *line = buf;
    while (*line) {
        char *nl = strchr(line, '\n');
        if (nl) *nl = 0;
        char *toks[8], *save = line;
        int nt = 0;
        for (char *t = strtok_r(line, " ", &save); t && nt < 8; t = strtok_r(NULL, " ", &save)) toks[nt++] = t;
        if (nt >= 3) {
            int a = intern(toks[0]);
            if (!strcmp(toks[2], "at")) {
                char *cm = strchr(toks[3], ','); *cm = 0;
                en[NE] = 1; ev[NE][0] = a; ec[NE][0] = 1;
                enx[NE] = atoll(toks[3]); edx[NE] = 1; eny[NE] = atoll(cm + 1); edy[NE] = 1; NE++;
            } else if (!strcmp(toks[2], "between")) {
                int b = intern(toks[3]), c = intern(toks[5]);
                en[NE] = 3; ev[NE][0] = a; ec[NE][0] = 2; ev[NE][1] = b; ec[NE][1] = -1; ev[NE][2] = c; ec[NE][2] = -1;
                enx[NE] = 0; edx[NE] = 1; eny[NE] = 0; edy[NE] = 1; NE++;
                ea[nedg] = a; eb[nedg++] = b; ea[nedg] = a; eb[nedg++] = c; ea[nedg] = b; eb[nedg++] = c;
            } else {
                char *cm = strchr(toks[2], ','); *cm = 0;
                int b = intern(toks[4]);
                en[NE] = 2; ev[NE][0] = a; ec[NE][0] = 1; ev[NE][1] = b; ec[NE][1] = -1;
                enx[NE] = atoll(toks[2]); edx[NE] = 1; eny[NE] = atoll(cm + 1); edy[NE] = 1; NE++;
                ea[nedg] = a; eb[nedg++] = b;
            }
        }
        if (!nl) break;
        line = nl + 1;
    }
    adj = calloc((size_t)W * W, 1);
    for (int i = 0; i < nedg; i++) {
        adj[(size_t)ea[i] * W + eb[i]] = 1;
        adj[(size_t)eb[i] * W + ea[i]] = 1;
    }
}

static char solve(const char *target, char *out) {
    int ti = find_name(target);
    if (ti < 0) return 0;
    char *incomp = calloc(W, 1);
    int *queue = malloc(W * sizeof(int)), qh = 0, qt = 0;
    queue[qt++] = ti; incomp[ti] = 1;
    while (qh < qt) {
        int u = queue[qh++];
        for (int v = 0; v < W; v++) if (adj[(size_t)u * W + v] && !incomp[v]) { incomp[v] = 1; queue[qt++] = v; }
    }
    int *pivof = malloc(W * sizeof(int));
    for (int i = 0; i < W; i++) pivof[i] = -1;
    Row **prows = malloc(W * sizeof(Row *));
    R *prx = malloc(W * sizeof(R)), *pry = malloc(W * sizeof(R));
    int np = 0;
    for (int e = 0; e < NE; e++) {
        int inc = 0;
        for (int i = 0; i < en[e]; i++) if (incomp[ev[e][i]]) { inc = 1; break; }
        if (!inc) continue;
        Row *row = row_new(8);
        for (int i = 0; i < en[e]; i++) row_put(row, ev[e][i], (R){ec[e][i], 1});
        R rx = {enx[e], edx[e]}, ry = {eny[e], edy[e]};
        for (;;) {
            int pi = -1;
            for (int i = 0; i < row->n; i++) if (pivof[row->v[i]] >= 0) { pi = i; break; }
            if (pi < 0) break;
            int pv = row->v[pi];
            R c = row->c[pi];
            Row *pr = prows[pivof[pv]];
            for (int i = 0; i < pr->n; i++) row_put(row, pr->v[i], rsub(row_get(row, pr->v[i]), rmul(c, pr->c[i])));
            rx = rsub(rx, rmul(c, prx[pivof[pv]]));
            ry = rsub(ry, rmul(c, pry[pivof[pv]]));
        }
        if (row->n == 0) continue;
        int pvi = 0;
        for (int i = 0; i < row->n; i++) if (row->v[i] != ti) { pvi = i; break; }
        if (pvi == row->n) pvi = row->n - 1;
        int pv = row->v[pvi];
        R inv = mk(row->c[pvi].d, row->c[pvi].n);
        for (int i = 0; i < row->n; i++) row->c[i] = rmul(row->c[i], inv);
        rx = rmul(rx, inv); ry = rmul(ry, inv);
        if (pv == ti) {
            if (row->n != 1 || rx.d != 1 || ry.d != 1) { fprintf(stderr, "not determined\n"); exit(1); }
            sprintf(out, "%lld,%lld\n", rx.n, ry.n);
            return 1;
        }
        pivof[pv] = np;
        prows[np] = row;
        prx[np] = rx; pry[np] = ry;
        np++;
    }
    return 0;
}

int main(void) {
    char *buf = readall();
    parse(buf);
    char out[64];
    if (solve("SHOVEL", out)) fputs(out, stdout);
    if (solve("X", out)) fputs(out, stdout);
    return 0;
}

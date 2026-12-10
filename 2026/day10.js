#!/usr/bin/env node
'use strict';
const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const BIG = 1e9;

function regionP1(g) {
    const h = g.length, w = g[0].length;
    const robots = [];
    const sidx = new Map();
    for (let r = 0; r < h; r++) {
        for (let c = 0; c < w; c++) {
            const ch = g[r][c];
            if (ch === '@') robots.push([r, c]);
            else if (ch === 'S') sidx.set(r + ',' + c, sidx.size);
        }
    }
    const k = robots.length, m = sidx.size;
    const cost = Array.from({ length: k }, () => new Array(m).fill(BIG));
    const q = [];
    for (let i = 0; i < k; i++) {
        const dist = new Map();
        dist.set(robots[i][0] + ',' + robots[i][1], 0);
        q.length = 0;
        q.push(robots[i]);
        while (q.length) {
            const [r, c] = q.shift();
            const d = dist.get(r + ',' + c);
            const s = sidx.get(r + ',' + c);
            if (s !== undefined) cost[i][s] = d;
            for (const [dr, dc] of DIRS) {
                const nr = r + dr, nc = c + dc, key = nr + ',' + nc;
                if (nr < 0 || nc < 0 || nr >= h || nc >= w) continue;
                if (g[nr][nc] === '#' || dist.has(key)) continue;
                dist.set(key, d + 1);
                q.push([nr, nc]);
            }
        }
    }
    const best = new Array(1 << m).fill(BIG);
    best[0] = 0;
    for (let mask = 0; mask < (1 << m); mask++) {
        if (best[mask] >= BIG) continue;
        const i = mask.toString(2).split('1').length - 1; // robots assigned so far
        if (i >= k) continue;
        for (let j = 0; j < m; j++) {
            if (mask & (1 << j)) continue;
            const nm = mask | (1 << j);
            const v = best[mask] + cost[i][j];
            if (v < best[nm]) best[nm] = v;
        }
    }
    return best[(1 << m) - 1];
}

function regionP2(g) {
    const h = g.length, w = g[0].length;
    const nxt = [], prv = [], d1 = [], goal = [], n = [];
    for (let r = 0; r < h; r++) {
        for (let c = 0; c < w; c++) {
            if (g[r][c] !== '@') continue;
            const idx = new Map([[r + ',' + c, 0]]);
            const cells = [[r, c]];
            const q = [[r, c]];
            let goalIdx = 0;
            while (q.length) {
                const [rr, cc] = q.shift();
                if (g[rr][cc] === 'S') goalIdx = idx.get(rr + ',' + cc);
                for (const [dr, dc] of DIRS) {
                    const nr = rr + dr, nc = cc + dc, key = nr + ',' + nc;
                    if (nr < 0 || nc < 0 || nr >= h || nc >= w) continue;
                    if (g[nr][nc] === '#' || idx.has(key)) continue;
                    idx.set(key, cells.length);
                    cells.push([nr, nc]);
                    q.push([nr, nc]);
                }
            }
            const nn = cells.length;
            const nx = Array.from({ length: 4 }, () => new Array(nn));
            const pv = Array.from({ length: 4 }, () => Array.from({ length: nn }, () => []));
            for (let u = 0; u < nn; u++) {
                const [rr, cc] = cells[u];
                for (let d = 0; d < 4; d++) {
                    const v = idx.get((rr + DIRS[d][0]) + ',' + (cc + DIRS[d][1]));
                    const vv = v === undefined ? u : v;
                    nx[d][u] = vv;
                    pv[d][vv].push(u);
                }
            }
            const hd = new Array(nn).fill(-1);
            hd[goalIdx] = 0;
            const q2 = [goalIdx];
            while (q2.length) {
                const u = q2.shift();
                for (let d = 0; d < 4; d++) {
                    for (const pu of pv[d][u]) {
                        if (hd[pu] === -1) { hd[pu] = hd[u] + 1; q2.push(pu); }
                    }
                }
            }
            n.push(nn); nxt.push(nx); prv.push(pv); d1.push(hd); goal.push(goalIdx);
        }
    }
    const k = n.length;
    const startKey = new Array(k).fill(0).join(',');
    const goalKey = goal.join(',');
    if (startKey === goalKey) return 0;
    const pairs = [];
    if (k >= 3) {
        for (let i = 0; i < k; i++) {
            for (let j = i + 1; j < k; j++) {
                const nj = n[j];
                const dist = new Array(n[i] * nj).fill(-1);
                const gidx = goal[i] * nj + goal[j];
                dist[gidx] = 0;
                const q = [gidx];
                while (q.length) {
                    const cur = q.shift();
                    const u = Math.floor(cur / nj), v = cur % nj;
                    const nd = dist[cur] + 1;
                    for (let d = 0; d < 4; d++) {
                        for (const pu of prv[i][d][u]) {
                            const base = pu * nj;
                            for (const pvv of prv[j][d][v]) {
                                const ni = base + pvv;
                                if (dist[ni] === -1) { dist[ni] = nd; q.push(ni); }
                            }
                        }
                    }
                }
                pairs.push([i, j, nj, dist]);
            }
        }
    }
    const heur = (st) => {
        let best = 0;
        if (k < 3) {
            for (let i = 0; i < k; i++) {
                const val = d1[i][st[i]];
                if (val < 0) return BIG;
                if (val > best) best = val;
            }
        } else {
            for (const [i, j, nj, dist] of pairs) {
                const val = dist[st[i] * nj + st[j]];
                if (val < 0) return BIG;
                if (val > best) best = val;
            }
        }
        return best;
    };
    // bucketed A*: every joint move costs 1 and the max-of-pairs heuristic is
    // consistent, so f = g + h never decreases; buckets indexed by f replace
    // a priority queue entirely.
    const bg = new Map([[startKey, 0]]);
    const h0 = heur(new Array(k).fill(0));
    const buckets = Array.from({ length: h0 + 1 }, () => []);
    buckets[h0].push([0, new Array(k).fill(0)]);
    let fi = 0;
    for (;;) {
        while (fi < buckets.length && buckets[fi].length === 0) fi++;
        if (fi >= buckets.length) break;
        const [gCost, st] = buckets[fi].pop();
        const key = st.join(',');
        if (bg.get(key) !== gCost) continue;
        if (key === goalKey) return gCost;
        const ng = gCost + 1;
        for (let d = 0; d < 4; d++) {
            const nst = new Array(k);
            for (let i = 0; i < k; i++) nst[i] = nxt[i][d][st[i]];
            const nk = nst.join(',');
            if (nk === key) continue;
            if (!bg.has(nk) || ng < bg.get(nk)) {
                const nh = heur(nst);
                if (nh >= BIG) continue;
                bg.set(nk, ng);
                const nf = ng + nh;
                while (buckets.length <= nf) buckets.push([]);
                if (nf < fi) continue; // cannot happen with a consistent heuristic
                buckets[nf].push([ng, nst]);
            }
        }
    }
    return -1;
}

function main() {
    const raw = require('fs').readFileSync(0, 'utf8').trim();
    let p1 = 1, p2 = 1;
    for (const block of raw.split(/\n\n/)) {
        if (!block.trim()) continue;
        const g = block.split('\n');
        p1 *= regionP1(g);
        p2 *= regionP2(g);
    }
    console.log(p1);
    console.log(p2);
}
main();

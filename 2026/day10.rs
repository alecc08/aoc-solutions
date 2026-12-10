// Advent of Code 2026 - day 10 (Rust)
// Part 1: one BFS per robot gives the robot->shelter distance matrix; the
// optimal simultaneous arrival time per region is a min-cost assignment
// (Jonker-Volgenant style Hungarian); the regions multiply together.
// Part 2: robots move in lockstep and never leave the corridor component they
// start in, so a region is a walk over k-tuples of component indices. A* on
// those states with a consistent heuristic: BFS each PAIR of components
// backwards from the pair's goal on the product graph, and take the max over
// pairs. Precomputed move tables make a joint step k table lookups.
// Constraint: fastest runtime of the day - std only (rustc -O), no crates.
use std::collections::{HashMap, VecDeque};
use std::io::Read;

fn hungarian(a: &[Vec<i64>]) -> i64 {
    let n = a.len();
    let m = a[0].len();
    let inf = i64::MAX / 4;
    let mut u = vec![0i64; n + 1];
    let mut v = vec![0i64; m + 1];
    let mut p = vec![0usize; m + 1];
    let mut way = vec![0usize; m + 1];
    for i in 1..=n {
        p[0] = i;
        let mut j0 = 0usize;
        let mut minv = vec![inf; m + 1];
        let mut used = vec![false; m + 1];
        loop {
            used[j0] = true;
            let i0 = p[j0];
            let mut delta = inf;
            let mut j1 = 0usize;
            for j in 1..=m {
                if !used[j] {
                    let cur = a[i0 - 1][j - 1] - u[i0] - v[j];
                    if cur < minv[j] {
                        minv[j] = cur;
                        way[j] = j0;
                    }
                    if minv[j] < delta {
                        delta = minv[j];
                        j1 = j;
                    }
                }
            }
            for j in 0..=m {
                if used[j] {
                    u[p[j]] += delta;
                    v[j] -= delta;
                } else {
                    minv[j] -= delta;
                }
            }
            j0 = j1;
            if p[j0] == 0 {
                break;
            }
        }
        loop {
            let j1 = way[j0];
            p[j0] = p[j1];
            j0 = j1;
            if j0 == 0 {
                break;
            }
        }
    }
    -v[0]
}

const DIRS: [(isize, isize); 4] = [(1, 0), (-1, 0), (0, 1), (0, -1)];

// One robot's corridor: cells reachable from its start, per-direction move
// and reverse-move tables, the shelter, and distances to that shelter.
struct Part {
    n: usize,
    goal: u16,
    nxt: Vec<[u16; 4]>,       // nxt[u][d]; a blocked move stays at u
    prv: Vec<[Vec<u16>; 4]>,  // prv[v][d] = robots that move into v via direction d
    d1: Vec<i32>,             // single-robot distance to the shelter
}

fn part_of(g: &[Vec<u8>], h: usize, w: usize, sr: usize, sc: usize) -> Part {
    let mut idx: HashMap<(usize, usize), u16> = HashMap::new();
    let mut cells = Vec::new();
    idx.insert((sr, sc), 0);
    cells.push((sr, sc));
    let mut q = VecDeque::new();
    q.push_back((sr, sc));
    let mut goal = 0u16;
    while let Some((r, c)) = q.pop_front() {
        if g[r][c] == b'S' {
            goal = idx[&(r, c)];
        }
        for &(dr, dc) in DIRS.iter() {
            let nr = r as isize + dr;
            let nc = c as isize + dc;
            let key = (nr as usize, nc as usize);
            if nr >= 0 && nc >= 0 && (nr as usize) < h && (nc as usize) < w
                && g[nr as usize][nc as usize] != b'#'
                && !idx.contains_key(&key)
            {
                idx.insert(key, cells.len() as u16);
                cells.push(key);
                q.push_back(key);
            }
        }
    }
    let n = cells.len();
    let mut nxt = vec![[0u16; 4]; n];
    let mut prv: Vec<[Vec<u16>; 4]> = Vec::with_capacity(n);
    prv.resize_with(n, || [Vec::new(), Vec::new(), Vec::new(), Vec::new()]);
    for (u, &(r, c)) in cells.iter().enumerate() {
        for (d, &(dr, dc)) in DIRS.iter().enumerate() {
            let nr = r as isize + dr;
            let nc = c as isize + dc;
            let v = *idx.get(&(nr as usize, nc as usize)).unwrap_or(&(u as u16));
            nxt[u][d] = v;
            prv[v as usize][d].push(u as u16);
        }
    }
    let mut d1 = vec![-1i32; n];
    d1[goal as usize] = 0;
    let mut q = VecDeque::new();
    q.push_back(goal as usize);
    while let Some(u) = q.pop_front() {
        let nd = d1[u] + 1;
        for d in 0..4 {
            for &pu in &prv[u][d] {
                if d1[pu as usize] == -1 {
                    d1[pu as usize] = nd;
                    q.push_back(pu as usize);
                }
            }
        }
    }
    Part { n, goal, nxt, prv, d1 }
}

struct Grid {
    g: Vec<Vec<u8>>,
    h: usize,
    w: usize,
}

fn read_region(block: &str) -> Grid {
    let rows: Vec<&str> = block.lines().collect();
    let h = rows.len();
    let w = rows[0].len();
    let mut g = vec![vec![0u8; w]; h];
    for r in 0..h {
        g[r].copy_from_slice(rows[r].as_bytes());
    }
    Grid { g, h, w }
}

fn solve_p1(g: &Grid) -> i64 {
    let mut robots = Vec::new();
    let mut s_idx: HashMap<(usize, usize), usize> = HashMap::new();
    for r in 0..g.h {
        for c in 0..g.w {
            match g.g[r][c] {
                b'@' => robots.push((r, c)),
                b'S' => {
                    s_idx.insert((r, c), s_idx.len());
                }
                _ => {}
            }
        }
    }
    let m = s_idx.len();
    let inf = 1i64 << 40;
    let mut cost = vec![vec![inf; m]; robots.len()];
    let mut dist = vec![vec![-1i32; g.w]; g.h];
    for (i, &(sr, sc)) in robots.iter().enumerate() {
        for row in dist.iter_mut() {
            row.fill(-1);
        }
        dist[sr][sc] = 0;
        let mut q = VecDeque::new();
        q.push_back((sr, sc));
        while let Some((r, c)) = q.pop_front() {
            let d = dist[r][c];
            if let Some(&j) = s_idx.get(&(r, c)) {
                cost[i][j] = d as i64;
            }
            for &(dr, dc) in DIRS.iter() {
                let nr = r as isize + dr;
                let nc = c as isize + dc;
                if nr >= 0 && nc >= 0 && (nr as usize) < g.h && (nc as usize) < g.w
                    && g.g[nr as usize][nc as usize] != b'#'
                    && dist[nr as usize][nc as usize] == -1
                {
                    dist[nr as usize][nc as usize] = d + 1;
                    q.push_back((nr as usize, nc as usize));
                }
            }
        }
    }
    hungarian(&cost)
}

fn solve_p2(g: &Grid) -> i64 {
    let mut parts = Vec::new();
    for r in 0..g.h {
        for c in 0..g.w {
            if g.g[r][c] == b'@' {
                parts.push(part_of(&g.g, g.h, g.w, r, c));
            }
        }
    }
    let k = parts.len();
    let goal: Vec<u16> = parts.iter().map(|p| p.goal).collect();
    // robot starts are cell 0 of their own part
    let start: Vec<u16> = vec![0; k];

    // Pair distance tables: backwards BFS on the product of two corridors,
    // both robots taking the SAME direction per step.
    struct Pair {
        i: usize,
        j: usize,
        nj: usize,
        dist: Vec<i32>,
    }
    let mut pairs: Vec<Pair> = Vec::new();
    if k >= 3 {
        for i in 0..k {
            for j in i + 1..k {
                let (ni, nj) = (parts[i].n, parts[j].n);
                let mut dist = vec![-1i32; ni * nj];
                let gidx = parts[i].goal as usize * nj + parts[j].goal as usize;
                dist[gidx] = 0;
                let mut q = VecDeque::new();
                q.push_back(gidx);
                while let Some(cur) = q.pop_front() {
                    let (u, v) = (cur / nj, cur % nj);
                    let nd = dist[cur] + 1;
                    for d in 0..4 {
                        for &pu in &parts[i].prv[u][d] {
                            let base = pu as usize * nj;
                            for &pv in &parts[j].prv[v][d] {
                                let nidx = base + pv as usize;
                                if dist[nidx] == -1 {
                                    dist[nidx] = nd;
                                    q.push_back(nidx);
                                }
                            }
                        }
                    }
                }
                pairs.push(Pair { i, j, nj, dist });
            }
        }
    }
    let inf = i32::MAX / 4;
    let heur = |st: &[u16]| -> i32 {
        let mut best = 0i32;
        if k < 3 {
            for (i, st_i) in st.iter().enumerate() {
                let val = parts[i].d1[*st_i as usize];
                if val < 0 {
                    return inf;
                }
                best = best.max(val);
            }
        } else {
            for pr in &pairs {
                let val = pr.dist[st[pr.i] as usize * pr.nj + st[pr.j] as usize];
                if val < 0 {
                    return inf;
                }
                best = best.max(val);
            }
        }
        best
    };
    let key = |st: &[u16]| -> Vec<u8> {
        let mut v = Vec::with_capacity(2 * st.len());
        for &x in st {
            v.extend_from_slice(&x.to_le_bytes());
        }
        v
    };
    // Bucketed A*: every joint move costs one second and the max-of-pairs
    // heuristic is consistent (each joint move shifts every pair distance by
    // at most 1), so f = g + h never decreases and buckets indexed by f
    // replace a priority queue entirely.
    let mut best_g: HashMap<Vec<u8>, i64> = HashMap::new();
    best_g.insert(key(&start), 0);
    let h0 = heur(&start) as usize;
    let mut buckets: Vec<Vec<Vec<u16>>> = vec![Vec::new(); h0 + 1];
    buckets[h0].push(start);
    while buckets.iter().any(|b| !b.is_empty()) {
        let f = buckets.iter().position(|b| !b.is_empty()).unwrap();
        let st = buckets[f].pop().unwrap();
        if st == goal {
            return best_g[&key(&st)];
        }
        let ng = best_g[&key(&st)] + 1;
        for d in 0..4 {
            let nst: Vec<u16> = (0..k).map(|i| parts[i].nxt[st[i] as usize][d]).collect();
            if nst == st {
                continue;
            }
            let kk = key(&nst);
            if ng < *best_g.get(&kk).unwrap_or(&i64::MAX) {
                let nh = heur(&nst);
                if nh < inf {
                    best_g.insert(kk, ng);
                    let nf = (ng + nh as i64) as usize;
                    if buckets.len() <= nf {
                        buckets.resize(nf + 1, Vec::new());
                    }
                    buckets[nf].push(nst);
                }
            }
        }
    }
    -1
}

fn main() {
    let mut raw = String::new();
    std::io::stdin().read_to_string(&mut raw).unwrap();
    let mut p1 = 1i64;
    let mut p2 = 1i64;
    for block in raw.trim().split("\n\n") {
        if block.trim().is_empty() {
            continue;
        }
        let g = read_region(block);
        p1 *= solve_p1(&g);
        p2 *= solve_p2(&g);
    }
    println!("{p1}");
    println!("{p2}");
}

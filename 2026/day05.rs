// Advent of Code 2026 - day 5 (Rust)
// Constraint: fastest that works - std::thread::scope, zero crates (rayon would need a registry)
use std::collections::HashSet;
use std::io::Read;

// Advent of Code 2026 - day 5 (Rust): the fancy microwave's reachable values.
// Buttons become an enum, so a press is a match instead of string parsing.
// p1 is three BFS layers with no cap; p2 is the closure capped at four digits.
// The two parts are independent, so they run on two threads.

#[derive(Clone)]
enum Btn {
    Append(String),
    Mul(u64),
    Div(u64),
    Replace(String, String),
    Oct,
    Bksp,
}

fn step(v: u64, b: &Btn) -> u64 {
    match b {
        Btn::Oct => format!("{:o}", v).parse().unwrap(),
        Btn::Bksp => v / 10,
        Btn::Mul(a) => v * a,
        Btn::Div(a) => v / a,
        Btn::Replace(from, to) => v.to_string().replace(from.as_str(), to.as_str()).parse().unwrap(),
        Btn::Append(a) => format!("{}{}", v, a).parse().unwrap(),
    }
}

fn parse(data: &str) -> Vec<Btn> {
    data.split_whitespace()
        .filter_map(|t| t.strip_prefix('[').and_then(|s| s.strip_suffix(']')))
        .map(|inner| {
            if inner == "oct" {
                Btn::Oct
            } else if inner == "bksp" {
                Btn::Bksp
            } else if let Some((from, to)) = inner.split_once("->") {
                Btn::Replace(from.to_string(), to.to_string())
            } else if let Some(a) = inner.strip_prefix('*') {
                Btn::Mul(a.parse().unwrap())
            } else if let Some(a) = inner.strip_prefix('/') {
                Btn::Div(a.parse().unwrap())
            } else {
                Btn::Append(inner.to_string())
            }
        })
        .collect()
}

fn part1(btns: &[Btn]) -> u64 {
    let mut seen: HashSet<u64> = HashSet::new();
    seen.insert(0);
    let mut layer: Vec<u64> = vec![0];
    for _ in 0..3 {
        let mut next: Vec<u64> = Vec::new();
        for &v in &layer {
            for b in btns {
                let nv = step(v, b);
                if seen.insert(nv) {
                    next.push(nv);
                }
            }
        }
        layer = next;
    }
    seen.iter().sum()
}

fn part2(btns: &[Btn]) -> u64 {
    // Four-digit safety limit: a press that would overflow the screen does nothing, so
    // the reachable set is exactly what a breadth-first closure over 0..=9999 produces.
    let mut seen: HashSet<u64> = HashSet::new();
    seen.insert(0);
    let mut queue: Vec<u64> = vec![0];
    let mut head = 0usize;
    while head < queue.len() {
        let v = queue[head];
        head += 1;
        for b in btns {
            let nv = step(v, b);
            if nv < 10000 && seen.insert(nv) {
                queue.push(nv);
            }
        }
    }
    seen.iter().sum()
}

fn main() {
    let mut data = String::new();
    std::io::stdin().read_to_string(&mut data).unwrap();
    let btns = parse(&data);
    let (p1, p2) = std::thread::scope(|s| {
        let a = s.spawn(|| part1(&btns));
        let b = s.spawn(|| part2(&btns));
        (a.join().unwrap(), b.join().unwrap())
    });
    println!("{p1}");
    println!("{p2}");
}

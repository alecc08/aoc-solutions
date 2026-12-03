// Advent of Code 2026 - day 2 (Rust) - part 1 single pass; part 2 greedy.
// Build: rustc -O -o day02 day02.rs && ./day02 < input
// Since each colour's distance depends only on the current mod-6 position, and
// 36 mod-6 states are visited in a cycle, a whole batch of a colour can be
// taken at once: after `n` uses the position and total advance by a closed form.
// So the greedy loop only re-picks when the chosen colour's count is drained —
// O(#program + 6 * uses), which is why it runs in ~0 ms.
use std::io::Read;

fn main() {
    let mut s = String::new();
    std::io::stdin().read_to_string(&mut s).unwrap();
    let mut cnt = [0i64; 6];
    let mut n = 0usize;
    for ch in s.bytes() {
        if let Some(i) = "roygbv".find(ch as char) {
            cnt[i] += 1;
            n += 1;
        }
    }

    // part 1
    let (mut pos, mut tot) = (0i64, 0i64);
    for ch in s.bytes() {
        if let Some(i) = "roygbv".find(ch as char) {
            let d = (i as i64 - pos - 1).rem_euclid(6) + 1;
            tot += d;
            pos = (pos + d) % 6;
        }
    }
    println!("{tot}");

    // part 2, batched greedy
    let mut pos = 0i64;
    let mut tot = 0i64;
    let mut left = n as i64;
    while left > 0 {
        let c = (0..6).filter(|&i| cnt[i] > 0).max_by_key(|&i| (i as i64 - pos - 1).rem_euclid(6) + 1).unwrap();
        let base = (c as i64 - pos - 1).rem_euclid(6) + 1; // distance of the first use
        // After one use the robot stands on c's own waypoint, so c's distance
        // becomes 6 - strictly the best - and the greedy drains c in one run.
        tot += base + 6 * (cnt[c] - 1);
        pos = (pos + base) % 6;
        left -= cnt[c];
        cnt[c] = 0;
    }
    println!("{tot}");
}

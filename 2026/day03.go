// Advent of Code 2026 - day 3 (Go)
// Constraint: fastest that works - hand-written byte scanner, standard library only
package main

// Advent of Code 2026 - day 3 (Go): hand-written byte scanner, no libraries.
// p1: O(H^2*W) row-pair scan. p2: O(n^2) tree pairs taken as one side of a
// square, rotated +/-90 deg; the other two corners are looked up in the grid.

import (
	"bufio"
	"fmt"
	"os"
)

func main() {
	in := bufio.NewReader(os.Stdin)
	var grid []string
	var xs, ys []int
	line := make([]byte, 0, 256)
	for {
		b, err := in.ReadByte()
		if err != nil {
			break
		}
		if b == '\n' || b == '\r' {
			if len(line) > 0 {
				grid = append(grid, string(line))
				line = line[:0]
			}
			continue
		}
		if b == '#' {
			xs = append(xs, len(line))
			ys = append(ys, len(grid))
		}
		line = append(line, b)
	}
	if len(line) > 0 {
		grid = append(grid, string(line))
	}
	H, W := len(grid), len(grid[0])

	p1 := 0
	for y1 := 0; y1 < H; y1++ {
		r1 := grid[y1]
		for y2 := y1 + 1; y2 < H; y2++ {
			d := y2 - y1
			r2 := grid[y2]
			for x := 0; x+d < W; x++ {
				if r1[x] == '#' && r1[x+d] == '#' && r2[x] == '#' && r2[x+d] == '#' {
					p1++
				}
			}
		}
	}

	n := len(xs)
	c := 0
	for i := 0; i < n; i++ {
		ax, ay := xs[i], ys[i]
		for j := i + 1; j < n; j++ {
			dx, dy := xs[j]-ax, ys[j]-ay
			cx, cy := ax-dy, ay+dx
			ex, ey := xs[j]-dy, ys[j]+dx
			if cx >= 0 && cx < W && cy >= 0 && cy < H && grid[cy][cx] == '#' &&
				ex >= 0 && ex < W && ey >= 0 && ey < H && grid[ey][ex] == '#' {
				c++
			}
			cx, cy = ax+dy, ay-dx
			ex, ey = xs[j]+dy, ys[j]-dx
			if cx >= 0 && cx < W && cy >= 0 && cy < H && grid[cy][cx] == '#' &&
				ex >= 0 && ex < W && ey >= 0 && ey < H && grid[ey][ex] == '#' {
				c++
			}
		}
	}
	fmt.Printf("%d\n%d\n", p1, c/4)
}

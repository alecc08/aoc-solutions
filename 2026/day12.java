// Advent of Code 2026 - day 12 (Java)
// Same composition as the Python solve: a recursively expanded map only interacts
// with its neighbours through the four wall-middle doors of each deployed room, so
// the 19^10-wide grid collapses to 4x4 port-distance matrices. BFS each mundane
// shape once for its door-to-door distances, then compose the template graphs nine
// times (8 recursive expansions + the final mundane deployment) with Dijkstra over
// (row, col, port) nodes; door crossings cost 1, travel inside a sub-map costs its
// precomputed port distance. Level 1 additionally verifies that no off-centre
// boundary port is ever reachable from outside, which is what makes the centre-only
// composition exact. Part 2 is flavour text with no question; the page's own
// completion form submits 0, so the second printed line is 0.
// the day's planned weird-language stacks were unavailable (no vendored Piet interpreter,
// texlive not installed), so this is the installed-language stand-in.
// Constraint: Java 27 single-file source-file launch (java day12.java), java.util only -
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;

public class day12 {
    static final long INF = Long.MAX_VALUE / 4;

    public static void main(String[] args) throws Exception {
        String raw = new String(System.in.readAllBytes()).strip();
        List<String[]> blocks = new ArrayList<>();
        for (String b : raw.split("\n\n")) {
            if (!b.strip().isEmpty()) blocks.add(b.strip().split("\n"));
        }
        // blocks come in triples: header, recursive template, mundane shape
        int nRooms = blocks.size() / 3;
        String[] names = new String[nRooms];
        String[][] rec = new String[nRooms][];
        String[][] mun = new String[nRooms][];
        Map<String, Integer> idx = new HashMap<>();
        int tIdx = -1;
        for (int i = 0; i < nRooms; i++) {
            String hdr = blocks.get(3 * i)[0];
            names[i] = hdr.substring(6, hdr.length() - 2);
            idx.put(names[i], i);
            if (names[i].equals("T")) tIdx = i;
            rec[i] = blocks.get(3 * i + 1);
            mun[i] = blocks.get(3 * i + 2);
        }

        // level 0: each room deployed mundane -> 4x4 port-distance matrix
        long[][][] cur = new long[nRooms][4][4];
        for (int i = 0; i < nRooms; i++) cur[i] = mundaneDists(mun[i]);

        for (int level = 1; level <= 9; level++) {
            long[][][] nxt = new long[nRooms][4][4];
            for (int i = 0; i < nRooms; i++)
                nxt[i] = solveRoomLevel(rec[i], idx, cur, level == 1);
            cur = nxt;
        }
        System.out.println(cur[tIdx][2][3]);
        System.out.println(0);
    }

    // ports: 0=N, 1=S, 2=W, 3=E
    static long[][] mundaneDists(String[] mun) {
        int K = mun.length;
        int[][] ports = new int[4][2];
        for (int c = 0; c < K; c++) {
            if (mun[0].charAt(c) == '.') { ports[0][0] = 0; ports[0][1] = c; }
            if (mun[K - 1].charAt(c) == '.') { ports[1][0] = K - 1; ports[1][1] = c; }
        }
        for (int r = 0; r < K; r++) {
            if (mun[r].charAt(0) == '.') { ports[2][0] = r; ports[2][1] = 0; }
            if (mun[r].charAt(K - 1) == '.') { ports[3][0] = r; ports[3][1] = K - 1; }
        }
        long[][] mat = new long[4][4];
        for (long[] row : mat) java.util.Arrays.fill(row, INF);
        for (int pi = 0; pi < 4; pi++) {
            int[][] dist = new int[K][K];
            for (int[] d : dist) java.util.Arrays.fill(d, -1);
            Deque<int[]> q = new ArrayDeque<>();
            dist[ports[pi][0]][ports[pi][1]] = 0;
            q.add(new int[]{ports[pi][0], ports[pi][1]});
            while (!q.isEmpty()) {
                int[] cell = q.poll();
                int r = cell[0], c = cell[1], d = dist[r][c];
                int[][] steps = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
                for (int[] s : steps) {
                    int nr = r + s[0], nc = c + s[1];
                    if (nr >= 0 && nr < K && nc >= 0 && nc < K
                            && mun[nr].charAt(nc) == '.' && dist[nr][nc] == -1) {
                        dist[nr][nc] = d + 1;
                        q.add(new int[]{nr, nc});
                    }
                }
            }
            for (int pj = 0; pj < 4; pj++) {
                int tr = ports[pj][0], tc = ports[pj][1];
                if (dist[tr][tc] != -1) mat[pi][pj] = dist[tr][tc];
            }
        }
        return mat;
    }

    static long[][] solveRoomLevel(String[] rec, Map<String, Integer> idx,
                                   long[][][] sub, boolean checkBoundary) {
        int M = rec.length;
        int mid = M / 2;
        if (checkBoundary) {
            List<int[]> boundary = new ArrayList<>();
            for (int c = 0; c < M; c++) {
                boundary.add(new int[]{0, c, 0});
                boundary.add(new int[]{M - 1, c, 1});
            }
            for (int r = 0; r < M; r++) {
                boundary.add(new int[]{r, 0, 2});
                boundary.add(new int[]{r, M - 1, 3});
            }
            for (int[] b : boundary) {
                long[][][] dist = dijkstra(rec, idx, sub, new int[][]{b}, M);
                boolean active = false;
                for (int[] b2 : boundary) {
                    if ((b2[0] != b[0] || b2[1] != b[1] || b2[2] != b[2])
                            && dist[b2[0]][b2[1]][b2[2]] < INF) { active = true; break; }
                }
                boolean allowed = (b[0] == 0 && b[1] == mid && b[2] == 0)
                        || (b[0] == M - 1 && b[1] == mid && b[2] == 1)
                        || (b[0] == mid && b[1] == 0 && b[2] == 2)
                        || (b[0] == mid && b[1] == M - 1 && b[2] == 3);
                if (active && !allowed)
                    throw new AssertionError("Non-center active boundary port");
            }
        }
        int[][] centerPorts = {{0, mid, 0}, {M - 1, mid, 1}, {mid, 0, 2}, {mid, M - 1, 3}};
        long[][] mat = new long[4][4];
        for (long[] row : mat) java.util.Arrays.fill(row, INF);
        for (int pi = 0; pi < 4; pi++) {
            long[][][] dist = dijkstra(rec, idx, sub, new int[][]{centerPorts[pi]}, M);
            for (int pj = 0; pj < 4; pj++) {
                int[] tp = centerPorts[pj];
                mat[pi][pj] = dist[tp[0]][tp[1]][tp[2]];
            }
        }
        return mat;
    }

    static long[][][] dijkstra(String[] rec, Map<String, Integer> idx, long[][][] sub,
                               int[][] starts, int M) {
        long[][][] dist = new long[M][M][4];
        for (long[][] a : dist) for (long[] b : a) java.util.Arrays.fill(b, INF);
        PriorityQueue<long[]> pq = new PriorityQueue<>((x, y) -> Long.compare(x[0], y[0]));
        for (int[] s : starts) {
            dist[s[0]][s[1]][s[2]] = 0;
            pq.add(new long[]{0, s[0], s[1], s[2]});
        }
        while (!pq.isEmpty()) {
            long[] top = pq.poll();
            long d = top[0];
            int r = (int) top[1], c = (int) top[2], p = (int) top[3];
            if (d != dist[r][c][p]) continue;
            long[] row = sub[idx.get(rec[r].substring(c, c + 1))][p];
            for (int np = 0; np < 4; np++) {
                long w = row[np];
                if (w < INF && d + w < dist[r][c][np]) {
                    dist[r][c][np] = d + w;
                    pq.add(new long[]{d + w, r, c, np});
                }
            }
            int nr = r, nc = c, npp = -1;
            if (p == 0 && r > 0) { nr = r - 1; npp = 1; }
            else if (p == 1 && r + 1 < M) { nr = r + 1; npp = 0; }
            else if (p == 2 && c > 0) { nc = c - 1; npp = 3; }
            else if (p == 3 && c + 1 < M) { nc = c + 1; npp = 2; }
            if (npp >= 0 && d + 1 < dist[nr][nc][npp]) {
                dist[nr][nc][npp] = d + 1;
                pq.add(new long[]{d + 1, nr, nc, npp});
            }
        }
        return dist;
    }
}

/* Sweep the board square by square, keeping the best WIDTH partial covers (Rubin 2003, 2007), scored by a
   fractional knight packing (Fisher 2003): a weight per square such that no knight covers more than 1 in total.
   knights so far + weight still uncovered can never fall as knights are added, so if nothing is ever dropped the
   sweep is exhaustive and the result is a proof.

   beam rows cols limit width seed noise boost self < weights
     limit  look only for covers with at most this many knights
     noise  random jitter in the ranking, in thousandths of a knight (0 = none)
     boost  percent applied to the weights in the ranking only (100 = the plain bound)
     self   1: a knight covers its own square; 0: every square must be attacked
   weights: rows*cols integers, row by row, in units of 1/SCALE
   prints: "cover K" and the board, or "none exhausted" / "none dropped"  (rows <= 60) */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define SCALE 1000000
typedef uint64_t u64;
typedef struct { u64 w[4]; } bits;
typedef struct { bits s; int32_t f, g; uint32_t from; } node;   /* f = bound, g = ranking value */

static u64 x = 88172645463325252ULL;
static u64 rnd(void) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return x; }
static void set(bits *b, int k) { b->w[k >> 6] |= 1ULL << (k & 63); }
static int get(const bits *b, int k) { return b->w[k >> 6] >> (k & 63) & 1; }
static void *need(size_t n) { void *p = calloc(1, n); if (!p) { fputs("out of memory\n", stderr); exit(2); } return p; }

int main(int argc, char **argv) {
    if (argc != 9) { fputs("usage: beam rows cols limit width seed noise boost self < weights\n", stderr); return 2; }
    int m = atoi(argv[1]), n = atoi(argv[2]), limit = atoi(argv[3]), noise = atoi(argv[6]), boost = atoi(argv[7]), self = atoi(argv[8]);
    long width = atol(argv[4]); int N = m * n, back = 2 * m + 1, dropped = 0;
    if (m > 60 || m < 1 || n < 1) { fputs("rows must be 1 to 60\n", stderr); return 2; }
    x ^= 0x9E3779B97F4A7C15ULL * (u64)(atol(argv[5]) + 1); for (int i = 0; i < 20; i++) rnd();
    /* squares are numbered down each column in turn; bit k of a state is "square step-back+k is covered" */
    int *y = need(N * sizeof *y), (*nb)[9] = need(N * sizeof *nb), *cn = need(N * sizeof *cn), *last = need(N * sizeof *last);
    int64_t total = 0;
    for (int r = 0; r < m; r++) for (int c = 0; c < n; c++) if (scanf("%d", &y[c * m + r]) != 1 || y[c * m + r] < 0) { fputs("bad weights\n", stderr); return 2; }
    static const int dr[9] = {0, 1, 1, -1, -1, 2, 2, -2, -2}, dc[9] = {0, 2, -2, 2, -2, 1, -1, 1, -1};
    for (int i = 0; i < N; i++) {
        int64_t sum = 0; total += y[i];
        for (int d = !self; d < 9; d++) {
            int r = i % m + dr[d], c = i / m + dc[d]; if (r < 0 || c < 0 || r >= m || c >= n) continue;
            int j = c * m + r; nb[i][cn[i]++] = j; sum += y[j]; if (j > last[i]) last[i] = j;
        }
        if (!cn[i]) { puts("none exhausted"); return 0; }
        if (sum > SCALE) { fputs("weights are not a packing\n", stderr); return 2; }
    }
    bits *closes = need(N * sizeof *closes), *hits = need(N * sizeof *hits);
    for (int j = 0; j < N; j++) set(&closes[last[j]], j - last[j] + back);
    for (int i = 0; i < N; i++) for (int k = 0; k < cn[i]; k++) set(&hits[i], nb[i][k] - i + back);

    long cap = 2 * width; u64 slots = 1; while (slots < (u64)cap * 2) slots <<= 1;
    node *cur = need((width + 1) * sizeof *cur), *next = need((cap + 1) * sizeof *next);
    uint32_t *table = need(slots * sizeof *table), **parent = need(N * sizeof *parent);   /* parent: index*2 + knight placed */
    enum { BUCKETS = 1 << 16 }; int64_t *hist = need(BUCKETS * sizeof *hist);
    int64_t ceiling = (int64_t)limit * SCALE; long have = 1; cur[0].f = cur[0].g = total;
    if (total > ceiling) have = 0;
    for (int i = 0; i < N && have; i++) {
        long made = 0; memset(table, 0, slots * sizeof *table);
        for (long a = 0; a < have; a++) for (int put = 0; put < 2; put++) {
            node t = cur[a]; t.from = (uint32_t)a * 2 + put;
            if (put) {
                int64_t gain = 0; for (int k = 0; k < cn[i]; k++) if (!get(&t.s, nb[i][k] - i + back)) gain += y[nb[i][k]];
                if (t.f + SCALE - gain > ceiling) continue;
                t.f += SCALE - gain; t.g += SCALE - gain * boost / 100;
                for (int k = 0; k < 4; k++) t.s.w[k] |= hits[i].w[k];
            }
            int dead = 0; for (int k = 0; k < 4; k++) dead |= (t.s.w[k] & closes[i].w[k]) != closes[i].w[k];
            if (dead) continue;
            for (int k = 0; k < 3; k++) t.s.w[k] = t.s.w[k] >> 1 | t.s.w[k + 1] << 63;
            t.s.w[3] >>= 1;
            u64 h = 0; for (int k = 0; k < 4; k++) h = (h ^ t.s.w[k]) * 0x9E3779B97F4A7C15ULL, h ^= h >> 29;
            for (h &= slots - 1;; h = (h + 1) & (slots - 1)) {
                if (!table[h]) { next[made] = t; table[h] = ++made; break; }
                node *o = &next[table[h] - 1];
                if (!memcmp(&o->s, &t.s, sizeof t.s)) { if (t.f < o->f) *o = t; break; }
            }
        }
        long keep = made; int64_t lo = INT64_MAX, hi = INT64_MIN, cut = INT64_MAX; long spare = 0;
        if (made > width) {
            dropped = 1; keep = width;
            if (noise) for (long a = 0; a < made; a++) next[a].g += rnd() % (noise * (SCALE / 1000));
            for (long a = 0; a < made; a++) { if (next[a].g < lo) lo = next[a].g; if (next[a].g > hi) hi = next[a].g; }
            int64_t step = (hi - lo) / BUCKETS + 1; memset(hist, 0, BUCKETS * sizeof *hist);
            for (long a = 0; a < made; a++) hist[(next[a].g - lo) / step]++;
            long sum = 0; int b = 0; while (sum + hist[b] <= width) sum += hist[b++];
            cut = b; spare = width - sum; hi = step;
        }
        parent[i] = malloc((keep + 1) * sizeof **parent); if (!parent[i]) { fputs("out of memory\n", stderr); return 2; }
        long w = 0;
        for (long a = 0; a < made; a++) {
            if (made > width) { int64_t b = (next[a].g - lo) / hi; if (b > cut || (b == cut && spare-- <= 0)) continue; }
            cur[w] = next[a]; parent[i][w++] = next[a].from;
        }
        have = w;
    }
    if (!have) { puts(dropped ? "none dropped" : "none exhausted"); return 0; }
    long at = 0; for (long a = 1; a < have; a++) if (cur[a].f < cur[at].f) at = a;
    char *board = need(N); int k = 0;
    for (int i = N - 1; i >= 0; i--) { uint32_t p = parent[i][at]; board[i] = p & 1; k += p & 1; at = p >> 1; }
    printf("cover %d %s\n", k, dropped ? "dropped" : "exhausted");
    for (int r = 0; r < m; r++) { for (int c = 0; c < n; c++) putchar(board[c * m + r] ? 'N' : '.'); putchar('\n'); }
    return 0;
}

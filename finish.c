/* Fill in a template: N = knight, . = empty, both fixed; n = knight, o = empty, both free to change.
   Annealing on the free squares only, reheating `runs` times; each reheat starts from the best cover so far.
   finish million_steps runs seed hot cold price ties < template     prints the knights count and the best cover, or "none"
   price is what a bare square costs, in knights. ties says which squares always change together:
     none | half (half turn) | quarter (quarter turn, square boards)
     first,period,last,first,period,last (rows then columns: the middle repeats, see family.py) */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXN 16384
static int H, W, near[MAXN][24], nears[MAXN], hit[MAXN][9], hits[MAXN], in[MAXN], cov[MAXN], isfree[MAXN], list[MAXN], frees, bare, count;
static int tie[MAXN], mate[MAXN];   /* tie: group leader; mate: next square of the group, in a ring */
static char best[MAXN], start[MAXN];
static unsigned long long x = 88172645463325252ULL;
static unsigned rnd(void) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; return x >> 16; }
static void put(int s) { int q = s; do { for (int i = 0; i < hits[q]; i++) bare -= cov[hit[q][i]]++ == 0; in[q] = 1; count++; q = mate[q]; } while (q != s); }
static void take(int s) { int q = s; do { for (int i = 0; i < hits[q]; i++) bare += --cov[hit[q][i]] == 0; in[q] = 0; count--; q = mate[q]; } while (q != s); }
static int part(int v, int size, const int *a) { return v < a[0] ? v : v >= size - a[2] ? v - size : a[0] + (v - a[0]) % a[1]; }

/* the first square, in reading order, that must match square s */
static int leader(int s, const char *ties, const int *a) {
    int r = s / W, c = s % W, low = s;
    if (a[1]) {
        int pr = part(r, H, a), pc = part(c, W, a + 3);
        return (pr < 0 ? pr + H : pr) * W + (pc < 0 ? pc + W : pc);
    }
    for (int k = 0, turns = *ties == 'q' ? 4 : *ties == 'h' ? 2 : 1; k < turns; k++) {
        if (r * W + c < low) low = r * W + c;
        if (*ties == 'q') { int t = r; r = c; c = H - 1 - t; } else { r = H - 1 - r; c = W - 1 - c; }
    }
    return low;
}

int main(int argc, char **argv) {
    if (argc != 8) { fputs("usage: finish million_steps runs seed hot cold price ties < template\n", stderr); return 2; }
    long steps = atof(argv[1]) * 1e6; int runs = atoi(argv[2]), low = 1 << 30; char line[1024]; int axes[6] = {0};
    if (argv[7][0] >= '0' && argv[7][0] <= '9' && sscanf(argv[7], "%d,%d,%d,%d,%d,%d", axes, axes + 1, axes + 2, axes + 3, axes + 4, axes + 5) != 6) { fputs("bad ties\n", stderr); return 2; }
    double hot = atof(argv[4]), cold = atof(argv[5]), price = atof(argv[6]);
    x ^= 0x9E3779B97F4A7C15ULL * (unsigned long long)(atol(argv[3]) + 1); for (int i = 0; i < 20; i++) rnd();
    while (scanf("%1023s", line) == 1) {
        if (!W) W = strlen(line);
        if ((int)strlen(line) != W || (H + 1) * W > MAXN) { fputs("bad template\n", stderr); return 2; }
        for (int c = 0; c < W; c++) {
            int s = H * W + c; start[s] = line[c] == 'N' || line[c] == 'n';
            if (line[c] == 'n' || line[c] == 'o') isfree[s] = 1;
        }
        H++;
    }
    if (*argv[7] == 'q' && H != W) { fputs("quarter turns need a square board\n", stderr); return 2; }
    for (int s = 0; s < H * W; s++) {
        int l = tie[s] = leader(s, argv[7], axes); mate[s] = s;
        if (l != s) { mate[s] = mate[l]; mate[l] = s; if (start[s] != start[l] || isfree[s] != isfree[l]) { fputs("template breaks the ties\n", stderr); return 2; } }
    }
    for (int s = frees = 0; s < H * W; s++) if (isfree[s] && tie[s] == s) list[frees++] = s;
    for (int s = 0; s < H * W; s++) for (int a = -2; a <= 2; a++) for (int b = -2; b <= 2; b++) {
        int r = s / W + a, c = s % W + b, t = r * W + c; if (r < 0 || c < 0 || r >= H || c >= W) continue;
        if (abs(a * b) == 2 || (!a && !b)) hit[s][hits[s]++] = t;
        if (tie[t] != tie[s] && isfree[t]) near[s][nears[s]++] = tie[t];
    }
    for (int run = 0; run < runs; run++) {
        memset(in, 0, sizeof in); memset(cov, 0, sizeof cov); bare = H * W; count = 0; double t = hot;
        for (int s = 0; s < H * W; s++) if (start[s] && tie[s] == s) put(s);
        if (!bare && count < low) { low = count; memcpy(best, start, sizeof best); }
        int mine = 1 << 30;
        for (long k = 0; k < steps && frees; k++) {
            if (k % 65536 == 0) t = hot * pow(cold / hot, (double)k / steps);
            int s = list[rnd() % frees], e = -1; double was = count + price * bare;
            if (in[s]) { take(s); if (nears[s] && rnd() % 4) { e = near[s][rnd() % nears[s]]; if (in[e]) e = -1; else put(e); } }
            else if (!bare || rnd() % 2) continue; else put(s);
            int added = in[s]; double worse = count + price * bare - was;
            if (worse > 0 && (rnd() & 0xffffff) / 16777216.0 >= exp(-worse / t)) { if (added) take(s); else { if (e >= 0) take(e); put(s); } }
            else if (!bare && count <= mine && (count < mine || k > steps / 2)) {
                mine = count; if (count <= low) { low = count; for (int q = 0; q < H * W; q++) best[q] = in[q]; }
            }
        }
        if (mine <= low) memcpy(start, best, sizeof start);
    }
    if (low == 1 << 30) { puts("none"); return 0; }
    printf("%d\n", low);
    for (int s = 0; s < H * W; s++) { putchar(best[s] ? 'N' : '.'); if (s % W == W - 1) putchar('\n'); }
}

#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static uint64_t s0_, s1_;
static uint64_t sm(uint64_t *x) { uint64_t z = (*x += 0x9e3779b97f4a7c15ULL); z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static inline uint64_t nxt(void) { uint64_t a = s0_, b = s1_; s0_ = b; a ^= a << 23; s1_ = a ^ b ^ (a >> 18) ^ (b >> 5); return s1_ + b; }

/* cells[p][a*L+b] = adjacent in-line (last a, first b) pairs, both < L. do_shuffle=0 gives the real counts. */
void shuffle_cells(int nw, const int *F, const int *La, int nl, const int *off, int L, int nperm,
                   uint64_t seed, int do_shuffle, int32_t *out) {
    int *ord = malloc(sizeof(int) * (nw ? nw : 1));
    uint64_t x = seed; s0_ = sm(&x); s1_ = sm(&x);
    for (int i = 0; i < nw; i++) ord[i] = i;
    for (int p = 0; p < nperm; p++) {
        int32_t *o = out + (size_t)p * L * L;
        memset(o, 0, sizeof(int32_t) * L * L);
        for (int l = 0; l < nl; l++) {
            int a = off[l], n = off[l + 1] - a;
            if (do_shuffle)
                for (int i = n - 1; i > 0; i--) { int j = (int)(nxt() % (uint64_t)(i + 1)); int t = ord[a + i]; ord[a + i] = ord[a + j]; ord[a + j] = t; }
            for (int k = a; k < a + n - 1; k++) {
                int u = La[ord[k]], v = F[ord[k + 1]];
                if (u < L && v < L) o[u * L + v]++;
            }
        }
    }
    free(ord);
}

/* out[o*N + r] = entropy (bits) of the offset histogram of row r under order o; D[o][a*L+b] = bin */
void entropies(const int32_t *cells, int N, int L, const int *D, int norders, int nbins, double *out) {
    double *h = malloc(sizeof(double) * nbins);
    for (int o = 0; o < norders; o++) {
        const int *d = D + (size_t)o * L * L;
        for (int r = 0; r < N; r++) {
            const int32_t *c = cells + (size_t)r * L * L;
            memset(h, 0, sizeof(double) * nbins);
            double n = 0;
            for (int k = 0; k < L * L; k++) { h[d[k]] += c[k]; n += c[k]; }
            double e = 0;
            if (n > 0) { for (int b = 0; b < nbins; b++) if (h[b] > 0) { double p = h[b] / n; e -= p * log2(p); } }
            else e = NAN;
            out[(size_t)o * N + r] = e;
        }
    }
    free(h);
}

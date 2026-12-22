/* T491 matcher: maximise sum(cosine) - lam sum|f_i - g_p(i)| over one-to-one matchings p. Each start is a
   simulated annealing over swaps, finished by best-swap descent. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#define K 30
#define T0 0.3
#define T1 0.003

static uint64_t next(uint64_t *s) {
    uint64_t z = (*s += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

typedef struct { const double *R, *nr, *f, *Q, *nq, *g; double lam; } P;

static double numer(const P *d, const int *p, int i) {
    double v = 0;
    for (int j = 0; j < K; j++)
        v += d->R[i * K + j] * d->Q[p[i] * K + p[j]] + d->R[j * K + i] * d->Q[p[j] * K + p[i]];
    return v;
}

static double term(const P *d, int i, int pi, double num) {
    return num / (d->nr[i] * d->nq[pi]) - d->lam * fabs(d->f[i] - d->g[pi]);
}

static double swap_gain(const P *d, int *p, const double *num, const double *t, int a, int b) {
    int pa = p[a], pb = p[b];
    double gain = 0;
    for (int i = 0; i < K; i++) {
        if (i == a || i == b) continue;
        int pi = p[i];
        double delta = (d->R[i * K + a] - d->R[i * K + b]) * (d->Q[pi * K + pb] - d->Q[pi * K + pa])
                     + (d->R[a * K + i] - d->R[b * K + i]) * (d->Q[pb * K + pi] - d->Q[pa * K + pi]);
        gain += delta / (d->nr[i] * d->nq[pi]);
    }
    p[a] = pb; p[b] = pa;
    gain += term(d, a, pb, numer(d, p, a)) - t[a] + term(d, b, pa, numer(d, p, b)) - t[b];
    p[a] = pa; p[b] = pb;
    return gain;
}

static double state(const P *d, const int *p, double *num, double *t) {
    double obj = 0;
    for (int i = 0; i < K; i++) { num[i] = numer(d, p, i); t[i] = term(d, i, p[i], num[i]); obj += t[i]; }
    return obj;
}

static double descend(const P *d, int *p) {
    double num[K], t[K], obj = state(d, p, num, t);
    for (;;) {
        double best = 1e-10;
        int ba = -1, bb = -1;
        for (int a = 0; a < K; a++)
            for (int b = a + 1; b < K; b++) {
                double gain = swap_gain(d, p, num, t, a, b);
                if (gain > best) { best = gain; ba = a; bb = b; }
            }
        if (ba < 0) return obj;
        int x = p[ba]; p[ba] = p[bb]; p[bb] = x;
        obj = state(d, p, num, t);
    }
}

/* geometric cooling from T0 to T1; the state is rebuilt only after an accepted swap */
static void anneal(const P *d, int *p, int moves, uint64_t *seed) {
    double num[K], t[K], obj = state(d, p, num, t), top = obj, temp = T0, cool = pow(T1 / T0, 1.0 / moves);
    int keep[K];
    memcpy(keep, p, sizeof keep);
    for (int m = 0; m < moves; m++, temp *= cool) {
        int a = next(seed) % K, b = (a + 1 + next(seed) % (K - 1)) % K;
        double gain = swap_gain(d, p, num, t, a, b);
        if (gain > 0 || (next(seed) >> 11) * 0x1p-53 < exp(gain / temp)) {
            int x = p[a]; p[a] = p[b]; p[b] = x;
            obj = state(d, p, num, t);
            if (obj > top) { top = obj; memcpy(keep, p, sizeof keep); }
        }
    }
    memcpy(p, keep, sizeof keep);
}

/* Returns the best objective; out gets the matching, again the number of restarts that reached it. */
double match(const double *R, const double *nr, const double *f, const double *Q, const double *nq, const double *g,
             double lam, int starts, int moves, uint64_t seed, int *out, int *again) {
    P d = {R, nr, f, Q, nq, g, lam};
    double top = -1e300;
    int hits = 0;
    for (int s = 0; s < starts; s++) {
        int p[K];
        for (int i = 0; i < K; i++) p[i] = i;
        if (s)
            for (int i = K - 1; i > 0; i--) { int j = next(&seed) % (i + 1), x = p[i]; p[i] = p[j]; p[j] = x; }
        anneal(&d, p, moves, &seed);
        double o = descend(&d, p);
        if (o > top + 1e-9) { top = o; hits = 1; memcpy(out, p, sizeof p); }
        else if (o > top - 1e-9) hits++;
    }
    *again = hits;
    return top;
}

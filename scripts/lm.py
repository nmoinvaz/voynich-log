# Port of research/2026-12-08-message-ou-generateur/modele_langue.py with the alphabet as a parameter.
import sys, numpy as np
def build(text, alphabet, ORDRE=5, D=0.75):
    A = len(alphabet); idx = {c: i for i, c in enumerate(alphabet)}
    v = np.array([idx[c] for c in text if c in idx], dtype=np.int64)
    comptes = []
    for k in range(1, ORDRE + 1):
        code = np.zeros(len(v) - k + 1, dtype=np.int64)
        for j in range(k): code = code * A + v[j:len(v) - k + 1 + j]
        comptes.append(np.bincount(code, minlength=A ** k).astype(np.float64))
    p = (comptes[0] + 0.5) / (comptes[0].sum() + 0.5 * A); uni = p.copy()
    for k in range(2, ORDRE + 1):
        c = comptes[k - 1].reshape(-1, A); tot = c.sum(1, keepdims=True); n1 = (c > 0).sum(1, keepdims=True)
        bas = np.tile(p.reshape(-1, A), (A, 1)) if k > 2 else np.tile(p, (A ** (k - 1), 1))
        with np.errstate(divide='ignore', invalid='ignore'):
            q = np.where(tot > 0, (np.maximum(c - D, 0) + D * n1 * bas) / np.where(tot > 0, tot, 1), bas)
        p = q.reshape(-1)
    return uni, np.log2(p).astype(np.float32)
if __name__ == '__main__':
    out, alphabet, src = sys.argv[1], sys.argv[2], sys.argv[3]
    uni, lp = build(open(src, encoding='utf-8').read(), alphabet)
    with open(out, 'wb') as f: f.write(uni.astype(np.float32).tobytes()); f.write(lp.tobytes())

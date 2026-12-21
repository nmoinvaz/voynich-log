import random, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Source/voynich-log/scripts"))
import t305_seriate as T
for n, noise in ((23, 0.0), (23, 3.0), (6, 0.5)):
    r = random.Random(1); perm = list(range(n)); r.shuffle(perm)
    M = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n): M[i][j] = M[j][i] = abs(perm[i] - perm[j]) + r.gauss(0, noise)
    truth = sorted(range(n), key=lambda i: perm[i])
    print(n, noise, "path", round(abs(T.rho(T.best_path(M), truth)), 3), "spectral", round(abs(T.rho(T.spectral(M), truth)), 3), "chance", round(T.chance(n, 2000), 3))
vals, V = T.jacobi([[2.0, 1.0], [1.0, 2.0]]); print(sorted(vals))

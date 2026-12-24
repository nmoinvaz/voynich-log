"""T1744: word-by-word minimum-edit alignment and consensus tokens."""


def matches(a, b):
    return a == b and '?' not in a and '#' not in a


def align(a, b):
    """Pair index of b for each word of a (or None). Cost 1 for ins, del, substitution; 0 for a
    match. Walking from the start, among moves reaching the minimum: pair, then a unpaired, then b
    unpaired."""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n:
                D[i][j] = m - j
            elif j == m:
                D[i][j] = n - i
            else:
                c = 0 if matches(a[i], b[j]) else 1
                D[i][j] = min(D[i + 1][j + 1] + c, D[i + 1][j] + 1, D[i][j + 1] + 1)
    res = [None] * n
    i = j = 0
    while i < n and j < m:
        c = 0 if matches(a[i], b[j]) else 1
        if D[i][j] == D[i + 1][j + 1] + c:
            res[i] = j
            i += 1
            j += 1
        elif D[i][j] == D[i + 1][j] + 1:
            i += 1
        else:
            j += 1
    return res

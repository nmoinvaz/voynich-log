"""Compare word-final glyphs only at unambiguous positions of minimum-edit alignments."""
from collections import Counter


def prefix_cost(x, y):
    cost = [list(range(len(y)+1))]
    for i, a in enumerate(x, 1):
        r = [i]
        for j, b in enumerate(y, 1):
            r.append(min(cost[-1][j]+1, r[-1]+1, cost[-1][j-1]+(a != b)))
        cost.append(r)
    return cost


def choices(x, y, requested):
    """Return the possible partners of each requested one-based position."""
    m, n = len(x), len(y)
    left = prefix_cost(x, y)
    right = prefix_cost(x[::-1], y[::-1])
    optimum = left[m][n]
    result = {}
    for i in requested:
        positions = set()
        for j in range(n+1):
            budget = optimum - right[m-i][n-j]
            if left[i-1][j]+1 == budget:
                positions.add(None)
            if j and left[i-1][j-1]+(x[i-1] != y[j-1]) == budget:
                positions.add(j)
        if not positions:
            raise ValueError("no optimal partner")
        result[i] = positions
    return result


def finals(x, y, xends, yends):
    counts, changes = Counter(), Counter()
    for i, locations in choices(x, y, xends).items():
        if len(locations) > 1:
            counts["ambiguous"] += 1
            continue
        j = next(iter(locations))
        if j is None:
            counts["deleted"] += 1
        elif j not in yends:
            counts["other"] += 1
        elif x[i-1] == y[j-1]:
            counts["same"] += 1
        else:
            counts["changed"] += 1
            changes[x[i-1], y[j-1]] += 1
    return counts, changes


def fixture(mutation):
    # The repeated letter may be deleted on either optimal path.
    x = ("ch", "y", "a", "a", "r")
    y = ("ch", "m", "a", "r")
    actual = choices(x, y, range(1, 6))
    if mutation == "tie":
        actual[3].discard(None)
    if actual != {1: {1}, 2: {2, None}, 3: {2, 3, None}, 4: {3, None}, 5: {4}}:
        raise ValueError("ambiguous positions failed")
    # Separate the substitution from the deletion with an exact match.
    x = ("ch", "y", "t", "a", "a", "r")
    y = ("ch", "m", "t", "a", "r")
    counts, changes = finals(x, y, {1, 2, 4, 6}, {2, 5} if mutation != "end" else {5})
    if (counts != Counter(ambiguous=1, other=1, changed=1, same=1)
            or changes != Counter({("y", "m"): 1})):
        raise ValueError("ending substitution failed")
    if finals(("m", "y"), ("y",), {1}, {1}) != (Counter(deleted=1), Counter()):
        raise ValueError("deleted position failed")

"""T1578: random forest on the published measures (standard library only).
usage: python3 -I -B t1578_forest.py DL OUT
Trains on the 74 meaningful and 38 gibberish rows of metrics_paperv1.csv (42 measures), ntree 500, mtry 6,
bootstrap with replacement, gini splits; scores the 5 Voynich rows (share of trees voting meaningful) and
reports out-of-bag shares for the gibberish rows. Ten forest seeds.
"""
import sys, os, csv, json, random, math

DL, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def load():
    rows = list(csv.reader(open(os.path.join(DL, "gaskell", "repo", "results", "metrics_paperv1.csv"), encoding="utf-8")))
    head, data = rows[0], rows[1:]
    X, y, names = [], [], []
    for r in data:
        names.append(r[0])
        X.append([float(v) for v in r[1:]])
        cls = r[0].split(" - ")[0]
        y.append("V" if cls == "Voynichese" else ("G" if cls == "Gibberish" else "M"))
    return head[1:], names, X, y


def gini(c1, n):
    if n == 0:
        return 0.0
    p = c1 / n
    return 2 * p * (1 - p)


def build(X, lab, idx, mtry, rng, nf):
    n = len(idx)
    c1 = sum(lab[i] for i in idx)
    if c1 == 0 or c1 == n or n < 2:
        return ("leaf", 1 if 2 * c1 > n else (0 if 2 * c1 < n else rng.randint(0, 1)))
    feats = rng.sample(range(nf), mtry)
    best = None
    parent = gini(c1, n) * n
    for f in feats:
        order = sorted(idx, key=lambda i: X[i][f])
        left1 = 0
        for k in range(1, n):
            left1 += lab[order[k - 1]]
            a, b = X[order[k - 1]][f], X[order[k]][f]
            if a == b:
                continue
            imp = gini(left1, k) * k + gini(c1 - left1, n - k) * (n - k)
            if best is None or imp < best[0]:
                best = (imp, f, (a + b) / 2)
    if best is None or best[0] >= parent - 1e-12:
        return ("leaf", 1 if 2 * c1 > n else (0 if 2 * c1 < n else rng.randint(0, 1)))
    _, f, t = best
    L = [i for i in idx if X[i][f] <= t]
    R = [i for i in idx if X[i][f] > t]
    return ("node", f, t, build(X, lab, L, mtry, rng, nf), build(X, lab, R, mtry, rng, nf))


def predict(tree, x):
    while tree[0] == "node":
        tree = tree[3] if x[tree[1]] <= tree[2] else tree[4]
    return tree[1]


def main():
    head, names, X, y = load()
    nf = len(head)
    train = [i for i, c in enumerate(y) if c in "MG"]
    lab = {i: (1 if y[i] == "M" else 0) for i in train}
    labv = [lab.get(i, 0) for i in range(len(y))]
    vo = [i for i, c in enumerate(y) if c == "V"]
    res = {"n_meaningful": sum(1 for i in train if y[i] == "M"), "n_gibberish": sum(1 for i in train if y[i] == "G"),
           "n_features": nf, "ntree": 500, "mtry": 6, "seeds": {}}
    ntree = 500
    mtry = int(math.sqrt(nf))
    for seed in range(10):
        rng = random.Random(1578 + seed)
        vote = {i: 0 for i in range(len(y))}
        oobn = {i: 0 for i in train}
        oobv = {i: 0 for i in train}
        for t in range(ntree):
            boot = [train[rng.randrange(len(train))] for _ in train]
            inb = set(boot)
            tree = build(X, labv, boot, mtry, rng, nf)
            for i in vo:
                vote[i] += predict(tree, X[i])
            for i in train:
                if i not in inb:
                    oobn[i] += 1
                    oobv[i] += predict(tree, X[i])
        r = {"voynich": {names[i]: vote[i] / ntree for i in vo}}
        g = {names[i]: oobv[i] / oobn[i] for i in train if y[i] == "G" and oobn[i]}
        r["gib_oob_top"] = sorted(g.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
        r["oob_acc"] = sum(1 for i in train if oobn[i] and ((oobv[i] / oobn[i] > 0.5) == (y[i] == "M"))) / len(train)
        r["gib_oob_max"] = max(g.values())
        r["meaningful_oob_min"] = min(oobv[i] / oobn[i] for i in train if y[i] == "M" and oobn[i])
        res["seeds"][str(seed)] = r
    json.dump(res, open(os.path.join(OUT, "stage1_forest_published.json"), "w"), sort_keys=True, indent=1)


main()

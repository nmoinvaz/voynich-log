import sys, random, array, math, os
out, N = sys.argv[1], int(sys.argv[2])
for case in range(N):
    R = random.Random(case)
    A = R.randint(4, 24); order = R.choice([o for o in (2, 3, 4, 5) if A ** o <= 3_000_000])
    lp = [math.log(R.random() * .9 + 1e-4) for _ in range(A ** order)]
    lpf = f"{out}/c{case}.lp"; array.array("d", lp).tofile(open(lpf, "wb"))
    nt = R.randint(10, 300); n = R.randint(500, 6000); unk = R.choice([0, .02, .1])
    toks = [-1 if R.random() < unk else min(int(R.paretovariate(1.2)) - 1, nt - 1) for _ in range(n)]
    ng = R.randint(3, 30); autokey = R.random() < .25
    prev = [-1 if R.random() < .1 else R.randrange(ng) for _ in range(n)]
    ids = list(range(nt)); R.shuffle(ids); groups = []
    pairs = not autokey and R.random() < .5
    while ids:
        if pairs and len(ids) >= 2 and R.random() < .3: groups.append([ids.pop(), ids.pop()])
        else: groups.append([ids.pop()])
    pf = [R.random() for _ in range(A * A)]; grate = R.choice([0.0, .1, .3]) if pairs else 0.0
    fixed = sorted(R.sample(range(nt), R.choice([0, 0, 2, 5])))
    sides = [R.randrange(2) for _ in range(nt)] if R.random() < .3 else None
    freq = [R.random() for _ in range(A)]; t = sum(freq); freq = [x / t for x in freq]
    moves, restarts = R.choice([20000, 100000, 300000]), R.choice([1, 2, 3])
    head = f"solve {A} {R.choice([0.5, 1.0, 2.0])!r} {moves} {restarts} {R.getrandbits(63)} {int(autokey)} {R.choice([2.0, 0.5])!r} {0.01!r} {R.choice([0.0005, 0.2])!r} {order} {lpf} {n}"
    gs = " ".join(f"{len(g)} " + " ".join(map(str, g)) for g in groups)
    body = " ".join([head, " ".join(map(repr, freq)), " ".join(map(str, toks)), " ".join(map(str, prev)), str(len(groups)), gs, " ".join(map(repr, pf)), repr(grate), str(len(fixed))] + [f"{v} {R.randrange(A)}" for v in fixed] + ([str(len(sides))] + list(map(str, sides)) if sides else []))
    open(f"{out}/c{case}.body", "w").write(body)
    print(case, f"A={A} order={order} n={n} autokey={int(autokey)} pairs={int(pairs)} grate={grate} fixed={len(fixed)} sides={int(bool(sides))} unk={unk}")

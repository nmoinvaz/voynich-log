"""T1806: the four checks. Plan: results/t1806/plan.md. Prints and writes numbers only.
Usage: python3.14 -B -s t1806_check.py REPO BIBLES DL DATA STATES OUT PHASE
  scores   checks 1 to 3 into OUT/checks.csv and OUT/states.csv
  replay   check 4 of DATA against DATA/replay into OUT/hashes.csv and OUT/sealed.csv"""
import collections, csv, hashlib, json, math, random, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1806_bench as B  # noqa: E402
import t1806_score as S  # noqa: E402
from t346_decode import bible_letters  # noqa: E402

SEEDS = range(5)


def write(path, rows):
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, keys, lineterminator="\n"); w.writeheader(); w.writerows(rows)


def check_true(data, truths):
    rows = []
    for name, t in truths.items():
        plain = (data / "sealed" / f"{name}.plain.txt").read_text()
        def guess(letters, whole=False):
            it = iter(letters)
            out = []
            for ln in t:
                g = []
                for w in ln:
                    units = [[u[0], next(it)] for u in w]
                    g += [["".join(u[0] for u in units), units[0][1]]] if whole else units
                out.append(g)
            assert next(it, None) is None
            return out
        for target in (name, f"{name}_noisy"):
            cipher = [ln.replace(" ", "") for ln in (data / "cipher" / f"{target}.txt").read_text().splitlines()]
            g = guess(plain)
            assert ["".join(u[0] for u in ln) for ln in g] == cipher, "cipher file differs from the truth's glyphs"
            r = S.score(t, g)
            noisy = target.endswith("_noisy")
            rows.append(dict(check=1, target=target, guess="true", acc=r["acc"], split=r["split"], units=r["units"],
                             words=r["words"], bar="" if noisy else "1.0", result="" if noisy else
                             ("passed" if r["acc"] == r["split"] == 1.0 else "failed")))
        for label, g in (("plaintext shifted one letter", guess(plain[1:] + plain[0])), ("every word one unit", guess(plain, True))):
            r = S.score(t, g)
            rows.append(dict(check=1, target=name, guess=label, acc=r["acc"], split=r["split"], units=r["units"], words=r["words"],
                             bar="<1.0", result="passed" if r["acc"] < 1.0 else "failed"))
    return rows


def check_chance(truths, bib):
    pool = bible_letters(bib, "Latin", "tail").translate(S.NORM)
    q = collections.Counter(pool)
    al = sorted(q); weights = [q[c] for c in al]
    rows = []
    for name, t in truths.items():
        f = collections.Counter(u[1].translate(S.NORM) for ln in t for w in ln for u in w)
        n = sum(f.values())
        p = sum(q[c] / len(pool) * f[c] / n for c in al)
        se = math.sqrt(p * (1 - p) / n)
        for k in SEEDS:
            for label, whole in (("chance, true splits", False), ("chance, every word one unit", True)):
                rnd = random.Random(f"1806-chance-{name}-{k}")
                g = []
                for ln in t:
                    words = [["".join(u[0] for u in w)] if whole else [u[0] for u in w] for w in ln]
                    g.append([[x, rnd.choices(al, weights)[0]] for w in words for x in w])
                r = S.score(t, g)
                row = dict(check=2, target=name, guess=label, seed=k, acc=r["acc"], split=r["split"], units=r["units"], words=r["words"])
                if not whole:
                    z = (r["acc"] - p) / se
                    row.update(expected=p, z=z, bar="|z|<=4", result="passed" if abs(z) <= 4 else "failed")
                rows.append(row)
    return rows


def check_states(repo, bib, dl, states):
    """Rebuild each stored T844 state from K and choice, write it in the guess format and score it."""
    import mx
    import t844_run as R
    R.H.ARGS = R.O.ARGS = (repo, bib, dl)
    mx.setup(str(repo), str(dl))
    lm_al = sorted(set(R.bible_letters(bib, "Latin", "tail")))
    t = S.truth(HERE.parent / "results/t587/t580_B_units.jsonl")
    t = B.cut(t)
    rows, cache = [], {}
    for p in sorted(states.glob("*.json")):
        d = json.loads(p.read_text())
        assert d["text"] == "t580", "a state of an unexpected text"
        if d["seed"] not in cache:
            tw, truth, gwords, words, seq, tid = R.prepare(d["text"], d["seed"])
            of, cands = R.L.lattice(gwords, words, seq, tid, True)
            cache[d["seed"]] = of, cands, seq, words, tid
        of, cands, seq, words, tid = cache[d["seed"]]
        end, _ = R.L.final(of, cands, d["choice"], seq, words)
        key = {u: lm_al[d["K"][i]] for u, i in tid.items()}
        it = iter(end)
        guess = [[[u[1], key.get(u, "")] for _ in ln for u in next(it)] for ln in t]
        r = S.score(t, guess)
        diff = abs(r["acc"] - d["acc"])
        rows.append(dict(state=p.name, sha256=B.sha(p), saved_acc=d["acc"], acc=r["acc"], diff=diff, saved_split=d["split_match"],
                         split=r["split"], split_diff=abs(r["split"] - d["split_match"]), bar=1e-9,
                         result="passed" if diff <= 1e-9 else "failed"))
    assert rows, "no state files"
    return rows


def replay(data, out):
    rows = []
    for name in B.NAMES:
        for rel in (f"cipher/{name}.txt", f"cipher/{name}_noisy.txt", f"sealed/{name}.units.jsonl", f"sealed/{name}.plain.txt"):
            a, b = B.sha(data / rel), B.sha(data / "replay" / rel)
            rows.append(dict(file=rel, sha256=a, replay_sha256=b, result="passed" if a == b else "failed"))
    write(out / "hashes.csv", rows)
    write(out / "sealed.csv", [dict(name=n, file=f"sealed/{n}.plain.txt", letters=len((data / "sealed" / f"{n}.plain.txt").read_text()),
                                    sha256=B.sha(data / "sealed" / f"{n}.plain.txt")) for n in B.FRESH])
    ciphers = [r for r in rows if r["file"].startswith("cipher/")]
    print(f"check 4: {sum(r['result'] == 'passed' for r in ciphers)} of {len(ciphers)} cipher files identical; "
          f"{sum(r['result'] == 'passed' for r in rows)} of {len(rows)} files")
    return all(r["result"] == "passed" for r in rows)


if __name__ == "__main__":
    repo, bib, dl, data, states, out = (Path(a).resolve() for a in sys.argv[1:7])
    out.mkdir(parents=True, exist_ok=True)
    if sys.argv[7] == "replay":
        sys.exit(0 if replay(data, out) else 3)
    truths = {n: S.truth(data / "sealed" / f"{n}.units.jsonl") for n in B.NAMES}
    checks = check_true(data, truths) + check_chance(truths, bib)
    st = check_states(repo, bib, dl, states)
    write(out / "checks.csv", checks); write(out / "states.csv", st)
    for c, rows in ((1, checks), (2, checks), (3, st)):
        judged = [r for r in rows if r.get("check", 3) == c and r.get("result")]
        print(f"check {c}: {sum(r['result'] == 'passed' for r in judged)} of {len(judged)} rows passed")
    sys.exit(0 if all(r.get("result") != "failed" for r in checks + st) else 3)

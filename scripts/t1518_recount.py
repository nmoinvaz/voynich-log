"""Recount of T187 under the reviewed conventions, read after the blind pass was pushed.
Usage: t1518_recount.py IVTFF_FILE OUTDIR"""
import csv
import math
import random
import re
import sys
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# True follows the reviewed code, False takes the other reading
CONVENTION = dict(lang_b=True, numbered_pages=True, min_three=True, filter_first=True,
                  tilde_joins=True, drop_odd_words=True, keep_braces=True)


def load(path, c):
    lang, hand, rows, start_page = {}, {}, [], None
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f[^.>]+)>\s*<!(.*)>", raw)
        if head:
            tags = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
            lang[head[1]], hand[head[1]] = tags.get("L"), tags.get("H")
            continue
        m = re.match(r"<(f[^.>]+)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        page, text = m[1], m[3]
        if c["numbered_pages"] and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
        if not c["tilde_joins"]:
            text = text.replace("<~>", ".")
        start, end = "<%>" in text or m[2] == "@", "<$>" in text
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if c["keep_braces"] else "", text).replace(",", ".")
        words = []
        for w in text.split("."):
            w = w.strip()
            if not w:
                continue
            if re.fullmatch(r"[a-z]+", w):
                words.append(len(GLYPH.findall(w)))
            else:
                letters = re.sub(r"[^a-z]", "", w.lower())
                ok = not c["drop_odd_words"] and "?" not in w and "*" not in w and "@" not in w and letters
                words.append(len(GLYPH.findall(letters)) if ok else None)
        if c["filter_first"]:
            words = [w for w in words if w is not None]
        if words:
            rows.append(dict(page=page, lang=lang.get(page), hand=hand.get(page),
                             words=words, start=start, end=end))
    return rows


def hand_lines(rows, hand, c):
    need = 3 if c["min_three"] else 2
    return [r["words"] for r in rows
            if r["hand"] == hand and not r["end"] and len(r["words"]) >= need
            and (r["lang"] == "B" or not c["lang_b"])]


def lang_b_paragraph_body(rows):
    paras, last = [], None
    for r in rows:
        if r["lang"] != "B":
            continue
        if r["start"] or not paras or r["page"] != last:
            paras.append([])
        paras[-1].append(r["words"])
        last = r["page"]
    return [line for p in paras for line in p[:-1] if len(line) >= 3]


def pack(line):
    final, mid = line[-1], [w for w in line[1:-1] if w is not None]
    return (0 if final is None else 1, final or 0, len(mid), sum(mid))


def measure(packed):
    fn = fs = mn = ms = 0
    for a, b, c, d in packed:
        fn += a
        fs += b
        mn += c
        ms += d
    return 1 - (fs / fn) / (ms / mn), fn, fs / fn, mn, ms / mn


def bootstrap(lines, draws, rng):
    packed = [pack(x) for x in lines]
    out = sorted(measure([rng.choice(packed) for _ in packed])[0] for _ in range(draws))
    mean = sum(out) / draws
    sd = math.sqrt(sum((x - mean) ** 2 for x in out) / (draws - 1))
    lo, hi = int(0.025 * draws), draws - 1 - int(0.025 * draws)
    return out[lo], out[hi], sd


def end_se(sd, n, q=0.025, z=1.959964):
    return sd * math.sqrt(q * (1 - q) / n) / (math.exp(-z * z / 2) / math.sqrt(2 * math.pi))


def pct(x):
    return f"{100 * x:+.1f}"


def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    rows = load(path, CONVENTION)
    checks = []

    def exact(name, target, got, deciding):
        checks.append((name, target, got, "exact", deciding, "yes" if target == got else "no"))

    def drawn(name, target, got, sd, deciding, shown=None):
        tol = 100 * 4 * math.sqrt(2) * end_se(sd, 200) + 0.05
        ok = abs(100 * got - float(target)) <= tol
        checks.append((name, target, shown or f"{100 * got:+.3f}", f"{tol:.3f}", deciding, "yes" if ok else "no"))

    ref = ["group,shortening,lo200,hi200,sd200,lo20000,hi20000,share_draws_below_5pct"]
    target = {"2": (1051, "+5.4", "+3.2", "+7.7", 1520), "3": (815, "+7.8", "+5.5", "+10.4", 1521)}
    for hand, (n, short, lo_t, hi_t, seed) in target.items():
        lines = hand_lines(rows, hand, CONVENTION)
        s = measure([pack(x) for x in lines])[0]
        lo, hi, sd = bootstrap(lines, 200, random.Random(seed))
        rng = random.Random(seed + 100)
        packed = [pack(x) for x in lines]
        big = sorted(measure([rng.choice(packed) for _ in packed])[0] for _ in range(20000))
        below = sum(x < 0.05 for x in big) / len(big)
        ref.append(f"hand{hand},{100 * s:.3f},{100 * lo:.3f},{100 * hi:.3f},{100 * sd:.3f},"
                   f"{100 * big[500]:.3f},{100 * big[19499]:.3f},{below:.4f}")
        for source in ("t184_192.md", "F189"):
            if source == "t184_192.md":
                exact(f"hand {hand} lines ({source})", str(n), str(len(lines)), "yes")
            exact(f"hand {hand} shortening % ({source})", short, pct(s), "yes")
            drawn(f"hand {hand} lower end % ({source})", lo_t, lo, sd, "yes")
            drawn(f"hand {hand} upper end % ({source})", hi_t, hi, sd, "yes")
        exact(f"hand {hand} call: shortening >= 5% and lower end > 0", "yes",
              "yes" if s >= 0.05 and lo > 0 else "no", "yes")
    exact("bootstrap draws (F189)", "200", "200", "no")

    body = lang_b_paragraph_body(rows)
    s, fn, fm, mn, mm = measure([pack(x) for x in body])
    lo, hi, sd = bootstrap(body, 200, random.Random(1518))
    exact("T169 B line-final words", "1975", str(fn), "no")
    exact("T169 B final mean glyphs", "4.28", f"{fm:.2f}", "no")
    exact("T169 B mid-line words", "15900", str(mn), "no")
    exact("T169 B mid mean glyphs", "4.60", f"{mm:.2f}", "no")
    exact("T169 B shortening %", "+6.9", pct(s), "no")
    drawn("T169 B lower end %", "+5.5", lo, sd, "no")
    drawn("T169 B upper end %", "+8.4", hi, sd, "no")

    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("name", "target", "recount", "tolerance", "deciding", "pass"))
        w.writerows(checks)
    (out / "reference.csv").write_text("\n".join(ref) + "\n")

    toggles = ["variant,hand,lines,final_n,final_mean,mid_n,mid_mean,shortening"]
    for name in ["reviewed"] + list(CONVENTION):
        c = dict(CONVENTION)
        if name != "reviewed":
            c[name] = False
        variant = load(path, c)
        for hand in "23":
            lines = hand_lines(variant, hand, c)
            s, fn, fm, mn, mm = measure([pack(x) for x in lines])
            toggles.append(f"{'reviewed' if name == 'reviewed' else 'not_' + name},{hand},{len(lines)},"
                           f"{fn},{fm:.3f},{mn},{mm:.3f},{100 * s:.3f}")
    (out / "toggles.csv").write_text("\n".join(toggles) + "\n")

    # exploratory: the reviewed seed and draw order
    rng = random.Random(2)
    replay = ["hand,lo,hi"]
    for hand in "23":
        lo, hi, _ = bootstrap(hand_lines(rows, hand, CONVENTION), 200, rng)
        replay.append(f"{hand},{100 * lo:+.1f},{100 * hi:+.1f}")
    (out / "replay_exploratory.csv").write_text("\n".join(replay) + "\n")


main()

"""T1770 positive control: combining marks planted inside Latin Bible words.
Usage: t1770_control.py REPO BIBLES WORK DL OUT.md"""
import html, random, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t227_228 import bible_u  # noqa: E402
from t392_cv_language import norm  # noqa: E402
from t402_end_lock import MINW, SEED, windows  # noqa: E402
from t1770_reader import SEG, fixed_bible_u  # noqa: E402

MARKS = "\u0303\u0331\u030d"
RATES = (("Camsa-like", .19), ("Barasana-like", .59))


def normed(ws):
    return [x for x in (norm(w) for w in ws) if x]


def plant(raw, rate, rnd):
    segs = [html.unescape(s) for s in re.findall(SEG, raw, flags=re.S)]
    runs = [w for s in segs for w in re.findall(r"[^\W\d_]+", s)]
    p = rate * len(runs) / sum(len(w) - 1 for w in runs); planted = 0

    def mark(m):
        nonlocal planted
        out = []
        for i, c in enumerate(m[0]):
            out.append(c)
            if i + 1 < len(m[0]) and rnd.random() < p: out.append(rnd.choice(MARKS)); planted += 1
        return "".join(out)

    body = "".join(f"<seg id='b.X.1.{i}'>{html.escape(re.sub(r'[^\W\d_]+', mark, s), quote=False)}</seg>\n"
                   for i, s in enumerate(segs, 1))
    return body, planted


def end_lock(ws):
    return windows(ws[:MINW], random.Random(SEED))


if __name__ == "__main__":
    bib, work, outp = Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), Path(sys.argv[5])
    here = Path(__file__).resolve().parent
    md = ["## T1770 positive control: marks planted inside Latin words\n"]
    orig = bible_u(bib, "Latin"); truth = normed(orig); ok = True
    same = fixed_bible_u(bib, "Latin") == orig; ok &= same
    md += [f"Unplanted Latin: {len(orig):,} words; fixed reader returns the same list: {'yes' if same else 'NO'}.\n",
           "| Plant | Marks planted | Old reader words / original | Fixed reader + norm equals original | "
           "End lock original | End lock old | End lock fixed | Pass |", "|---|---:|---:|---|---:|---:|---:|---|"]
    raw = (bib / "Latin.xml").read_text(encoding="utf-8")
    for label, rate in RATES:
        d = work / f"plant_{int(rate * 100)}"; d.mkdir(parents=True, exist_ok=True)
        body, k = plant(raw, rate, random.Random(f"1770-{rate}"))
        (d / "Latin.xml").write_text(body, encoding="utf-8")
        old, fix = bible_u(d, "Latin"), normed(fixed_bible_u(d, "Latin"))
        good = len(old) >= 1.1 * len(orig) and fix == truth; ok &= good
        md.append(f"| {label} ({rate} per word) | {k:,} | {len(old) / len(orig):.3f} | {'yes' if fix == truth else 'NO'} | "
                  f"{end_lock(truth):.4f} | {end_lock(normed(old)):.4f} | {end_lock(fix):.4f} | {'pass' if good else 'FAIL'} |")
    md += ["", "| Wrapper mode | Reader in the script | Reader in a worker process | Start method | Pass |", "|---|---|---|---|---|"]
    for mode, want in (("old", "bible_u"), ("fixed", "fixed_bible_u")):
        r = subprocess.run([sys.executable, "-B", "-s", str(here / "t1770_reader.py"), mode, str(here / "t1770_probe.py"), *sys.argv[1:5]],
                           capture_output=True, text=True, check=True).stdout.split()
        good = r[:2] == [want, want] and r[3] == "args-ok"; ok &= good
        md.append(f"| {mode} | {r[0]} | {r[1]} | {r[2]} | {'pass' if good else 'FAIL'} |")
    md.append(f"\nPositive control: {'pass' if ok else 'FAIL'}.\n")
    outp.write_text("\n".join(md), encoding="utf-8"); print("\n".join(md))
    sys.exit(0 if ok else 1)

"""T1218. Compare the replayed T751 files and every number F841 and T751's README state."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "results/t751", ROOT / "results/t1218/replay"
LEDGER = "/Users/nathan/Source/voynich-log/scripts"
HERE = str(ROOT / "scripts")


def files():
    print("| File | Result |\n|---|---|")
    for old in sorted(OLD.iterdir()):
        name = old.name
        if name in ("README.md", "plan.md"):
            continue
        new = NEW / name
        if not new.exists():
            result = "missing"
        elif old.read_bytes() == new.read_bytes():
            result = "identical"
        elif name.startswith("done."):
            a, b = (p.read_text().split()[:3] for p in (old, new))
            result = "same exit code, time differs" if a == b else "DIFFERS"
        elif name.startswith("fixture_"):
            a, b = old.read_text().replace(LEDGER, "S"), new.read_text().replace(HERE, "S")
            top = lambda t: re.sub(r"line \d+, in <module>", "line N, in <module>", t)  # noqa: E731
            result = "script path and <module> line number differ" if a != b and top(a) == top(b) else "DIFFERS"
        else:
            result = "DIFFERS"
        print(f"| {name} | {result} |")
    extra = sorted(p.name for p in NEW.iterdir() if not (OLD / p.name).exists())
    print("\nOnly in the replay:", ", ".join(extra))


def numbers():
    load = lambda n: json.loads((NEW / n).read_text())  # noqa: E731
    sc = {s: load(f"score_{s}.json") for s in ("All", "A", "B")}
    po = {s: load(f"post_{s}.json") for s in ("All", "A", "B")}
    rows = [r for c in range(4) for r in load(f"gate_{c}.json")["rows"]]
    a, pa = sc["All"], po["All"]
    joins = [100*p["join"] for p in a["pairs"] if p["gaps"] >= 30]
    s3, p4, r3 = "{:+.3f}".format, "{:.4f}".format, "{:.3f}".format
    table = [
        ("Planted copies detected of 20", "15", str(sum(r["detected"] for r in rows)), "F841"),
        ("Matched lines", "2,069", f"{a['lines']:,}", "F841"),
        ("ZL gaps", "14,574", f"{a['gaps']:,}", "F841"),
        ("IT2a joins", "467", str(a["joins"]), "F841"),
        ("Class pairs", "46", str(a["primary"]["kept"]), "F841"),
        ("IT2a vs ZL doubtful, Spearman", "+0.889", s3(a["primary"]["rho"]), "F841"),
        ("Its null mean", "+0.520", s3(a["primary"]["null"]), "F841"),
        ("Its upper-p", "0.0001", p4(a["primary"]["p"]), "F841"),
        ("IT2a vs GC2a doubtful, Spearman", "+0.878", s3(a["beside"]["GC2a"]["rho"]), "F841"),
        ("Its null mean", "+0.463", s3(a["beside"]["GC2a"]["null"]), "README"),
        ("vs ZL all lines, Spearman", "+0.865", s3(a["beside"]["ZL3b all lines"]["rho"]), "README"),
        ("Its null mean", "+0.501", s3(a["beside"]["ZL3b all lines"]["null"]), "README"),
        ("Inner-cut rate, Spearman", "-0.496", s3(a["splits"]["rho"]), "README"),
        ("Its null mean", "+0.051", s3(a["splits"]["null"]), "README"),
        ("Its upper-p", "0.998", r3(a["splits"]["p"]), "README"),
        ("Inner-cut class pairs", "26", str(a["splits"]["kept"]), "README"),
        ("IT2a inner cuts", "209", str(a["cuts"]), "README"),
        ("Inner positions", "58,796", f"{a['positions']:,}", "README"),
        ("ZL vs GC2a, Spearman", "+0.930", s3(a["zl_vs_gc"]), "README"),
        ("Section A, Spearman", "+0.912", s3(sc["A"]["primary"]["rho"]), "README"),
        ("Section B, Spearman", "+0.850", s3(sc["B"]["primary"]["rho"]), "README"),
        ("Section A, upper-p", "0.0001", p4(sc["A"]["primary"]["p"]), "README"),
        ("Section B, upper-p", "0.0001", p4(sc["B"]["primary"]["p"]), "README"),
        ("Comma gaps joined / all", "416 / 1163", f"{pa['comma_joins']} / {pa['comma_gaps']}", "README"),
        ("Comma gaps joined, %", "36", f"{100*pa['comma_joins']/pa['comma_gaps']:.0f}", "README"),
        ("Period gaps joined / all", "51 / 13411", f"{pa['period_joins']} / {pa['period_gaps']}", "README"),
        ("Period gaps joined, %", "0.4", f"{100*pa['period_joins']/pa['period_gaps']:.1f}", "README"),
        ("Period-gap pairs, All", "42", str(pa["kept"]), "README"),
        ("Period-gap Spearman, All", "+0.686", s3(pa["rho"]), "F841"),
        ("Its null mean", "+0.130", s3(pa["null"]), "F841"),
        ("Its upper-p", "0.0001", p4(pa["p"]), "README"),
        ("Period-gap Spearman, B", "+0.664", s3(po["B"]["rho"]), "README"),
        ("Its null mean", "-0.031", s3(po["B"]["null"]), "README"),
        ("Period-gap Spearman, A", "+0.346", s3(po["A"]["rho"]), "README"),
        ("Its upper-p", "0.074", r3(po["A"]["p"]), "README"),
        ("Lowest to highest join rate, %", "0 to 44", f"{min(joins):.0f} to {max(joins):.0f}", "README"),
    ]
    print("\n| Number | T751 | Replay | Source | Match |\n|---|---|---|---|---|")
    bad = 0
    for name, old, new, source in table:
        same = old.replace(",", "") == new.replace(",", "")
        bad += not same
        text = (ROOT / "findings.csv").read_text() if source == "F841" else (OLD / "README.md").read_text()
        if source == "F841":
            text = next(x for x in text.splitlines() if x.startswith("F841,"))
        short = old.split(" / ")[0].split(" to ")[0]
        assert any(v in text for v in (short, re.sub(r"^([+-])0\.", r"\1.", short), short.replace("0.", ".", 1))), (name, old, source)
        print(f"| {name} | {old} | {new} | {source} | {'yes' if same else 'NO'} |")
    print(f"\n{len(table)} numbers, {bad} differ.")


files()
numbers()

"""T815: freeze the structural gate inputs and score Pliny T580 controls before any annealing.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t815_gate.py REPO BIBLES WORK DL OUTDIR SLOTDL
"""
import collections
import hashlib
import json
import math
import os
import random
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t580_soft_cap_run_on as G  # noqa: E402
import t459_hands as hands  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

SEEDS = (8150, 8151, 8152)
KEEP = ("alpha", "beta1", "beta2", "beta3")
RES = HERE.parent / "results"
PAGE = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
HEADER = re.compile(r"<(f\d+[rv]\d?)>\s")
PARA = re.compile(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)")


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, sort_keys=True) + "\n")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def transcript(path):
    """Paragraph words and page languages, using the ZL loader's transcription choices."""
    langs, pages, rows = {}, {}, []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        if h := HEADER.match(raw):
            pages[h[1]] = None
        if h := PAGE.match(raw):
            langs[h[1]] = h[2]
            pages[h[1]] = h[2]
            continue
        m = PARA.match(raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words = [w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            rows.append({"page": m[1], "line": int(m[2]), "lang": langs.get(m[1]), "words": words})
    return langs, pages, rows


def folio_number(page):
    return int(re.match(r"f(\d+)", page)[1])


def fitting_words(rows, lang):
    return [tuple(G.E.LIFT.N.glyphs(w)) for r in rows if r["lang"] == lang and folio_number(r["page"]) % 4 != 1
            for w in r["words"]]


def lengths(words):
    return [len(w) for w in words]


def h2(words):
    stream = [x for w in words for x in (*w, "_")]
    big = collections.Counter(zip(stream, stream[1:]))
    uni = collections.Counter(stream[:-1])
    return -sum(v / sum(big.values()) * math.log2(v / uni[a]) for (a, _), v in big.items())


def wasserstein(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    na, nb = len(a), len(b)
    total = pa = pb = 0.0
    for k in range(1, max(ca | cb) + 1):
        pa += ca[k] / na
        pb += cb[k] / nb
        total += abs(pa - pb)
    return total


def variation(a, b):
    def pooled(x):
        c = collections.Counter(min(k, 15) for k in x)
        return {k: c[k] / len(x) for k in range(1, 16)}
    pa, pb = pooled(a), pooled(b)
    return sum(abs(pa[k] - pb[k]) for k in pa) / 2


def measures(words):
    ls = lengths(words)
    return {"words": len(words), "glyphs": sum(ls), "h2": h2(words), "mean_length": sum(ls) / len(ls)}


def permuted_tables(seed):
    """Permute spellings only among letters in one frozen table and role."""
    rnd = random.Random(f"t815 tables {seed}")
    full = dict(G.E.T.FULL)
    groups = collections.defaultdict(list)
    for code in full:
        role, table, _ = code.split("_")
        groups[role, table].append(code)
    for codes in groups.values():
        codes.sort()
        spellings = [full[c] for c in codes]
        rnd.shuffle(spellings)
        full.update(zip(codes, spellings))
    return full


def pliny_units(dl):
    words = pliny(Path(dl), set(range(20, 28)))
    plain = G.E.LIFT.N.cipher.clean_line(" ".join(words))[:G.E.LIFT.N.LETTERS]
    if len(plain) != G.E.LIFT.N.LETTERS:
        raise ValueError(f"Pliny has {len(plain)} normalized letters, need {G.E.LIFT.N.LETTERS}")
    random.seed(G.E.LIFT.N.SEED)
    units = G.E.LIFT.N.cipher.respace_plaintext(plain)
    if "".join(units) != plain:
        raise ValueError("Pliny unitizer does not preserve the plaintext")
    return units


def metric_tests():
    assert abs(variation([1, 2], [1, 3]) - .50) < 1e-12
    assert abs(wasserstein([1, 2], [1, 3]) - .5) < 1e-12
    words = [("a", "b"), ("a",), ("a", "b")]
    stream = ["a", "b", "_", "a", "_", "a", "b", "_"]
    big = collections.Counter(zip(stream, stream[1:]))
    uni = collections.Counter(stream[:-1])
    want = -sum(v / sum(big.values()) * math.log2(v / uni[a]) for (a, _), v in big.items())
    assert h2(words) == want


def main():
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    metric_tests()
    G.M.page_info = lambda: hands.page_info(repo / "voynich_20261028/data/ZL3b-n.txt")
    G.setup(out)
    n = G.E.LIFT.N

    original = dict(G.E.T.FULL)
    groups = [{"id": code, "role": code.split("_")[0], "table": code.split("_")[1], "letter": code.split("_")[2],
               "spelling": spelling, "glyphs": list(n.glyphs(spelling))}
              for code, spelling in sorted(original.items()) if code.split("_")[1] in KEEP]
    dump(out / "groups.json", {"source": "T580 base tables, four-table desk", "chart": "r2", "groups": groups})

    refs, holdout = {}, {"rule": "integer folio number 1 mod 4; all sides and panels", "transcriptions": {}}
    for name in ("ZL3b", "IT2a"):
        langs, pages, rows = transcript(repo / f"voynich_20261028/data/{name}-n.txt")
        holdout["transcriptions"][name] = {
            "all_pages": sorted(p for p in pages if folio_number(p) % 4 == 1),
            "paragraph_pages": {L: sorted({r["page"] for r in rows if r["lang"] == L and folio_number(r["page"]) % 4 == 1})
                                for L in "AB"},
        }
        refs[name] = {L: fitting_words(rows, L) for L in "AB"}
    dump(out / "holdout.json", holdout)
    for name in holdout["transcriptions"].values():
        for L in "AB":
            if len(name["paragraph_pages"][L]) < 10:
                raise SystemExit(f"holdout-inadequate: fewer than 10 {L} paragraph pages")

    # Reproduce an archived T580 text before substituting Pliny or permuting assignments.
    X, _ = G.make(.25, "B", .05, 900)
    baseline = {"lines": G.F.dump(X) == (RES / "t580/B_seed900.lines.jsonl").read_text(),
                "layout": G.S22.layout(X) == (RES / "t580/B_seed900.layout.json").read_text()}
    if not all(baseline.values()):
        dump(out / "compatibility.json", {"verdict": "control-failed", "baseline": baseline})
        raise SystemExit("control-failed: T580 B seed 900 does not reproduce")

    units = pliny_units(dl)
    dump(out / "generated/pliny_units.json", units)
    G.M.U.UNITS["Latin"] = units
    rows, artifacts = [], {}
    generated = out / "generated"
    for seed in SEEDS:
        full = permuted_tables(seed)
        G.E.T.FULL.clear()
        G.E.T.FULL.update(full)
        dump(generated / f"tables_seed{seed}.json", {c: s for c, s in sorted(full.items()) if c.split("_")[1] in KEEP})
        for L in "AB":
            X, truth = G.make(.25, L, .05, seed)
            stem = generated / f"pliny_{L}_seed{seed}"
            stem.with_suffix(".lines.jsonl").write_text(G.F.dump(X))
            dump(stem.with_suffix(".truth.json"), truth)
            words = G.E.SC.words(X)
            got = measures(words)
            artifacts[f"{L}|{seed}"] = {"lines_sha256": sha(stem.with_suffix(".lines.jsonl")),
                                        "truth_sha256": sha(stem.with_suffix(".truth.json")), **got}
            for name in refs:
                target = measures(refs[name][L])
                dh2 = abs(got["h2"] - target["h2"])
                w1 = wasserstein(lengths(words), lengths(refs[name][L]))
                tv = variation(lengths(words), lengths(refs[name][L]))
                passed = dh2 <= .20 and w1 <= .50 and tv <= .10
                rows.append({"seed": seed, "section": L, "reference": name, "generated_h2": got["h2"],
                             "reference_h2": target["h2"], "h2_difference": dh2, "length_w1": w1,
                             "length_tv": tv, "pass": passed})

    direct = [Path(__file__), HERE.parent / "results/t815/plan.md", repo / "voynich_20261028/data/ZL3b-n.txt",
              repo / "voynich_20261028/data/IT2a-n.txt", repo / "voynich_20261028/controls/references/naibbe_tables.csv",
              dl / "pliny/phi0978.phi001.perseus-lat2.xml", dl / "bible/Latin.xml",
              HERE / "t580_soft_cap_run_on.py", HERE / "t579_tables_lift_cap.py", HERE / "t572_tables_lift.py",
              HERE / "t565_fewer_tables.py", HERE / "t461_naibbe_state.py", out / "groups.json", out / "holdout.json"]
    (out / "inputs.sha256").write_text("".join(f"{sha(p)}  {p}\n" for p in direct))
    verdict = "compatible" if all(r["pass"] for r in rows) else "system-incompatible"
    result = {"verdict": verdict, "settings": {"x": .25, "p_h": .05, "seeds": list(SEEDS), "plaintext": "Pliny NH 20-27",
              "letters": n.LETTERS, "unitizer_seed": n.SEED, "tables": "seeded permutations within table and role"},
              "gates": {"h2_difference": .20, "length_w1": .50, "length_tv": .10}, "baseline_t580_B_seed900": baseline,
              "holdout_structure_caveat": "T580 groups and chart used the whole Voynich text; the chart was selected on A (F639).",
              "references": {name: {L: measures(refs[name][L]) for L in "AB"} for name in refs},
              "generated": artifacts, "cells": rows}
    dump(out / "compatibility.json", result)

    md = ["# T815 compatibility gate", "", "Pliny NH 20–27, T580 `x=.25`, `p_h=.05`; three frozen seeds. No annealing or Voynich decoding ran.",
          "References exclude every folio numbered `1 mod 4`. H2 follows T229, including the `_` word boundary. TV pools lengths 15 and above.",
          "", "Archived T580 B seed 900 reproduction: " + ", ".join(f"{k} {'identical' if v else 'DIFFERS'}" for k, v in baseline.items()) + ".",
          "", "| Seed | Section | Reference | Generated H2 | Reference H2 | H2 difference | Length W1 | Length TV | Gate |",
          "|---:|:---:|:---:|---:|---:|---:|---:|---:|:---:|"]
    for r in rows:
        md.append(f"| {r['seed']} | {r['section']} | {r['reference']} | {r['generated_h2']:.4f} | {r['reference_h2']:.4f} | "
                  f"{r['h2_difference']:.4f} | {r['length_w1']:.4f} | {r['length_tv']:.4f} | {'pass' if r['pass'] else 'FAIL'} |")
    md += ["", "Gates: |ΔH2| ≤ 0.20 bit, W1 ≤ 0.50 glyph, TV ≤ 0.10. Every row must pass.", "",
           "**Holdout limitation:** T580's group inventory and chart used the whole Voynich text, holdout pages included; the chart was selected on A (F639). "
           "The holdout is clean of plaintext fitting, not of glyph-group structure.", "", f"Verdict: **{verdict}**."]
    (out / "compatibility.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    if verdict != "compatible":
        raise SystemExit(2)


if __name__ == "__main__":
    main()

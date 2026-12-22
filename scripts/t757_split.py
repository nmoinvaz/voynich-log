"""Recover the unrounded split-control endpoints behind T434g's withheld result."""
import builtins
import io
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t434g_split_words as split
from t757_edits import ROOT, METHODS, generate, runner, verify
from t757_rows import check_gate


def controls(repo, variant, target, fault):
    check_gate(target, variant)
    original = builtins.open, io.open
    try:
        calls = runner.base.swap(target)
        lines = split.T.vlines(repo, "ZL")
    finally:
        builtins.open, io.open = original
    verify(calls, "split input substitution")
    idx = split.A.eligible(lines)
    pages = [v["page"] for v in lines]
    words = [v["words"] for v in lines]
    vocabulary, _ = split.vocab([v["words"] for v in lines if v["clean"]])
    posted = (ROOT / variant / "all/t434g/t434g.md").read_text().split("### IT2a")[0]
    rng = Random(split.SEED+int(fault))
    values = []
    for rate in (.10, .03):
        planted = split.plant(words, pages, idx, vocabulary, rate, Random(split.SEED))
        values.append(split.estat(split.pair_list(planted, pages, idx), vocabulary, rng))
    for tokens in (split.T.naibbe_words(repo), split.T.timm_words(repo)):
        pasted = split.A.pour(lines, tokens, Random(split.SEED), "greedy")
        vocab, _ = split.vocab(pasted)
        values.append(split.estat(split.pair_list(pasted, pages, idx), vocab, rng))
    verify(all(split.fmt(v) in posted for v in values), "T434g controls differ")
    positive, _, naibbe, timm = [v["lo"] for v in values]
    passed = positive > 0 and naibbe <= 0 and timm <= 0
    verify(("Controls (ZL): pass" in posted) == passed, "T434g decision")
    print(f"| {variant} | {positive:+.9f} | {naibbe:+.9f} | {timm:+.9f} | {passed} |")


if __name__ == "__main__":
    runner.protect([Path(arg).resolve() for arg in [sys.argv[1], sys.argv[2], sys.argv[4]]])
    repo = Path(sys.argv[1])
    source = repo / runner.base.ZL
    check_gate(source, "original")
    print("# T757 · Row 11d controls at higher precision")
    print("\nLower endpoints of T434g's 95% page intervals. The 10% plant must clear zero.")
    print("Neither negative control may clear zero. The 3% plant only calibrates the row.")
    print("\n| Reading | 10% plant | Naibbe | Timm | Pass |\n|---|---:|---:|---:|---|")
    with TemporaryDirectory(dir=ROOT) as tmp:
        target = Path(tmp) / "selected.txt"
        for variant in METHODS:
            generate(source, target, variant)
            controls(repo, variant, target, "--mutate=seed" in sys.argv)

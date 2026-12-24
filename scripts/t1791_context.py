"""Surrogates against T1786's line shuffles and Naibbe. Added after the scores; solves nothing and decides nothing."""
import json, statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    new = json.loads((ROOT / "results/t1791/score.json").read_text())["languages"]
    old = json.loads((ROOT / "results/t1786/score.json").read_text())["languages"]
    md = ["# T1791 beside T1786's comparisons (added after the scores, not deciding)", "",
          "Share kept is (mean J - mean shuffle) / (H(V) - mean shuffle), Currier B. The two counts apply T1786's test "
          "(higher by more than the larger spread) to each surrogate in place of V.", "",
          "| language | H(V) | mean H(J_k) | mean of 5 line shuffles | share of V's excess kept | J above all 5 shuffles | "
          "J above Naibbe |", "|---|---:|---:|---:|---:|---:|---:|"]
    for lang, res in new.items():
        texts = old[lang]["B"]["texts"]
        js = list(res["J"].values())
        beats = lambda j, x: j["H"] - texts[x]["H"] > max(j["spread"], texts[x]["spread"])
        v = res["V"]["H"]
        mj = statistics.fmean(j["H"] for j in js)
        ms = statistics.fmean(texts[f"S{k}"]["H"] for k in range(1, 6))
        md.append(f"| {lang} | {v:+.4f} | {mj:+.4f} | {ms:+.4f} | {(mj - ms) / (v - ms):.0%} | "
                  f"{sum(all(beats(j, f'S{k}') for k in range(1, 6)) for j in js)} of 5 | "
                  f"{sum(beats(j, 'Naibbe') for j in js)} of 5 |")
    text = "\n".join(md) + "\n"
    (ROOT / "results/t1791/context.md").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()

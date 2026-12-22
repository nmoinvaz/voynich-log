"""T695: T667's D on generated texts. See results/t695/plan.md.
Usage: t695_run.py REPO BIBLES WORK DL controls|score"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import fmean, median, pstdev
import json
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t458_selfcite as port
import t663_length as old
import t663_lines as lines
from t663_lines import glyphs
from t667_length import exact

LOG = Path(__file__).resolve().parents[1]
ROOT, T667 = LOG / "results/t695", LOG / "results/t667"
SOURCE = "664b29d999ac113da7aff860cace156dea70c425"  # agent/t595-two-scribes
ARM_C = "da372be9ff7ee3a007d52fb6bbc48858afcf378c"  # agent/t649-opener-choice
T686 = "4f04ac68aaea58321f61899518ebafbc1df6ab23"  # runs/i288-t686
SEEDS, MORE, TIMM, LINES, PAGE = range(980, 985), range(1040, 1045), (19, 1, 2, 3), 1200, 29
WANT_B, WANT_A = -.245, .011


def git_blob(commit, path):
    return subprocess.run(["git", "-C", str(LOG), "show", f"{commit}:{path}"], capture_output=True, check=True).stdout


def digest(raw):
    return sha256(raw).hexdigest()


def stored(read, stem):
    """A stored text as (page, paragraph) pairs of word strings, and its miscounted words."""
    layout = json.loads(read(stem + ".layout.json"))
    flat = iter([json.loads(line) for line in read(stem + ".lines.jsonl").splitlines()])
    out, bad = [], 0
    for page, paragraphs in enumerate(layout):
        for sizes in paragraphs:
            units = [next(flat) for _ in sizes]
            if [len(line) for line in units] != sizes:
                raise ValueError(f"layout mismatch in {stem}")
            bad += sum(len(glyphs("".join(w))) != len(w) for line in units for w in line)
            out.append((page, [tuple("".join(w) for w in line) for line in units]))
    if next(flat, None) is not None:
        raise ValueError(f"lines left over in {stem}")
    return out, bad


def blocks(paragraphs):
    """Paragraphs as T667's blocks of one Voynich section."""
    vocab = Counter()
    for _, paragraph in paragraphs:
        for words in paragraph:
            vocab.update(w for w in words[1:-1] if w)
    return [(page, [("", words) for words in paragraph], vocab) for page, paragraph in paragraphs]


def score(rows, terminal):
    scale = pstdev(x for r in rows for x in r[1])

    def mean(sample, pos):
        return [float(x) for x in old.page_ci([r[0] for r in sample], [old.d(r[1], scale, pos) for r in sample])]

    d, low, high = mean(rows, -1)
    sigma = exact([sorted(r[1]) for r in rows], scale, "")
    opened = [r for r in rows if r[2]]
    return dict(pages=len({r[0] for r in rows}), main=len(rows), d=d, low=low, high=high, null_sd=sigma, z=d / sigma,
                final=mean(terminal, -1), final_lines=len(terminal), first=mean(opened, 0), first_lines=len(opened))


def measure(paragraphs):
    rows, terminal, c = lines.collect(blocks(paragraphs), False)
    raw = [[len(glyphs(w)) for w in words] for _, paragraph in paragraphs for words in paragraph[:-1]
           if len(words) >= 4]
    scale = pstdev(x for r in raw for x in r)
    return dict(score(rows, terminal), physical=c["all"], dropped=c["split"], cut=c["guessed"], short=c["short"],
                raw_lines=len(raw), raw=fmean(old.d(r, scale) for r in raw))


def timm(dl):
    class Marked(port.Generator):
        def line(self, para_initial, para_final):
            self.starts.append(para_initial)
            return super().line(para_initial, para_final)

    runs, starts = [], []
    for seed in TIMM:
        runs.append(port.generate(dl, seed, LINES))
        marked = Marked(seed, LINES)
        marked.starts = [True]
        if marked.run() != runs[-1]:
            raise ValueError("noting paragraph starts changed the text")
        starts.append(marked.starts)
    return runs, starts


def timm_paragraphs(run, starts=None, offset=0):
    """29-line pages, cut into the generator's own paragraphs when starts are given."""
    out = []
    for i, line in enumerate(run):
        if i % PAGE == 0 or (starts and starts[i]):
            out.append((offset + i // PAGE, []))
        out[-1][1].append(tuple(line.split()))
    return out


def controls(repo, dl):
    table = (T667 / "tables.md").read_text().splitlines()
    have = lambda *values: "| " + " | ".join(map(str, values)) + " |" in table
    voynich, adapter = {}, {}
    for key, sample in lines.voynich(repo, dl):
        rows, terminal, c = lines.collect(sample, False)
        s = score(rows, terminal)
        checks = dict(
            inventory=have(key, c["all"], c["empty"], c["split"], c["unknown"], c["short"], len(terminal), len(rows)),
            main=have(key, s["pages"], s["main"], f"{s['d']:+.6f}", f"{s['low']:+.6f}", f"{s['high']:+.6f}",
                      f"{s['null_sd']:.7f}", f"{s['z']:+.4f}"),
            final=have(key, "Final", s["final_lines"], *(f"{x:+.5f}" for x in s["final"])),
            first=have(key, "First", s["first_lines"], *(f"{x:+.5f}" for x in s["first"])))
        voynich[key] = dict(s, checks=checks)
        if key.startswith("ZL"):
            plain = [(page, [words for _, words in block]) for page, block, _ in sample]
            adapter[key] = lines.collect(blocks(plain), False) == (rows, terminal, c)

    files, texts, bad = [], {}, 0
    for group, commit, folder, seeds in (("pair", None, "results/t595", SEEDS),
                                         ("arm c", ARM_C, "results/t649/c", [*SEEDS, *MORE])):
        for hand in "AB":
            for seed in seeds:
                if hand == "B" and seed in MORE:
                    continue
                stem = f"{folder}/{hand}_seed{seed}"
                read = (lambda p: git_blob(commit, p)) if commit else (lambda p: (LOG / p).read_bytes())
                for ext in (".lines.jsonl", ".layout.json"):
                    here = digest(read(stem + ext))
                    there = None if commit else digest(git_blob(SOURCE, stem + ext))
                    files.append(dict(path=stem + ext, sha256=here, equals_source=None if commit else here == there))
                texts[group, hand, seed], wrong = stored(read, stem)
                bad += wrong

    runs, starts = timm(dl)
    saved = json.loads(git_blob(T686, "results/t686/check.json"))["sha256"]["runs"]
    hashes = {str(s): digest(("\n".join(r) + "\n").encode()) for s, r in zip(TIMM, runs)}
    raw = (repo / "voynich_phase6/data/timm_generated_text.txt").read_bytes()
    port_equal = b"\n".join(x for x in raw.split(b"\n") if x and not x.startswith(b"#")) == "\n".join(runs[0]).encode()
    out = dict(voynich=voynich, adapter=adapter, files=files, miscounted_words=bad,
               timm=dict(sha256=hashes, equals_t686={s: hashes[s] == saved[s] for s in hashes}, port=port_equal))
    out["pass"] = bool(all(all(v["checks"].values()) for v in voynich.values()) and all(adapter.values())
                       and len(adapter) == 2 and all(f["equals_source"] is not False for f in files)
                       and not bad and all(out["timm"]["equals_t686"].values()) and port_equal)
    return out, texts, (runs, starts)


def yes(x):
    return "yes" if x else "no"


def control_report(c):
    md = ["# T695 controls", "", "## T667's Voynich values through the same functions", "",
          "| Reading | Lines | D | Low | High | Null SD | Final | First | Inventory, main, final, first equal T667 |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for key, v in c["voynich"].items():
        md.append(f"| {key} | {v['main']} | {v['d']:+.6f} | {v['low']:+.6f} | {v['high']:+.6f} | {v['null_sd']:.7f} | "
                  f"{v['final'][0]:+.5f} | {v['first'][0]:+.5f} | {', '.join(map(yes, v['checks'].values()))} |")
    md += ["", "## Adapter for generated texts, fed ZL", "", "| Reading | Same rows and counts |", "|---|---|"]
    md += [f"| {k} | {yes(v)} |" for k, v in c["adapter"].items()]
    md += ["", "## Stored texts", "", "T595 files are compared with agent/t595-two-scribes at 664b29d. "
           "Arm c is read from commit da372be9; its hashes are recorded only.", "",
           "| File | sha256 | Equals source |", "|---|---|---|"]
    md += [f"| {f['path']} | `{f['sha256'][:16]}` | {'—' if f['equals_source'] is None else yes(f['equals_source'])} |"
           for f in c["files"]]
    md += ["", f"Words whose glyph count differs from the stored units: {c['miscounted_words']}.", "",
           "## Timm", "", "| Seed | sha256 | Equals T686 |", "|---:|---|---|"]
    md += [f"| {s} | `{h[:16]}` | {yes(c['timm']['equals_t686'][s])} |" for s, h in c["timm"]["sha256"].items()]
    md += ["", f"Seed 19 equals the stored port output: {yes(c['timm']['port'])}.", "", f"Controls pass: {c['pass']}"]
    return "\n".join(md) + "\n"


def verdict(a, b):
    if abs(b - WANT_B) <= .2 * abs(WANT_B) and abs(a - WANT_A) <= .1:
        return "makes"
    return "misses" if b > -.1 else "partial"


def scores(texts, made):
    runs, starts = made
    out = {}
    for (group, hand, seed), paragraphs in texts.items():
        out[f"{group}|{hand}|{seed}"] = measure(paragraphs)
    for cut, mark in (("own paragraphs", starts), ("29-line pages", [None] * len(runs))):
        pooled = []
        for i, (seed, run, s) in enumerate(zip(TIMM, runs, mark)):
            out[f"Timm, {cut}|—|{seed}"] = measure(timm_paragraphs(run, s))
            pooled += timm_paragraphs(run, s, offset=i * LINES)
        out[f"Timm, {cut}|—|pooled"] = measure(pooled)
    return out


def tables(x, voynich):
    pick = lambda group, hand, seeds: [x[f"{group}|{hand}|{s}"]["d"] for s in seeds]
    md = ["# T695 tables", "", "## Median D over seeds", "",
          "| Text | Hand | Seeds | Median D | Lowest seed | Highest seed | Band | In band |", "|---|---|---|---:|---:|---:|---|---|"]
    band = {"A": f"{WANT_A - .1:+.3f} to {WANT_A + .1:+.3f}", "B": f"{WANT_B * 1.2:+.3f} to {WANT_B * .8:+.3f}"}
    inside = {"A": lambda d: abs(d - WANT_A) <= .1, "B": lambda d: abs(d - WANT_B) <= .2 * abs(WANT_B)}
    for h in "AB":
        v = voynich[f"ZL3b-{h}"]
        md.append(f"| Voynich ZL | {h} | — | {v['d']:+.3f} (95% {v['low']:+.3f} to {v['high']:+.3f}) | — | — | "
                  f"{h}: {band[h]} | — |")

    def line(name, hand, seeds, values, against):
        m = median(values)
        md.append(f"| {name} | {hand} | {seeds} | {m:+.3f} | {min(values):+.3f} | {max(values):+.3f} | "
                  f"{'; '.join(f'{h}: {band[h]}' for h in against)} | "
                  f"{'; '.join(f'{h}: {yes(inside[h](m))}' for h in against)} |")
        return m

    result = {}
    for group, name in (("pair", "Pair (T595)"), ("arm c", "Arm c (T649)")):
        a, b = (line(name, h, "980-984", pick(group, h, SEEDS), h) for h in "AB")
        result[name] = a, b, verdict(a, b)
    line("Arm c, further seeds (beside)", "A", "1040-1044", pick("arm c", "A", MORE), "A")
    for cut in ("own paragraphs", "29-line pages"):
        beside = "" if cut == "own paragraphs" else " (beside)"
        m = line(f"Timm, {cut}{beside}", "—", "19, 1, 2, 3", pick(f"Timm, {cut}", "—", TIMM), "BA")
        if not beside:
            reading = "makes (B bands)" if inside["B"](m) else "misses" if m > -.1 else "partial (B bands)"
            result["Timm, one text for both"] = None, m, reading
    md += ["", "## Reading under the rule", "", "| Text | A | B | Reading |", "|---|---:|---:|---|"]
    md += [f"| {n} | {'—' if a is None else f'{a:+.3f}'} | {b:+.3f} | {v} |" for n, (a, b, v) in result.items()]
    md += ["", "## Every text", "",
           "D with its 95% page interval, the exact null SD, and the lines left out: before an opener read as a "
           "split (Split), openers cut (Cut) and lines under four words (Short).", "",
           "| Text | Hand | Seed | Lines | Pages | Split | Cut | Short | D | Low | High | Null SD | D/SD |",
           "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, v in x.items():
        group, hand, seed = key.split("|")
        md.append(f"| {group} | {hand} | {seed} | {v['main']} | {v['pages']} | {v['dropped']} | {v['cut']} | "
                  f"{v['short']} | {v['d']:+.3f} | {v['low']:+.3f} | {v['high']:+.3f} | {v['null_sd']:.4f} | "
                  f"{v['z']:+.2f} |")
    md += ["", "## Beside", "",
           "Paragraph-final lines and first words on T667's scale, and D on all non-final lines without split rules.",
           "", "| Text | Hand | Seed | Final lines | Final D | First-word D | Raw lines | Raw D |",
           "|---|---|---|---:|---:|---:|---:|---:|"]
    for h in "AB":
        v = voynich[f"ZL3b-{h}"]
        md.append(f"| Voynich ZL | {h} | — | {v['final_lines']} | {v['final'][0]:+.3f} | {v['first'][0]:+.3f} | — | — |")
    for key, v in x.items():
        group, hand, seed = key.split("|")
        md.append(f"| {group} | {hand} | {seed} | {v['final_lines']} | {v['final'][0]:+.3f} | {v['first'][0]:+.3f} | "
                  f"{v['raw_lines']} | {v['raw']:+.3f} |")
    return "\n".join(md) + "\n", result


def main():
    repo, dl, stage = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), sys.argv[5]
    ROOT.mkdir(parents=True, exist_ok=True)
    checked, texts, made = controls(repo, dl)
    (ROOT / "controls.json").write_text(json.dumps(checked, indent=1) + "\n")
    (ROOT / "controls.md").write_text(control_report(checked))
    print(f"controls pass: {checked['pass']}", flush=True)
    if not checked["pass"]:
        raise SystemExit("control-failed")
    if stage != "score":
        return
    x = scores(texts, made)
    md, result = tables(x, checked["voynich"])
    (ROOT / "scores.json").write_text(json.dumps(dict(texts=x, reading=result), indent=1) + "\n")
    (ROOT / "tables.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()

"""T1560 stage 2: T236 rebuilt under the reviewed code's conventions, one switch per unstated step.
Usage: t1560_stage2.py OUTDIR"""

import csv
import html
import json
import math
import pathlib
import random
import re
import sys
import unicodedata
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1560_core as core  # noqa: E402

RESEARCH = core.HOME / "Source/voynich-research"
ZL = RESEARCH / "voynich_20261028/data/ZL3b-n.txt"
TABLES = RESEARCH / "voynich_20261028/controls/references/naibbe_tables.csv"
ROOT = pathlib.Path(__file__).resolve().parent.parent

AS_CODE = {
    "braces": "keep", "units": "ligature", "bad": "drop", "tilde": "join", "at_start": True,
    "ratio": "voynich", "wrap": "width", "jump_sigma": 0.5, "pliny": "ascii", "folios": "numbered",
}
TABLE_NAMES = ["alpha", "beta1", "beta2", "beta3", "gamma1", "gamma2"]
CARDS = [20, 8, 8, 8, 4, 4]
BETA_GAMMA = {"A": (2, 3), "B": (2, 0)}


def glyphs(word, units):
    if units == "letter":
        return tuple(word)
    return tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|.", word))


def voynich(language, opt):
    """Pages of paragraphs of lines of glyph tuples."""
    page_language = {}
    pages, last = [], None
    for raw in ZL.read_text(encoding="utf-8").split("\n"):
        folio = r"(f\d+[rv]\d?)" if opt["folios"] == "numbered" else r"(f\w+)"
        header = re.match("<" + folio + r">\s.*\$L=([AB])", raw)
        if header:
            page_language[header.group(1)] = header.group(2)
            continue
        locus = re.match("<" + folio + r"\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not locus or page_language.get(locus.group(1)) != language:
            continue
        page, mark, text = locus.groups()
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
        if opt["tilde"] == "break":
            text = text.replace("<~>", ".")
        start = "<%>" in text or (opt["at_start"] and mark == "@")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if opt["braces"] == "keep" else "", text)
        words = []
        for token in re.split(r"[.,]", text):
            if opt["bad"] == "drop":
                good = re.fullmatch(r"[a-z]+", token)
            else:
                token = token.strip()
                good = bool(token)
                if good and not re.fullmatch(r"[a-z]+", token):
                    token += "?"
            if good:
                words.append(glyphs(token, opt["units"]))
        if not words:
            continue
        if page != last:
            pages.append([])
            last = page
        if start or not pages[-1]:
            pages[-1].append([])
        pages[-1][-1].append(words)
    return pages


def flat(text):
    return [w for page in text for para in page for line in para for w in line]


def mean_length(words):
    return sum(map(len, words)) / len(words)


def skeleton(text):
    out = []
    for page in text:
        row = []
        for para in page:
            body = para[:-1] if len(para) > 1 else para
            row.append((sum(map(len, para)), sum(len(w) for line in body for w in line) / len(body)))
        out.append(row)
    return out


def pliny(mode):
    if mode == "xml":
        return [w.replace("j", "i").replace("v", "u") for w in core.pliny_stream()]
    source = core.PLINY.read_text(encoding="utf-8")
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', source)
    words = []
    for number, body in zip(parts[1::2], parts[2::2]):
        if 20 <= int(number) <= 27:
            body = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body,
                          flags=re.S)
            body = html.unescape(re.sub(r"<[^>]+>", " ", body)).lower()
            words += re.findall(r"[a-z]+", body.replace("j", "i").replace("v", "u"))
    return words


def plain_letters(words):
    text = unicodedata.normalize("NFD", " ".join(words))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    swaps = {"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}
    text = "".join(swaps.get(c, c) for c in text.lower())
    text = "".join(c for c in text if c.isalpha() and c.isascii())
    return text.replace("w", "uu").replace("j", "i").replace("k", "c")


def respace(letters, rng):
    out, i = [], 0
    while i < len(letters):
        step = 1 if i == len(letters) - 1 or rng.random() < 17 / 36 else 2
        out.append(letters[i:i + step])
        i += step
    return out


def load_tables(units):
    with TABLES.open(encoding="utf-8-sig") as handle:
        return {tuple(r["code"].split("_")): glyphs(r["glyphs"], units)
                for r in csv.DictReader(handle)}


class Cipher:
    def __init__(self, units):
        self.g = load_tables(units)
        self.unigrams = {v for k, v in self.g.items() if k[0] == "unigram"}
        self.pairs = {}
        for (s1, _, a), prefix in self.g.items():
            if s1 != "prefix":
                continue
            for (s2, _, b), suffix in self.g.items():
                if s2 == "suffix":
                    self.pairs.setdefault(prefix + suffix, set()).add((a, b))
        self.cache = {}

    def options(self, token):
        """(word, table indexes) for one plaintext unit."""
        if token in self.cache:
            return self.cache[token]
        if len(token) == 1:
            out = [(self.g["unigram", t, token], (i,)) for i, t in enumerate(TABLE_NAMES)]
        else:
            out = []
            for i, t1 in enumerate(TABLE_NAMES):
                for j, t2 in enumerate(TABLE_NAMES):
                    word = self.g["prefix", t1, token[0]] + self.g["suffix", t2, token[1]]
                    if word not in self.unigrams and self.pairs[word] == {(token[0], token[1])}:
                        out.append((word, (i, j)))
            if not out:
                word = self.g["prefix", "alpha", token[0]] + self.g["suffix", "alpha", token[1]]
                out = [(word, (0, 0))]
        self.cache[token] = out
        return out


def near_copy(a, b):
    return a == b or core.one_edit(a, b)


def generate(cipher, stream, skel, scale, ratio, beta, gamma, seed, sigma=None, clock=None):
    """clock None: plain homophone choice; "token" or "paragraph": window over the tables."""
    rng = random.Random(seed)
    total = min(sum(n for page in skel for n, _ in page), len(stream))
    paragraphs = sum(map(len, skel))
    text, at, used, k = [], 0, 0, 0

    def choose(token, line, centre):
        options = cipher.options(token)
        weights = []
        for word, tables in options:
            if clock is None:
                x = 1
                for t in tables:
                    x *= CARDS[t]
            else:
                x = 1.0
                for t in tables:
                    x *= CARDS[t] * math.exp(-(t - centre) ** 2 / (2 * sigma ** 2))
            if line:
                x *= ratio(line[-1][-1], word[0]) ** beta
                if gamma and any(near_copy(word, p) for p in line[-3:]):
                    x *= 1 + gamma
            weights.append(x)
        return rng.choices(options, weights)[0][0]

    for page in skel:
        if at + sum(n for n, _ in page) > len(stream):
            break
        out_page = []
        for n, width in page:
            if clock == "paragraph":
                centre = 5 * k / paragraphs
            k += 1
            lines, line, length = [], [], 0
            for token in stream[at:at + n]:
                if clock == "token":
                    centre = 5 * used / total
                elif clock is None:
                    centre = 0
                word = choose(token, line, centre)
                if line and length + len(word) > width * scale:
                    lines.append(line)
                    line, length = [], 0
                    word = choose(token, line, centre)
                line.append(word)
                length += len(word)
                used += 1
            lines.append(line)
            out_page.append(lines)
            at += n
        text.append(out_page)
    return text


def wrap(stream, skel, scale, layout, mode):
    if mode == "lines":
        words, out = iter(stream), []
        for page in layout:
            new_page = []
            for para in page:
                new_para = [[w for _, w in zip(line, words)] for line in para]
                new_para = [line for line in new_para if line]
                if new_para:
                    new_page.append(new_para)
            if new_page:
                out.append(new_page)
        return out
    text, at = [], 0
    for page in skel:
        if at + sum(n for n, _ in page) > len(stream):
            break
        out_page = []
        for n, width in page:
            lines, line, length = [], [], 0
            for word in stream[at:at + n]:
                if line and length + len(word) > width * scale:
                    lines.append(line)
                    line, length = [], 0
                line.append(word)
                length += len(word)
            lines.append(line)
            out_page.append(lines)
            at += n
        text.append(out_page)
    return text


def smoothed_ratio(text):
    count = Counter((a[-1], b[0]) for page in text for para in page for line in para
                    for a, b in zip(line, line[1:]))
    total = sum(count.values())
    left, right = Counter(), Counter()
    for (x, y), v in count.items():
        left[x] += v
        right[y] += v
    return lambda x, y: (count[x, y] + .5) * total / ((left[x] + 1) * (right[y] + 1))


def occurrences(text, ratio):
    rows = []
    for page in text:
        tokens = [(word, pi, li, wi) for pi, para in enumerate(page)
                  for li, line in enumerate(para) for wi, word in enumerate(line)]
        for j, (word, _, li, wi) in enumerate(tokens):
            near = any(core.one_edit(t[0], word) for t in tokens[max(0, j - 20):j])
            edge = math.log(ratio(tokens[j - 1][0][-1], word[0])) if wi else None
            form = None if word[-1] == "?" else word
            rows.append((form, [float(li == 0), float(wi == 0), float(near), edge]))
    uses = {}
    for form, values in rows:
        if form is not None:
            uses.setdefault(form, []).append(values)
    return [u[:3] for u in uses.values() if len(u) >= 3]


class Setup:
    """Everything one set of switches needs to build any of the ten texts."""

    def __init__(self, opt):
        self.opt = opt
        self.voynich = {L: voynich(L, opt) for L in "AB"}
        self.cipher = Cipher(opt["units"])
        latin = pliny(opt["pliny"])
        tokens = respace(plain_letters(latin), random.Random(20261218))
        nb, na = len(flat(self.voynich["B"])), len(flat(self.voynich["A"]))
        self.stream = {"B": tokens[:nb + 3000], "A": tokens[nb + 3000:nb + na + 6000]}
        self.ratio = {L: smoothed_ratio(self.voynich[L]) for L in "AB"}
        plain = generate(self.cipher, self.stream["B"], skeleton(self.voynich["B"]), 1.0,
                         self.ratio["B"], 0, 0, 1)
        self.scale = mean_length(flat(plain)) / mean_length(flat(self.voynich["B"]))
        self.pliny = [tuple(w) for w in latin]
        self.timm = [glyphs("".join(re.findall(r"[a-z]", w)), opt["units"])
                     for w in core.timm_stream()]

    def text(self, name, language, seed=7):
        layout = self.voynich[language]
        if name == "voynich":
            return layout
        skel = skeleton(layout)
        if name in ("pliny", "timm"):
            stream = self.pliny if name == "pliny" else self.timm
            scale = mean_length(stream[:20000]) / mean_length(flat(layout))
            return wrap(stream, skel, scale, layout, self.opt["wrap"])
        beta, gamma = BETA_GAMMA[language]
        sigma, clock = (2, "token") if name == "smooth" else (self.opt["jump_sigma"], "paragraph")
        return generate(self.cipher, self.stream[language], skel, self.scale, self.ratio[language],
                        beta, gamma, seed, sigma, clock)

    def result(self, name, language, seed=7, draw_seed=1560):
        text = self.text(name, language, seed)
        ratio = self.ratio[language] if self.opt["ratio"] == "voynich" else smoothed_ratio(text)
        types = occurrences(text, ratio)
        return {"types": len(types), "tokens": len(flat(text)),
                "paragraphs": sum(map(len, text)),
                "measures": core.measure(types, seed=draw_seed)}


def exact_tie_p(types, draws=1000, seed=3):
    """p with ties compared as raw floats, so equal statistics an ulp apart do not count."""
    def diff(picks, m):
        first = [u[k][m] for u, k in zip(types, picks) if u[k][m] is not None]
        later = [u[j][m] for u, k in zip(types, picks) for j in range(3)
                 if j != k and u[j][m] is not None]
        return sum(first) / len(first) - sum(later) / len(later)

    observed = [diff([0] * len(types), m) for m in range(4)]
    hits = [0] * 4
    rng = random.Random(seed)
    for _ in range(draws):
        picks = [rng.randrange(3) for _ in types]
        for m in range(4):
            hits[m] += abs(diff(picks, m)) >= abs(observed[m])
    return [(1 + h) / (draws + 1) for h in hits]


# step, code convention, where, the other choice (key of ALTERNATES)
STEPS = [
    ("braces", "letters inside {...} kept", "scripts/t130_133.py:19"),
    ("units", "ch sh cth ckh cph cfh are one glyph", "scripts/song_check.py:22"),
    ("bad", "tokens not all a-z dropped from the line", "scripts/t130_133.py:20"),
    ("tilde", "<~> removed so the two words join", "scripts/t130_133.py:19"),
    ("at_start", "an @ locus also starts a paragraph", "scripts/t130_133.py:18"),
    ("folios", "only folios named f<number>r/v, so fRos is left out", "scripts/t130_133.py:15"),
    ("ratio", "M3 uses the Voynich's smoothed edge ratio for every text",
     "scripts/t236_intro.py:75"),
    ("wrap", "Pliny and Timm wrapped by glyph width per paragraph", "scripts/t236_intro.py:83"),
    ("jump_sigma", "jump control sigma 0.5 against 2 for the smooth window",
     "scripts/t236_intro.py:86"),
    ("pliny", "Pliny read by regex as runs of a-z", "scripts/t223_solver3.py:20"),
]
# steps with no single alternative to switch to
FIXED = [
    ("near", "one-edit source excludes the identical word, previous 20 tokens of the page",
     "scripts/t236_intro.py:49", "as the plan"),
    ("m3", "M3 skips line-initial tokens", "scripts/t236_intro.py:50", "as the plan"),
    ("clock", "jump window moves 5/paragraphs tables at every paragraph start",
     "scripts/t236_intro.py:34", "see window_step_per_paragraph in stage2.json"),
    ("seeds", "plaintext seed 20261218, generator seed 7, relabel seed 3",
     "scripts/t236_intro.py:73", "see seed_spread in stage2.json"),
    ("slices", "B takes the first nB+3000 plaintext units, A the next", "scripts/t236_intro.py:74",
     "not varied"),
    ("scale", "width scale from a T231 run with beta 0, gamma 0, seed 1", "scripts/t236_intro.py:77",
     "not varied"),
    ("ties", "relabel hits compare raw floats, so some exact ties are missed",
     "scripts/t236_intro.py:67", "see exact_tie_p in stage2.json"),
]
CHECKED = [("jump", "M1"), ("timm", "M2"), ("voynich", "M1"), ("voynich", "M2")]


def write_unstated(path, results, effects):
    def cells(res):
        return " ".join(f"{n} {m} A {res[n + '_A']['measures'][m]['d']:+.1f}"
                        f" B {res[n + '_B']['measures'][m]['d']:+.1f};" for n, m in CHECKED)

    def gate(found):
        jump, timm = found["gates"]["jump M1 full bar"], found["gates"]["timm M2 full bar"]
        loose = found["gates"]["jump M1 D>0"]
        effect = any(all(found["gates"][f"voynich {m} effect"].values()) for m in ("M1", "M2"))
        return (f"jump full bar {'pass' if all(jump.values()) else 'fail'}, "
                f"jump D>0 {'pass' if all(loose.values()) else 'fail'}, "
                f"timm full bar {'pass' if all(timm.values()) else 'fail'}, "
                f"voynich effect {'yes' if effect else 'none'}")

    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "code convention", "where", "other choice", "D under other choice",
                         "gates under other choice"])
        writer.writerow(["(code)", "all conventions as run", "", "", cells(results),
                         gate({"gates": gates(results)})])
        for step, convention, where in STEPS:
            found = effects[step]
            writer.writerow([step, convention, where, ALTERNATES[step], cells(found["results"]),
                             gate(found)])
        for step, convention, where, note in FIXED:
            writer.writerow([step, convention, where, note, "", ""])


TEXTS = ["pliny", "smooth", "timm", "jump", "voynich"]
ROW_NAMES = {"Pliny": "pliny", "window hybrid, smooth": "smooth", "Timm": "timm",
             "window jumps": "jump", "Voynich": "voynich"}
ALTERNATES = {
    "braces": "delete", "units": "letter", "bad": "keep", "tilde": "break", "at_start": False,
    "ratio": "own", "wrap": "lines", "jump_sigma": 2, "pliny": "xml", "folios": "all",
}


def target_table():
    """(text, language) -> types and (printed D, printed p) per measure from results/t236.md."""
    out = {}
    for line in (ROOT / "results/t236.md").read_text(encoding="utf-8").split("\n"):
        if not line.startswith("| ") or line.startswith("| Text"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        name = next(v for k, v in ROW_NAMES.items() if k in cells[0])
        language = re.search(r"(?:Control|Voynich) ([AB])", cells[0]).group(1)
        values = [re.match(r"(\S+) \(p ([\d.]+)\)", c).groups() for c in cells[2:]]
        out[name, language] = (int(cells[1].replace(",", "")), values)
    return out


DECIDING = {
    ("jump", "A", "M1"), ("jump", "B", "M1"), ("timm", "A", "M2"), ("timm", "B", "M2"),
    ("voynich", "A", "M1"), ("voynich", "A", "M2"), ("voynich", "B", "M1"),
    ("voynich", "B", "M2"), ("pliny", "B", "M1"), ("smooth", "B", "M1"),
}
DECIDING_P = {("voynich", "A", "M2"), ("voynich", "B", "M1")}


def p_tolerance(target, own_hits):
    target_hits = round(target * 1001) - 1
    edge = lambda p, h: h <= 0 or p >= 1 or h >= 1000
    if edge(target, target_hits) or own_hits <= 0 or own_hits >= 1000:
        pbar = (target_hits + own_hits + 1) / 2002
        se = math.sqrt(2 * pbar * (1 - pbar) / 1000)
    else:
        own = (1 + own_hits) / 1001
        se = math.sqrt(target * (1 - target) / 1000 + own * (1 - own) / 1000)
    return 4 * se + 0.0005


def checks(results):
    rows = []
    for (name, language), (types, values) in sorted(target_table().items()):
        mine = results[f"{name}_{language}"]
        label = f"{name} {language}"
        rows.append([f"{label} types", types, mine["types"], 0, types == mine["types"], "no"])
        for m, (d_text, p_text) in zip(core.MEASURES, values):
            got = mine["measures"][m]
            half = 0.0005 if m == "M3" else 0.05
            deciding = "yes" if (name, language, m) in DECIDING else "no"
            rows.append([f"{label} {m} D", d_text, f"{got['d']:+.4f}", half,
                         abs(got["d"] - float(d_text)) <= half + 1e-9, deciding])
            tol = p_tolerance(float(p_text), got["hits"])
            deciding = "yes" if (name, language, m) in DECIDING_P else "no"
            rows.append([f"{label} {m} p", p_text, f"{got['p']:.4f}", f"{tol:.4f}",
                         abs(got["p"] - float(p_text)) <= tol, deciding])
    return rows


def gates(results):
    """Positive controls under both readings, and the Voynich effects under the call's rule."""
    def d(name, language, m):
        return results[f"{name}_{language}"]["measures"][m]["d"]

    def passes(name, language, m):
        bar = max(d("pliny", language, m), d("smooth", language, m)) + 2
        return (d(name, language, m) > 0 and results[f"{name}_{language}"]["measures"][m]["p"] < .01
                and d(name, language, m) >= bar)

    out = {}
    for name, m in (("jump", "M1"), ("timm", "M2")):
        out[f"{name} {m} full bar"] = {L: passes(name, L, m) for L in "AB"}
        out[f"{name} {m} D>0"] = {L: d(name, L, m) > 0 for L in "AB"}
    for m in ("M1", "M1b", "M2"):
        out[f"voynich {m} effect"] = {L: passes("voynich", L, m) for L in "AB"}
        for L in "AB":
            controls = (d("pliny", L, m), d("smooth", L, m))
            out[f"voynich {L} {m} excess"] = {
                "signed": round(d("voynich", L, m) - max(controls), 3),
                "size": round(abs(d("voynich", L, m)) - max(map(abs, controls)), 3)}
    return out


def table(setup, draw_seed=1560):
    return {f"{name}_{L}": setup.result(name, L, draw_seed=draw_seed)
            for L in "AB" for name in TEXTS}


def main():
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    base = Setup(AS_CODE)
    results = table(base)
    print("base", flush=True)
    with (out / "checks.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T236", "recount", "tolerance", "pass", "deciding"])
        for row in checks(results):
            writer.writerow(row[:4] + ["yes" if row[4] else "no", row[5]])
    reviewed_draws = table(base, draw_seed=3)
    print("draw seed 3", flush=True)

    effects = {}
    for step, value in ALTERNATES.items():
        other = table(Setup({**AS_CODE, step: value}))
        effects[step] = {"results": other, "gates": gates(other)}
        print(step, flush=True)

    spread = {}
    for name in ("smooth", "jump"):
        for L in "AB":
            runs = [base.result(name, L, seed=s)["measures"] for s in range(101, 121)]
            spread[f"{name}_{L}"] = {m: {"d": [r[m]["d"] for r in runs],
                                         "p": [r[m]["p"] for r in runs]} for m in core.MEASURES}
            print("spread", name, L, flush=True)

    seed_gates = {}
    for L in "AB":
        for m in ("M1", "M1b", "M2"):
            bar = max(results[f"pliny_{L}"]["measures"][m]["d"],
                      results[f"smooth_{L}"]["measures"][m]["d"]) + 2
            jump = spread[f"jump_{L}"][m]
            if m == "M1":
                seed_gates[f"jump M1 {L}"] = {
                    "D>0": sum(d > 0 for d in jump["d"]),
                    "full bar": sum(d > 0 and p < .01 and d >= bar
                                    for d, p in zip(jump["d"], jump["p"]))}

    pairs = list(zip(spread["jump_A"]["M1"]["d"], spread["jump_B"]["M1"]["d"]))
    seed_gates["jump M1 both D>0"] = sum(a > 0 and b > 0 for a, b in pairs)

    printed = target_table()
    ties = {}
    for L in "AB":
        for name in TEXTS:
            text = base.text(name, L)
            mine = exact_tie_p(occurrences(text, base.ratio[L]))
            ties[f"{name}_{L}"] = {m: {"p": p, "printed": printed[name, L][1][i][1],
                                       "same": f"{p:.3f}" == printed[name, L][1][i][1]}
                                   for i, (m, p) in enumerate(zip(core.MEASURES, mine))}

    halves = {}
    for L in "AB":
        lines = [(li == 0, len(line)) for page in base.voynich[L] for para in page
                 for li, line in enumerate(para)]
        flags = [first for first, n in lines for _ in range(n)]
        half = len(flags) // 2
        halves[L] = {"first half": 100 * sum(flags[:half]) / half,
                     "second half": 100 * sum(flags[half:]) / (len(flags) - half)}

    shares = {}
    for name in ("timm", "voynich"):
        for L in "AB":
            types = occurrences(base.text(name, L), base.ratio[L])
            shares[f"{name}_{L}"] = {
                "M2 first": 100 * sum(u[0][2] for u in types) / len(types),
                "M2 later": 100 * sum(u[1][2] + u[2][2] for u in types) / (2 * len(types))}

    paragraphs = {L: sum(map(len, skeleton(base.voynich[L]))) for L in "AB"}
    summary = {
        "results": results, "gates": gates(results), "draw_seed_3": reviewed_draws,
        "unstated": effects, "seed_spread": spread, "seed_gates": seed_gates, "m2_shares": shares,
        "exact_tie_p": ties, "first_line_share_by_half": halves,
        "window_step_per_paragraph": {L: 5 / paragraphs[L] for L in "AB"},
    }
    write_unstated(out / "unstated.csv", results, effects)
    (out / "stage2.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")


main()

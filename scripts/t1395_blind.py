"""Blind recount of T157 from its report, task row and finding."""
import random
import re
import statistics
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
DRAWS = 200


def clean(text, braces):
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if braces == "deleted":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = text.replace("<->", " ")
    text = re.sub(r"<[^<>]*>", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]


def load(braces):
    langs = {"A": {"first": [], "mid": [], "all": []}, "B": {"first": [], "mid": [], "all": []}}
    for raw in DATA.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if head:
            found = re.search(r"\$L=(\w)", head[1])
            lang = found[1] if found else None
            continue
        line = re.match(r"<f\w+\.\d+,.(\w)\w(?:;\w)?>\s+(.*)", raw)
        if not line or line[1] != "P" or lang not in langs:
            continue
        words = clean(line[2], braces)
        part = langs[lang]
        part["all"] += words
        part["mid"] += words[1:-1]
        if "<%>" in line[2]:
            part["first"] += words[:1]
    return langs


def splittable(word, vocab):
    g = GLYPH.findall(word)
    return any("".join(g[:i]) in vocab and "".join(g[i:]) in vocab for i in range(2, len(g) - 1))


def measure(part):
    vocab = set(part["all"])
    by_length = {}
    for w in part["mid"]:
        by_length.setdefault(len(GLYPH.findall(w)), []).append(w)
    hit = {w: splittable(w, vocab) for w in vocab}
    title = sum(hit[w] for w in part["first"])
    pools = [by_length.get(len(GLYPH.findall(w))) for w in part["first"]]
    pools = [p for p in pools if p]
    rng = random.Random(1)
    shares = [sum(hit[rng.choice(p)] for p in pools) / len(pools) for _ in range(DRAWS)]
    share = title / len(part["first"])
    return {
        "words": len(part["first"]),
        "hits": title,
        "share": share,
        "matched": statistics.fmean(shares),
        "sd": statistics.stdev(shares),
        "beaten": sum(s < share for s in shares) / DRAWS,
        "unmatched": len(part["first"]) - len(pools),
    }


for braces in ("kept", "deleted"):
    for name, part in load(braces).items():
        print(braces, name, measure(part))

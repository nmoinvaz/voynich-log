"""T1513 recount of T247 under its conventions. Usage: t1513_recount.py DL TIMM OUTDIR"""
import csv, html, math, re, sys, unicodedata
from collections import Counter
from t1513_blind import huffman, pearson, ranks

DL, TIMM, OUT = sys.argv[1:4]
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

def voynich(keep_braces):
    out, lang = {"A": [], "B": []}, {}
    for raw in open(DL + "/ivtff/ZL3b-n.txt", encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t).replace(",", ".")
        out[lang[m[1]]] += [UNIT.findall(w) for w in t.split(".") if re.fullmatch("[a-z]+", w)]
    return {L: [tuple(w) for w in ws] for L, ws in out.items()}

def latin():
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>",
                          open(DL + "/bible/Latin.xml", encoding="utf-8").read(), re.S):
        cur = ""
        for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()) + " ":
            if unicodedata.category(ch)[0] in "LM":
                cur += ch
            elif cur:
                words.append(cur)
                cur = ""
        if len(words) >= 60000:
            return [tuple(w) for w in words[:60000]]

def measure(tokens):
    count = Counter(tokens)
    kept = [w for w, n in count.items() if n >= 3]
    have = set(kept)
    begins = sum(any(w[:i] in have for i in range(1, len(w))) for w in kept) / len(kept)
    heads = {w[:i] for w in kept for i in range(1, len(w))}
    prefix_of = sum(w in heads for w in kept) / len(kept)
    rho = pearson(ranks([len(w) for w in kept]), ranks([math.log(count[w]) for w in kept]))
    n = len(tokens)
    h = -sum(v / n * math.log2(v / n) for v in count.values())
    k = len({u for w in tokens for u in w})
    eff = h / (sum(map(len, tokens)) / n * math.log2(k))
    return {"tokens": n, "types": len(kept), "p1": 100 * begins, "p1_prefix_of": 100 * prefix_of,
            "rho": rho, "eff": eff, "alphabet": k}

bible = latin()
code = huffman(bible)
huff = [tuple(code[w]) for w in bible]
timm = [tuple(UNIT.findall("".join(UNIT.findall(w)))) for line in open(TIMM, encoding="utf-8")
        if not line.startswith("#") for w in line.split()]

runs = {}
for loader, keep in (("braces_deleted", False), ("braces_kept", True)):
    for L, ws in voynich(keep).items():
        n = len(ws)
        runs[loader, f"Huffman {L}"] = measure(huff[:n])
        runs[loader, f"Latin {L}"] = measure(bible[:n])
        runs[loader, f"Timm {L}"] = measure(timm[:n])
        runs[loader, f"Voynich {L}"] = measure(ws)

FIELDS = ["tokens", "types", "p1", "p1_prefix_of", "rho", "eff", "alphabet"]
FMT = {"tokens": "{}", "types": "{}", "alphabet": "{}", "p1": "{:.1f}", "p1_prefix_of": "{:.1f}",
       "rho": "{:.2f}", "eff": "{:.2f}"}
with open(OUT + "/values.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["loader", "text"] + FIELDS)
    for (loader, text), r in runs.items():
        w.writerow([loader, text] + [FMT[x].format(r[x]) for x in FIELDS])

# printed in results/t247.md: types, P1, rho, efficiency, alphabet
REPORT = {
    "Huffman A": (718, "0.0", "-0.61", "0.88", 20), "Latin A": (718, "46.7", "-0.37", "0.40", 23),
    "Naibbe A": (699, "27.9", "-0.18", "0.45", 23), "Timm A": (668, "72.0", "-0.25", "0.47", 24),
    "German A": (733, "34.5", "-0.15", "0.44", 23), "Voynich A": (606, "80.5", "-0.25", "0.48", 30),
    "Huffman B": (1296, "0.0", "-0.55", "0.91", 20), "Latin B": (1296, "50.8", "-0.39", "0.42", 23),
    "Naibbe B": (1521, "46.0", "-0.15", "0.46", 23), "Timm B": (668, "72.0", "-0.25", "0.47", 24),
    "German B": (1477, "46.5", "-0.15", "0.46", 23), "Voynich B": (1001, "90.3", "-0.22", "0.43", 30),
}
NAMES = ["types", "p1", "rho", "eff", "alphabet"]
rows = []

def check(name, target, own, deciding, committed=""):
    ok = "not recounted" if own == "" else ("yes" if target == own else "no")
    rows.append([name, target, own, committed, "exact at printed digits",
                 "yes" if deciding else "no", ok])

def own(text, field, loader="braces_kept"):
    return FMT[field].format(runs[loader, text][field])

for text, vals in REPORT.items():
    for field, target in zip(NAMES, vals):
        if ("braces_kept", text) in runs:
            check(f"t247.md {text} {field}", str(target), own(text, field), True,
                  own(text, field, "braces_deleted"))
        else:
            check(f"t247.md {text} {field}", str(target), "", False)

F245 = [("P1", "p1", {"Huffman": ("0.0",), "Latin": ("46.7", "50.8"), "Naibbe": ("27.9", "46.0"),
                      "Timm": ("72.0",), "German": ("34.5", "46.5"), "Voynich": ("80.5", "90.3")}),
        ("rho", "rho", {"Huffman": ("-0.61", "-0.55"), "Latin": ("-0.37", "-0.39"),
                        "Voynich": ("-0.25", "-0.22")}),
        ("efficiency", "eff", {"Huffman": ("0.88", "0.91"), "Voynich": ("0.48", "0.43")})]
for label, field, table in F245:
    for text, targets in table.items():
        for L, target in zip("AB", targets):
            name = f"F245 {label} {text} {L}"
            if text in ("Naibbe", "German"):
                check(name, target, "", False)
            else:
                check(name, target, own(f"{text} {L}", field), False,
                      own(f"{text} {L}", field, "braces_deleted"))

def call(loader, L, field="p1"):
    v, h = runs[loader, f"Voynich {L}"], runs[loader, f"Huffman {L}"]
    if v[field] <= h[field] + 5 and v["rho"] <= -0.5:
        return "Huffman-like"
    return "refuted" if v[field] >= 20 else "neither"

for L in "AB":
    check(f"call Voynich {L}", "refuted", call("braces_kept", L), True, call("braces_deleted", L))
    check(f"call Voynich {L} with P1 as the task row words it", "refuted",
          call("braces_kept", L, "p1_prefix_of"), False, call("braces_deleted", L, "p1_prefix_of"))

with open(OUT + "/checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "t247", "recount", "recount_braces_deleted", "tolerance", "deciding", "pass"])
    w.writerows(rows)
for flag in ("yes", "no"):
    sub = [r for r in rows if r[5] == flag and r[6] != "not recounted"]
    print(f"deciding={flag}: {sum(r[6] == 'yes' for r in sub)}/{len(sub)} pass")
print("deciding, braces deleted:",
      f"{sum(r[1] == r[3] for r in rows if r[5] == 'yes')}/{sum(r[5] == 'yes' for r in rows)} match")

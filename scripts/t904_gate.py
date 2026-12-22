"""Freeze label dependencies and test opaque units before any sensitivity score."""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t824_gate import require, table

ROOT = HERE.parent
R = ROOT/"results"
OUT = R/"t904"


def save(name, header, rows):
    data = table(header, rows)
    path = OUT/(name+".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay "+name)
    else:
        path.write_bytes(data)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


from collections import Counter, defaultdict
from itertools import count
import t898_gate as prior
from t866_inventory import links

# Private-use symbols are internal slot IDs. No guessed letter is inserted.
def encode(w, ids):
    if not re.fullmatch("[a-z?]+", w):
        return None
    return "".join(chr(0xE000+next(ids)) if c == "?" and "--mutate=drop" not in sys.argv
                   else ("" if c == "?" else c) for c in w)


def opaque(c):
    return len(c) == 1 and ord(c) >= 0xE000


def units(w):
    return re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]|[\ue000-\uf8ff]", w)


def fixture():
    ids = count()
    probes = ["?ch", "c?h", "a??", "ch?", "ok", "a@123;", "a'b", "ch?"]
    slots = [encode(w, ids) for w in probes]
    rows = [units(w) if w is not None else [] for w in slots]
    require(list(map(len, rows)) == [2,3,3,2,2,0,0,2], "placeholder length")
    require(rows[1][0] == "c" and rows[1][-1] == "h" and rows[0][-1] == "ch", "known ends")
    require(rows[3] != rows[7] and len(set(c for w in rows for c in w if opaque(c))) == 6, "identity")
    require(slots[4] == "ok", "unaffected")
    text = "ok,?y<->?a<~>od"
    def group(restore):
        words = ["".join(w) for w in prior.iv.tokens(text)[0]]
        if not restore and any("?" in w for w in words):
            return []
        return [units(encode(w, ids)) for w in words]
    restored = group(True)
    require(not group(False) and [r[-1] for r in restored] == list("kyad"), "restored slot")
    require(len(restored) == 4 and not any(w[0] == "o" for w in restored[1:3]), "no bridging")
    save("fixtures", "word length unknown_first unknown_last",
         [(w,len(u),int(bool(u) and opaque(u[0])),int(bool(u) and opaque(u[-1])))
          for w,u in zip(probes,rows)])


def baseline():
    data = prior.inputs()
    rows = []
    for name, wanted in zip(prior.FROZEN, [(1180,21),(1046,23)]):
        flags = [flag for _, lab, flag in prior.records(data, name) if lab]
        require((len(flags),sum(flags)) == wanted, "T898 "+name)
        rows.append((name,*wanted))
    save("gate", "reading eligible marked", rows)


DIRECT = {
    "200": "T193_200.t197 via T093 label_words. Lowercase only, initial o.",
    "201": "T193_200.t198 via T093 label_words. Lowercase only, recurrence.",
    "205": "T201_205.t203 via T093 label_words. Lowercase only, type suffixes.",
    "433": "T409.words excludes marked words before the two-glyph floor.",
    "488": "T432.rings deletes nonletters before counting, so a mark can vanish.",
    "609": "T527.clean drops a whole marked label.",
    "638": "T559 via T542 and T527.clean drops marked labels.",
    "696": "T623.measure via T385.labels requires plain words then outside recurrence.",
    "821": "T726.first_class requires a plain first word.",
    "947": "T861 via T542 and T527.clean keeps slots but suppresses touching edges.",
    "954": "T863.select requires every piece of a multiword label readable."
}
GROUPS = {
    "descriptive": "091 491 871",
    "control stop": "154 404 437 547 592 612 623 633 651 684 694 703 895 956",
    "decoding exclusion": "407 674 924",
    "frozen audit": "847 875 876 882 887 897 902 929 963 973 980",
    "panel import": "790 833 855 912",
    "other reading": "881 889",
    "already counts marks": "561 983",
    "geometry only": "584",
    "R/C only": "825 858"
}


def inventory():
    users, owners = links()
    scope = {"F"+k: label for label, keys in GROUPS.items() for k in keys.split()}
    direct = {"F"+k: v for k,v in DIRECT.items()}
    sources, plans, consumers = defaultdict(set), set(), defaultdict(set)
    pattern = re.compile(r"\blabels?\b|label_words|label_closers|10c\b|\bLz\b|ring_label|[?]L\\w", re.I)
    for p in sorted(HERE.glob("*.py")):
        if p.stem.startswith("t904_"):
            continue
        if not pattern.search(p.read_text()):
            continue
        for k in owners[p.stem]:
            sources[k].add(p.stem)
        for imp in users[p.stem]:
            if not imp.startswith("t904_"):
                for k in owners[imp]:
                    consumers[k].add(imp)
    for p in R.glob("t*/plan.md"):
        if pattern.search(p.read_text()):
            plans.add(p.parent.name.upper())
    records = []
    tasks = {r["id"]:r for r in read(ROOT/"tasks.csv")}
    for r in read(ROOT/"findings.csv"):
        k, t = r["id"], r["task_id"]
        if int(k[1:]) > 987:
            continue
        task = tasks[t]
        term = pattern.search(" ".join([r["finding"],r["caveats"],task["title"],task["rule"]]))
        status = "direct" if k in direct else scope.get(k, "no direct label decision")
        records.append((k,t,r["verdict"],status,direct.get(k,""),int(bool(term)),int(t in plans),
                        " ".join(sorted(sources[k])), " ".join(sorted(consumers[k]))))
    require(set(direct)|set(scope) <= {r[0] for r in records}, "crosswalk")
    save("coverage", "id task verdict scope filter ledger_hit plan_hit source_candidates import_candidates", records)
    print(len(records), Counter(r[3] for r in records))


if __name__ == "__main__":
    fixture()
    baseline()
    inventory()

"""Audit page-header coverage and tag switches, independent of study scores."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import re
import sys

args = sys.argv[:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t742_pairs as reader
import t663_lines as lengths
import t328_gap_junction as running
import t162_169 as earlier
from t383_hands2 import slots, CLASSES

ZL = ("1b", "1c", "1r", "2b", "3a", "3b")
legacy = ZL[:3]
RESULTS = Path(__file__).resolve().parents[1]/"results"
OUT = RESULTS/"t786"

def check(ok, message):
    if not ok:
        raise ValueError(message)


def save(name, columns, rows):
    with (OUT/name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def sources(dl):
    index = {}
    earlier = (RESULTS/"t748/sources.md").read_text()
    for code, day, file, url, sha in re.findall(
            r"^\| (\w+) \| ([\d-]+) \| \[([^]]+)\]\(([^)]+)\) \| " + chr(96) + r"([a-f0-9]+)", earlier, re.M):
        if code in ZL:
            index[code] = (dl/"t748_zl"/file, day, "2026-12-22", url, sha)
    current = (RESULTS/"t442/sources.md").read_text()
    for file, url, sha in re.findall(r"^\| (\w[^ ]+\.txt).*? \| (https://\S+) \| [\d,]+ \| ([a-f0-9]+) \|", current, re.M):
        key = "3b" if file == "ZL3b-n.txt" else file[:-4]
        path = dl/"ivtff"/file
        date = re.search(r"(?im)^# .*?version .+? of ([^\r\n]+)", path.read_text(errors="replace"))
        index[key] = (path, date[1] if date else "undated header", "2026-12-21", url, sha)
    files = set((dl/"t748_zl").glob("ZL*.txt")) | set((dl/"ivtff").glob("*.txt"))
    check(files == {v[0] for v in index.values()} and len(index) == 13, "source coverage")
    for name, (path, _, _, _, sha) in index.items():
        check(hashlib.sha256(path.read_bytes()).hexdigest() == sha, "checksum "+name)
    return {k: index[k] for k in (*ZL, "IT2a-n", "CD2a-n")}



def valid(key, value):
    if key == "H":
        return value in list("12345")
    if key == "L":
        return value in ("A", "B")
    return value not in (None, "", "0", "?", "@")


def headers(rows):
    pages = {}
    for s in rows:
        m = re.match(r"<(f\w+)>\s+<!(.*)>", s)
        if m:
            check(m[1] not in pages, "duplicate header")
            pages[m[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", m[2]))
    return pages


def state(key, ref, alt):
    a, b = ref.get(key), alt.get(key)
    if not valid(key, a):
        return "added" if valid(key, b) else "both missing"
    if not valid(key, b):
        return "missing"
    return "same" if a == b else "switch"


def audit(dl, fault):
    files = sources(dl)
    editions = {k: headers(f.read_text(errors="replace").splitlines()) for k, (f, *_) in files.items()}
    base = editions["3b"]
    allpages = sorted(set().union(*editions.values()))
    check(len(base) == 227 and "fRos" in base, "page coverage")
    cd = "CD2a-n"
    recs = reader.read_records(files[cd][0], "CD")
    cdpages = {r["page"] for r in recs}
    check(recs and all(r["lang"] == editions[cd][r["page"]].get("L") for r in recs), "T742 agreement")
    save("sources.csv", "edition file date acquired url sha256 headers P_locus_pages", [
        (code, f.name, *info, len(editions[code]), len(cdpages) if code == cd else "")
        for code, (f, *info) in files.items()])
    rows, counts, schema = [], defaultdict(Counter), []
    if fault == "schema":
        editions["1r"]["f1r"]["H"] = "5"
    for pg in allpages:
        ref = base.get(pg, {})
        for code, pages in editions.items():
            tags = pages.get(pg, {})
            row = [pg, code, int(pg in pages), int(pg in cdpages) if code == cd else ""]
            for k in "HLIQ":
                status = state(k, ref, tags) if code != cd or k == "L" else "out of scope"
                row += [ref.get(k, ""), tags.get(k, "") if status != "out of scope" else "", status]
                counts[code, k][status] += 1
            rows.append(row)
            if code in legacy:
                old = tags.get("H", "")
                current = ref.get("C", "")
                schema.append((pg, code, old, current, int(("" if old=="0" else old) == current)))
    check(all(v[-1] for v in schema), "legacy H vs C")
    save("pages.csv", "page edition header CD_P "+" ".join(f"ref_{k} raw_{k} status_{k}" for k in "HLIQ"), rows)
    save("schema.csv", "page edition old_H current_C agree", schema)
    save("tags.csv", "edition tag same switch missing added both_missing outside", [
        (code, key, *(d[s] for s in ("same", "switch", "missing", "added", "both missing", "out of scope")))
        for (code, key), d in counts.items()])
    per_page = []
    for pg in allpages:
        for k in "HLIQ":
            comp = [code for code in editions if code != cd or k == "L"]
            changes = [code for code in comp if state(k, base.get(pg, {}), editions[code].get(pg, {})) == "switch"]
            missing = [code for code in comp if not valid(k, editions[code].get(pg, {}).get(k))]
            values = {editions[code][pg][k] for code in comp if code not in missing}
            per_page.append((pg, k, base.get(pg, {}).get(k, ""), " ".join(changes), " ".join(missing),
                             "none assigned" if not values else "agree" if len(values) == 1 else "differ"))
    save("agreement.csv", "page tag reference switches missing assigned_values", per_page)
    return editions, files["3b"][0]


def frames(repo, dl, path):
    counts = defaultdict(Counter)
    lines = running.lines(path)
    running.vx.setup(repo, dl)
    for row in running.vx.lines():
        counts[row["page"]]["allP"] += len(row["words"])
    z, it = (earlier.raw_lines(path.with_name(f+"-n.txt")) for f in ("ZL3b", "IT2a"))
    for key, (pg, words) in z.items():
        n = sum(bool(w) for _, w, _ in words)
        counts[pg]["plain"] += n
        if key in it and n == sum(bool(w) for _, w, _ in it[key][1]):
            counts[pg]["aligned"] += n
    base = headers(path.read_text().splitlines())
    loops = slots([r for r in lines if r[0] == "B" and base[r[1]].get("H") == "2"], CLASSES["loop"])
    flags = defaultdict(set)
    for frame, mark, _ in loops:
        flags[frame].add(mark)
    for frame, _, pg in loops:
        if len(flags[frame]) > 1:
            counts[pg]["loops"] += 1
    check(sum(c["loops"] for c in counts.values()) == 3662, "T620 loop inventory")
    for raw in path.read_text().splitlines():
        m = re.match(r"<(f\w+)\.\d+,[@+*=~&]?(R|C|L)\w*>\s*(.*)", raw)
        if m and m[1] in base:
            s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", m[3].replace("<->", "."))
            s = re.sub(r"<[^>]*>|[{}]", "", s)
            counts[m[1]]["labels" if m[2] == "L" else "rings"] += sum(
                bool(re.fullmatch("[a-z]+", w)) for w in re.split(r"[.,]", s))
    contexts = {(base[p].get("H"), tuple(w[:-1])) for _, p, ws, g, _, _ in lines
                for j,w in enumerate(ws[:-1]) if len(w) >= 2 and not g[j+1]}
    last = None
    for lang, page, words, gaps, start, end in lines:
        c = counts[page]
        c["pages"] = 1
        c["lines"] += 1
        c["heads"] += int(start)
        c["later"] += int(not start and page == last)
        c["words"] += len(words)
        c["junctions"] += len(words)-1
        c["gaps"] += sum(gaps)
        c["stems"] += int(any(gaps))
        c["longwords"] += sum(len(w) >= 2 for w in words)
        c["matchedend"] += int(not end and len(words[-1]) >= 2
                               and (base[page].get("H"), tuple(words[-1][:-1])) in contexts)
        c["endforms"] += int(not end and len(words[-1]) >= 2)
        c["endtokens"] += sum(len(w) >= 2 for w in words)-int(end and len(words[-1]) >= 2)
        c["glyphs"] += sum(map(len, words))
        c["internal"] += sum(len(w)-1 for w in words)
        c["continuing"] += int(not end)
        c["longend"] += int(not end and len(words) >= 3)
        c["six"] += int(not start and len(words) >= 6)
        c["final"] += int(end)
        if page == last and not start:
            c["vertical"] += min(len(words), previous)
            c["restart"] += int(any(gaps) and prior)
        last, previous, prior = page, len(words), any(gaps)
    for name, groups in lengths.voynich(repo, dl):
        if not name.startswith("ZL3b"):
            break
        main, final, _ = lengths.collect(groups, False)
        for key, sample in (("main", main), ("terminal", final)):
            for r in sample:
                counts[r[0]][key] += 1
    for p, c in counts.items():
        c["cross"] = max(0, c["heads"]-1)
        c["allpages"] = 1
    return counts


def above(n, total):
    return n*20 > total


def measure(base, other, weights, axes):
    n = Counter()
    for p, count in weights.items():
        if not count:
            continue
        statuses = [state(k, base[p], other.get(p, {})) for k in axes]
        group = "changed" if "switch" in statuses else "known" if all(s=="same" for s in statuses) else "missing"
        n[group] += count
        n[group+"Pages"] += 1
    total = sum(n[k] for k in ("changed", "missing", "known"))
    pages = sum(n[k+"Pages"] for k in ("changed", "missing", "known"))
    return (pages, n["changedPages"], n["missingPages"], total, n["changed"], n["missing"],
            f'{n["changed"]/total:.6f}' if total else "",
            f'{n["changed"]/(total-n["missing"]):.6f}' if total > n["missing"] else "",
            "yes" if above(n["changed"], total) else "no" if total else "na")


def fixture(fault):
    lines = ["<f1r> <! $H=1 $L=A>", "<f1v> <! $H=2 $L=B>", "<f2r> <! $L=A $H=3>"]
    base = headers(lines)
    try:
        headers(lines+lines[:int(fault!="duplicate")])
    except ValueError:
        pass
    else:
        raise ValueError("duplicate check")
    other = headers(["<f1r> <! $H=5 $L=B>", "<f1v> <! $H=@ $L=B>", "<f2r> <! $H=3 $L=A>"])
    vals = measure(base, other, dict(f1r=2 if fault == "weight" else 1, f1v=3, f2r=16), "HL")
    check(vals[:6] == (3, 1, 1, 20, 1, 3) and vals[-1] == "no" and above(1, 19), "weighted threshold")
    check(state("H", base["f1v"], other["f1v"]) == "missing", "missing hand")


def prepare(repo, dl, fault):
    fixture(fault)
    editions, path = audit(dl, fault)
    base = editions["3b"]
    inputs = frames(repo, dl, path)
    totals = defaultdict(Counter)
    for p, counts in inputs.items():
        totals[base[p]["H"]].update(counts)
    for h, n in zip("1235", [1250, 1063, 888, 78]):
        check(totals[h]["later"] == n, "T668/T685 hand "+h)
    for h, lang, words, pairs in (("1","A",10447,8970), ("2","B",10773,9546), ("3","A",747,667),
                                  ("3","B",10893,9793), ("5","B",871,777)):
        group = [c for p,c in inputs.items() if base[p].get("H")==h and base[p].get("L")==lang]
        check([sum(c[k] for c in group) for k in ("words","junctions")] == [words, pairs], "T689/T718")
    for h, n, m in zip("1235", [893,830,631,39], [9956,10501,11322,852]):
        check(totals[h]["matchedend"] == n, "T678 eligible endings "+h)
        check(totals[h]["longwords"] == m, "T720 eligible words "+h)
    check(sum(c["restart"] for c in inputs.values()) == 452, "T736")
    check(sum(c["lines"] for c in inputs.values()) == 4023, "T328 lines")
    kinds = sorted(set().union(*inputs.values()))
    save("weights.csv", "page H L I Q "+" ".join(kinds),
         [(p, *(base[p].get(k, "") for k in "HLIQ"), *(counts[k] for k in kinds)) for p, counts in inputs.items()])
    return editions, inputs


if __name__ == "__main__":
    prepare(Path(args[1]), Path(args[4]), args[5] if len(args) > 5 else "")

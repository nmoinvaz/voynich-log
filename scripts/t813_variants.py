"""Run the archived phrase phases on transient copies with alternative readings."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t790_phrase as old

SOURCE = HERE / "t790_phrase.py"
ROOT = HERE.parent / "results"
ORIG, OUT = ROOT / "t790", ROOT / "t813"
P = re.compile(r"<(f[0-9a-z]+)\.(\d+),([@+*=~&]?P\w?)>\s*(.*)")
LOCUS = re.compile(r"<f\w+\.\d+,[^>]+>")
GROUP = re.compile(r"\[([^][]*)\]")
FILES = sorted(f.name for f in ORIG.glob("*.json"))
FROZEN = {
    "ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def replace(line, branch):
    return GROUP.sub(lambda m: m[1].split(":")[branch] if ":" in m[1] else m[1], line)


def runs(text, barrier):
    text = replace(text, 0).replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text).replace("{", "").replace("}", "")
    result = [[]]
    for w in re.split("[.,]", text):
        if re.fullmatch("[a-z]+", w):
            result[-1].append(w)
        elif w and result[-1] and (barrier == "all" or "?" in w):
            result.append([])
    return [words for words in result if words]


def transform(blob, second, barrier):
    if not (second or barrier):
        return blob, 0
    output, edits = [], 0
    seq = 0
    for line in blob.decode().splitlines(keepends=True):
        if second and LOCUS.match(line):
            edits += sum(":" in m[1] for m in GROUP.finditer(line))
            line = replace(line, 1)
        m = P.match(line.rstrip("\r\n"))
        if barrier and m:
            for group in runs(m[4], barrier):
                seq += 1
                output.append(f"<{m[1]}.{seq},{m[3]}> " + ".".join(group) + "\n")
        else:
            output.append(line)
    return "".join(output).encode(), edits


def fixture(mutate):
    text = "a,?b.a<->b.?.?.c.@123;.d.e'.{sh}.?"
    check(runs(text, "question") == [["a"], ["a", "b"], ["c", "d", "sh"]], "question split")
    check(runs(text, "all") == [["a"], ["a", "b"], ["c"], ["d"], ["sh"]], "all split")
    blob = b"# [a:b]\n<f1r.1,@P0> ?.[a:b:c].[?:d].x.[z:?].q.?\n"
    data, n = transform(blob, True, "question")
    check(n == 3 and data == b"# [a:b]\n<f1r.1,@P0> b.d.x\n<f1r.2,@P0> q\n", "branch before barrier")
    check(runs("a.?.b.c", "question") == ([["a","b","c"]] if mutate else [["a"],["b","c"]]),
          "blocked window")
    check(len(FILES) == 21 and digest(SOURCE.read_bytes()) ==
          "98dc2c4ea1fe8e0e4f8597f09d869ed12eff95a7b6e7fd8ece5c8c607ba352f8", "frozen T790")


def compare(path, expected, names):
    for name in names:
        check((path/name).read_bytes() == (expected/name).read_bytes(), f"{path.name} mismatch {name}")
    print(path.name, "identical files", len(names), flush=True)


def call(src, dl, dest, phase, *reading):
    original = sys.argv
    try:
        sys.argv = [str(SOURCE), str(src), str(dl), str(dest), phase, *reading]
        try:
            runpy.run_path(str(SOURCE), run_name="__main__")
        except SystemExit as e:
            if e.code not in (None, 0):
                raise
    finally:
        sys.argv = original


def inputs(dl, src, variant):
    manifest = io.StringIO()
    table = csv.writer(manifest, lineterminator="\n")
    table.writerow(["file","source_sha256","input_sha256","groups","mode"])
    for rd, name in old.FILE.items():
        path = dl/"ivtff"/name
        blob = path.read_bytes()
        check(digest(blob) == FROZEN[rd], "source "+rd)
        second = rd == "ZL3b" and variant in ("V1","V4")
        barrier = {"V2":"question", "V3":"all", "V4":"question"}.get(variant)
        data, edits = transform(blob, second, barrier)
        check(edits == (817 if second else 0), "group count")
        (src/name).write_bytes(data)
        table.writerow([name,digest(blob),digest(data),edits,barrier or "drop"])
        if barrier:
            verify_windows(blob, src, name, variant, rd, second)
    for name in ("bible/Latin.xml","pliny/phi0978.phi001.perseus-lat2.xml"):
        sha = digest((dl/name).read_bytes())
        table.writerow([name,sha,sha,0,"control"])
    return manifest.getvalue().encode()


def verify_windows(blob, src, name, variant, rd, second):
    # Rebuild ordered windows by testing the span between retained endpoint indices.
    base = src/("unblocked-"+name)
    base.write_bytes(transform(blob,second,None)[0])
    raw = old.load(base)
    split = old.load(src/name)
    def flat(rows):
        return [(p,l,[w for line in lines for w in line]) for p,l,lines in rows]
    check(flat(raw)==flat(split), "barrier changed eligibility, order or words")
    expected = {p:[] for p,_,_ in raw}
    for line in base.read_text().splitlines():
        m = P.match(line)
        if not m or m[1] not in expected:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]",r"\1",m[4]).replace("<->",".")
        slots = re.split("[.,]",re.sub(r"<[^>]*>","",text).replace("{","").replace("}",""))
        good = [i for i,w in enumerate(slots) if re.fullmatch("[a-z]+",w)]
        for a,b,c in zip(good,good[1:],good[2:]):
            if not any(j!=b and slots[j] and (variant=="V3" or "?" in slots[j]) for j in range(a+1,c)):
                expected[m[1]].append((slots[a],slots[b],slots[c]))
    for p,lg,lines in split:
        check(expected[p]==old.grams(old.stream(lines)), "window mismatch "+p)
    # T809 bd910bfd, units.csv, plain phrase triple rows, unknown_kept and all_kept.
    targets = {"ZL3b":{"V2":(8042,9408),"V3":(7960,9357)},
               "IT2a":{"V2":(7923,9355),"V3":(7923,9355),"V4":(7923,9355)}}
    if variant in targets[rd]:
        actual = tuple(old.counts(split)[lg]["slots"] for lg in "AB")
        check(actual==targets[rd][variant], "T809 "+str(actual))


def prepare(dest, manifest):
    dest.mkdir(exist_ok=True)
    for name in ("plan.md","plan.sha256"):
        (dest/name).write_bytes((ORIG/name).read_bytes())
    (dest/"inputs.csv").write_bytes(manifest)


def execute(dl, variant, phase):
    target = OUT/variant
    if variant != "V0":
        compare(OUT/"V0", ORIG, FILES)
    with TemporaryDirectory(dir=OUT) as folder:
        src = Path(folder)
        dest = src/"repeat" if phase=="verify" else target
        manifest = inputs(dl, src, variant)
        if phase in ("gate","verify"):
            prepare(dest,manifest)
            call(src,dl,dest,"selftest")
            for task in ("gate","control"):
                for rd in old.READINGS:
                    call(src,dl,dest,task,rd)
            if variant=="V0":
                compare(dest,ORIG,[n for n in FILES if n!="score.json"])
        if phase in ("score","verify"):
            check((dest/"inputs.csv").read_bytes()==manifest, "input drift")
            call(src,dl,dest,"score")
            if variant=="V0":
                compare(dest,ORIG,FILES)
            for other in (["V0"] if variant=="V1" else ["V2"] if variant in ("V3","V4") else []):
                compare(dest,OUT/other,[n for n in FILES if "IT2a" in n])
                def it(directory):
                    return json.loads((directory/"score.json").read_text())["cells"]["IT2a"]
                check(it(dest)==it(OUT/other),"IT2a score identity")
            if phase=="verify":
                compare(dest,target,FILES+["inputs.csv","plan.md","plan.sha256"])


if __name__ == "__main__":
    dl, phase = Path(sys.argv[1]).resolve(), sys.argv[2]
    fixture(phase=="--mutate=gap")
    check(phase in ("gate","score","verify"),"phase")
    for v in sys.argv[3:]:
        check(v in ("V0","V1","V2","V3","V4"),"variant")
        execute(dl,v,phase)

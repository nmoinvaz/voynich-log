"""Recover T790 occurrence keys and validate the matcher before comparing readings."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t790_phrase as phrase
import t798_controls as spans

ROOT = HERE.parent/"results"
OUT = ROOT/"t824"
V0 = ROOT/"t813/V0"
P = re.compile(r"<(f[0-9a-z]+)\.(\d+),[@+*=~&]?P\w?>\s*(.*)")
WORD = re.compile("[a-z]+")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    return buf.getvalue().encode()


def read_json(path):
    return json.loads(path.read_text())


@dataclass
class Sample:
    pages: set
    lines: dict
    windows: Counter
    coordinates: Counter


def offsets(text):
    native = spans.line(text).stream
    tokens = spans.iv.tokens(text)[0]
    pos, intervals = 0, set()
    for token in tokens:
        intervals.add((pos, pos+len(token)))
        pos += len(token)
    body = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    body = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", body))
    words, bounds, glyphs = [], [], []
    for w in re.split("[.,]", body):
        start = len(glyphs)
        glyphs.extend(spans.iv.UNIT.findall(re.sub(r"\s","",w)))
        interval = start, len(glyphs)
        if WORD.fullmatch(w):
            words.append(w)
            bounds.append(interval if interval in intervals else None)
    require(tuple(glyphs)==native, "native offset reconstruction")
    return native, words, bounds


def load(path):
    pages = phrase.load(path)
    by_page = defaultdict(list)
    lines = {}
    for raw in path.read_text().splitlines():
        m = P.match(raw)
        if m:
            pg, num = m[1], int(m[2])
            require((pg,num) not in lines, "duplicate locus")
            lines[pg,num] = offsets(m[3])
            if lines[pg,num][1]:
                by_page[pg].append(lines[pg,num][1])
    require(all(by_page[p]==seq for p,_,seq in pages), "T790 selected words and lines")
    return pages, lines


def collect(dataset, cell):
    pages, lines = dataset
    selected = {p for p,_,_ in phrase.cell(pages,cell)}
    windows, coordinates = Counter(), Counter()
    for (pg,n),(_,words,bounds) in lines.items():
        if pg not in selected:
            continue
        for j in range(len(words)-2):
            triple = tuple(words[j:j+3])
            coord = tuple(bounds[j:j+3])
            windows[pg,n,triple] += 1
            if None not in coord:
                coordinates[pg,n,triple,coord] += 1
    return Sample(selected,lines,windows,coordinates)


def repeated(windows):
    pages = defaultdict(set)
    for key in windows:
        pages[key[2]].add(key[0])
    return Counter({key:n for key,n in windows.items() if len(pages[key[2]])>1})


def strings(windows):
    tally = Counter()
    for key,n in windows.items():
        tally[key[2]] += n
    return tally


def compare(a,b,broken=False):
    ra,rb = repeated(a.windows),repeated(b.windows)
    shared = strings(ra) & strings(rb)
    focal = ra & rb
    matches = focal if broken else repeated(focal)
    require(broken or matches==repeated(a.windows & b.windows),"order of intersection")
    common = {k for k in a.lines.keys() & b.lines.keys()
              if k[0] in a.pages & b.pages and a.lines[k][0]==b.lines[k][0]}
    strict = Counter({k:n for k,n in (a.coordinates & b.coordinates).items() if k[:2] in common})
    precise = repeated(strict)
    collapsed = Counter()
    for k,n in precise.items():
        collapsed[k[:3]] += n
    require(not (collapsed-matches),"strict subset")
    return shared,focal,matches,common,precise


def verdict(n,a,b):
    require(a>0 and b>0,"empty denominator")
    return ("refuted","mixed","supported")[int(2*n>a)+int(2*n>b)]


def synthetic(path,pages):
    # Keep every fixture page eligible without adding a cross-page triple.
    rows = []
    for pg,entries in sorted(pages.items()):
        filler = ".".join((chr(105+pg)*i) for i in range(1,42))
        rows.extend([f"<f{pg}r> <! $L=B $Q=A>",f"<f{pg}r.99,+P0> {filler}"])
        for locus,words in entries:
            rows.append(f"<f{pg}r.{locus},+P0> {words}")
    path.write_text("\n".join(rows)+"\n")
    return collect(load(path),"B")


def fixtures(mutate=False):
    s = "ab.c.d"
    one = [(1,s)]
    base = {1:one,2:one}
    twice = {1:[(1,s+"."+s)],2:one}
    tests = [
        ("same pair",base,base,(2,2,2,2,2,2)),
        ("relocated partner",base,{1:one,2:[(1,"e.f.g"),(2,s)]},(2,2,2,1,0,0)),
        ("duplicate copies",twice,base,(3,2,2,2,2,0)),
        ("equal stream duplicate",twice,{1:[(1,s+".a.bc.d")],2:one},(3,2,2,2,2,2)),
        ("multiple partners",{**base,3:one},{**base,3:one},(3,3,3,3,3,3)),
        ("word division",base,{1:one,2:[(1,"a.bc.d")]},(2,0,0,0,0,0)),
        ("missing line",base,{1:one,2:[]},(2,0,0,0,0,0)),
        ("different offset",{1:[(1,s+".abcd")],2:one},{1:[(1,"abcd."+s)],2:one},(2,2,2,2,2,0)),
        ("shifted index",{1:[(1,"eg."+s)],2:one},{1:[(1,"e.g."+s)],2:one},(2,2,2,2,2,2)),
        ("different stream",{1:[(1,s+".e")],2:one},{1:[(1,s+".f")],2:one},(2,2,2,2,2,0)),
        ("same page only",{1:one,2:one,3:[(1,"e.f.g")]},
         {1:one,2:[(1,"a.bc.d")],3:one},(2,2,2,1,0,0)),
    ]
    rows = []
    with TemporaryDirectory() as folder:
        for name,left,right,expected in tests:
            a,b = synthetic(Path(folder)/"a",left),synthetic(Path(folder)/"b",right)
            shared,focal,matches,_,strict = compare(a,b,mutate)
            actual = tuple(sum(x.values()) for x in (repeated(a.windows),repeated(b.windows),
                                                        shared,focal,matches,strict))
            require(actual==expected,f"{name} expected {expected} got {actual}")
            rows.append([name,*actual])
    require(verdict(2,4,4)=="refuted" and verdict(2,4,3)=="mixed" and
            verdict(2,3,3)=="supported","strict majority")
    require(offsets("@123;.?.[ab:cc].{ch}.e")[2]==[(2,4),(4,6),(6,7)],"atomic code")
    require(offsets("a<~>b.c.d")[2][0] is None,"joined native slots")
    return table("fixture left_X right_X shared_string focal shared_partner exact_span",rows)


def gate(dl):
    with (V0/"inputs.csv").open() as handle:
        hashes = {r["file"]:r["input_sha256"] for r in csv.DictReader(handle)}
    scores = read_json(V0/"score.json")["cells"]
    distinct = read_json(ROOT/"t805/score.json")["readings"]
    saved,rows = {},[]
    for rd,name in phrase.FILE.items():
        path = dl/"ivtff"/name
        sha = sha256(path.read_bytes()).hexdigest()
        require(sha==hashes[name],"V0 digest "+rd)
        dataset = load(path)
        counts = phrase.counts(dataset[0])
        require(counts==read_json(V0/f"counts_{rd}.json"),"original layout")
        for cell in phrase.CELLS:
            sample = collect(dataset,cell)
            words = sum(len(ws) for (pg,_),(_,ws,_) in sample.lines.items() if pg in sample.pages)
            got = dict(pages=len(sample.pages),words=words,slots=sum(sample.windows.values()))
            require(got==counts[cell],f"layout {rd} {cell}")
            reps = repeated(sample.windows)
            x,d = sum(reps.values()),len(strings(reps))
            require(x==scores[rd][cell]["X"],f"X {rd} {cell}")
            if cell=="B":
                require(d==distinct[rd]["R"]["D"],"T805 distinct "+rd)
            self_x = sum(compare(sample,sample)[2].values())
            require(self_x==x,"self match "+rd)
            rows.append([rd,cell,*got.values(),x,d,self_x,sha])
            saved[rd,cell] = sample
    return saved,table("reading cell pages words slots X distinct self_X sha256",rows)


if __name__=="__main__":
    if "--mutate=focal" in sys.argv:
        fixtures(True)
        raise RuntimeError("broken matcher accepted")
    checks = fixtures()
    try:
        fixtures(True)
    except ValueError as err:
        require(str(err).startswith("relocated partner expected"),"wrong failure")
    else:
        raise RuntimeError("broken matcher accepted")
    samples,anchors = gate(Path(sys.argv[1]))
    (OUT/"fixtures.csv").write_bytes(checks)
    (OUT/"gate.csv").write_bytes(anchors)
    print("Synthetic cases passed and the focal-only mutation failed as expected.")
    print(anchors.decode(),end="")

"""Regenerate frozen layouts and sample unedited T790 null batches."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ARCHIVE = ROOT if (HERE/"t813_variants.py").exists() else ROOT.parent.parent/"voynich-log"
sys.path[:0] = [str(HERE),str(ARCHIVE/"scripts")]
import t790_phrase as t
import t813_variants as v

OUT = ROOT/"results/t1241/replay"
VARS = ("V0","V1","V2","V3","V4")
K = 25


def require(ok, why):
    if not ok:
        raise ValueError(why)


def seeds():
    rng = Random(816)
    values = []
    while len(values) < K+2:
        s = rng.getrandbits(64)
        if s not in (790,816000) and s not in values:
            values.append(s)
    return values


def data(path):
    return json.loads(path.read_text())


def write(path, value):
    path.write_text(json.dumps(value, separators=(",",":"))+"\n")


def stream_digest(streams):
    return v.digest(json.dumps(streams, separators=(",",":")).encode())


def trial(draws, streams, seed):
    rng = Random(seed)
    out = []
    for _ in range(draws // t.NRUN):
        out.extend(t.bases(streams,rng)[0])
    require(len(out)==draws,"incomplete batch")
    return out


def fixture(fault):
    v.fixture(False)
    require(v.digest(Path(v.__file__).read_bytes()) ==
            "ce4bdff417634ab038459c7fa7e7642cb22fcce8435f0d77ec8930a09fbaf2e6","wrapper digest")
    require(Path(t.__file__).read_bytes()==v.SOURCE.read_bytes(),"same null")
    require(len(set(seeds()))==K+2 and K==int((OUT/"pilot.txt").read_text().split()[-1]),"K and seeds")
    require(t.NRUN==20 and t.SEED==790,"original settings")
    require(t.pct95(range(21))==19 and not t.above(19,19)
            and t.above(20,19),"strict comparison")
    streams = [["a","b","a","b","c"],["a","b","c","a","x"]]
    sample = trial(40,streams,816000)
    rng = Random(816000)
    expected = [t.stat([t.euler(s,rng) for s in streams])[0] for i in range(40)]
    require(sample==(expected[:-1] if fault else expected),"continuous RNG")


def baseline(dl, src):
    target = src/"baseline"
    v.prepare(target, v.inputs(dl,src,"V0"))
    v.call(src,dl,target,"selftest")
    for phase in ("gate","control"):
        for rd in t.READINGS:
            v.call(src,dl,target,phase,rd)
    v.call(src,dl,target,"score")
    v.compare(target,v.ORIG,v.FILES)
    for rd in t.READINGS:
        pages = t.load(src/t.FILE[rd])
        for c in t.CELLS:
            streams = [t.stream(ls) for p,l,ls in t.cell(pages,c)]
            draws = trial(20,streams,790)
            saved = data(target/f"gate_{rd}_{c}.json")
            require(draws==saved["neg"] and t.pct95(draws)==saved["bar"],"seed 790 replay")
    return {name:v.digest((target/name).read_bytes()) for name in sorted(v.FILES)}


def layouts(dl,src):
    cells, unique, names = [],{},{}
    for variant in VARS:
        saved = v.OUT/variant
        manifest = v.inputs(dl,src,variant)
        require(manifest==(saved/"inputs.csv").read_bytes(), "manifest "+variant)
        for rd in t.READINGS:
            pages = t.load(src/t.FILE[rd])
            require(t.counts(pages)==data(saved/f"counts_{rd}.json"),"counts")
            for c in t.CELLS:
                streams = [t.stream(ls) for p,l,ls in t.cell(pages,c)]
                key = stream_digest(streams)
                name = names.setdefault(key, "_".join((variant,rd,c)))
                require(unique.setdefault(name,streams)==streams,"identity")
                x = data(saved/"score.json")["cells"][rd][c]["X"]
                require(x==t.stat(streams)[0],"observed count")
                cells.append([variant,rd,c,x,key,name])
    require(len(cells)==30,"layout coverage")
    return cells,unique


def sample(name,streams,verify):
    base = OUT/"draws"
    base.mkdir(exist_ok=True)
    path = base/(name+".json")
    vec = seeds()
    result = dict(stream=stream_digest(streams),
                  batches=[trial(20,streams,s) for s in vec[:K]],
                  long=trial(1000,streams,vec[K]))
    if verify:
        require(path.read_bytes()==(json.dumps(result,separators=(",",":"))+"\n").encode(),
                "draw mismatch "+name)
    else:
        write(path,result)
    print(name, "verified" if verify else "recorded",flush=True)


def main(dl,action,part):
    fixture(action=="--mutate=rng")
    with TemporaryDirectory(dir=OUT) as folder:
        src = Path(folder)
        if action=="check":
            reference = baseline(dl,src)
            cells,streams = layouts(dl,src)
            write(OUT/"frozen.json",dict(original=reference,seeds=seeds(),cells=cells))
            print("Distinct layouts",len(streams))
            return
        require(action in ("sample","verify") and part in ("pooled","split","all"),"command")
        reference = data(OUT/"frozen.json")
        cells,streams = layouts(dl,src)
        require(reference["cells"]==cells and reference["seeds"]==seeds(),"frozen layouts")
        for name,series in streams.items():
            if part=="all" or name.endswith("_pooled")== (part=="pooled"):
                sample(name,series,action=="verify")


if __name__=="__main__":
    main(Path(sys.argv[1]).resolve(),sys.argv[2],sys.argv[3] if len(sys.argv)>3 else "all")

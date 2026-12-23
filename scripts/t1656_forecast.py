"""Forecast interval coverage using only type frequencies and masked boundary counts."""
import csv
import hashlib
import random
import re
import struct
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1656_twins import save, t1600

DRAWS = 1000
COPIES = 1000
EXTRA = .10


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def layout(text,pairs):
    lookup = {p[s]:(i,int(s=="sh")) for i,p in enumerate(pairs) for s in ("ch","sh")}
    language = "-"
    eligible = interior = marks = 0
    lines = []
    for raw in text.splitlines():
        h = t1600.HEADER.match(raw)
        if h:
            m = re.search(r"\$L=(\w+)",h[2])
            language = m[1] if m else "-"
            continue
        m = t1600.LOCUS.match(raw)
        if not m or m[3] not in ("@","+") or not m[4].startswith("P"):
            continue
        tokens,seps,_,_ = t1600.iv.tokens(m[5])
        # Collapse words to a readability mask and twin membership before pairing boundaries.
        kept,labels = [],[]
        for units in tokens:
            w = "".join(units).replace("'","")
            kept.append("?" not in w and "!" not in w)
            labels.append(lookup.get(w))
        del tokens
        if sum(kept)<4:
            continue
        eligible += 1
        interior += sum(kept)-2
        slots = []
        for j,sep in enumerate(seps):
            if j==0 or sep not in (".",",") or not (kept[j-1] and kept[j]):
                continue
            marks += sep==","
            if labels[j-1] is not None:
                slots.append((*labels[j-1],int(sep==",")))
        if slots:
            lines.append((language,slots))
    return lines,eligible,interior,marks


def weights(n,draws):
    # Each line contributes one independent four-byte lane per resample.
    rng = random.Random(1656)
    packed = [bytearray(4*draws) for _ in range(n)]
    for d in range(draws):
        counts = Counter(rng.choices(range(n),k=n))
        for i,m in counts.items():
            struct.pack_into("<I",packed[i],4*d,m)
    return [int.from_bytes(p,"little") for p in packed]


def contrast(counts):
    a,b,c,d,x,y,z,w = counts
    if min(a,b,c,d)==0:
        return None
    return (w/d-z/c)-(y/b-x/a)


def interval(obs,weights,draws):
    # Dot ch, dot sh, comma ch, comma sh, then the same four synthetic successes.
    sums = [0]*8
    for i,sh,comma,q in obs:
        cell = 2*comma+sh
        sums[cell] += weights[i]
        if q:
            sums[4+cell] += weights[i]
    columns = [struct.unpack(f"<{draws}I",s.to_bytes(4*draws,"little")) for s in sums]
    values = []
    for row in zip(*columns):
        v = contrast(row)
        if v is None:
            return None
        values.append(v)
    values.sort()
    return values[draws//40-1],values[-draws//40]


def forecast(lines,p,out):
    n = len(lines)
    assert n and n*max(len(s) for _,s in lines)<2**32
    groups = defaultdict(list)
    slots = []
    for i,(_,line) in enumerate(lines):
        for t,sh,comma in line:
            groups[t].append(len(slots))
            slots.append((i,sh,comma))
    weights_by_line = weights(n,DRAWS)
    report = [("copy","synthetic_low","synthetic_high","excludes_zero","status")]
    for k in range(COPIES):
        rng = random.Random(f"1656:forecast:{k}")
        obs = [[i,sh,comma,int(rng.random()<p)] for i,sh,comma in slots]
        for t in sorted(groups):
            js = groups[t]
            labels = [obs[j][1] for j in js]
            rng.shuffle(labels)
            for j,sh in zip(js,labels):
                obs[j][1] = sh
        exposed = [r for r in obs if r[1] and r[2]]
        zeros = [r for r in exposed if not r[3]]
        need = EXTRA*len(exposed)
        if not zeros or len(zeros)<need:
            report.append((k,"","",0,"capacity"))
            continue
        for r in zeros:
            r[3] = int(rng.random()<need/len(zeros))
        bounds = interval(obs,weights_by_line,DRAWS)
        if bounds is None:
            report.append((k,"","",0,"empty"))
        else:
            lo,hi = bounds
            report.append((k,lo,hi,int(lo>0 or hi<0),"ok"))
    save(out/"synthetic.csv",report)
    return sum(r[3] for r in report[1:])


def run(data,out):
    totals = [("reading","language","lines","dot_ch","dot_sh","comma_ch","comma_sh")]
    groups = [("reading","language","ch","sh","dot_ch","dot_sh","comma_ch","comma_sh")]
    power = [("reading","baseline","copies","draws","effect","recovered","power","bar","pass")]
    for r in read(out/"types.csv"):
        name = r["reading"]
        raw = (data/"ivtff"/(name+"-n.txt")).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r["sha256"]
        pairs = [p for p in read(out/"twins.csv") if p["reading"]==name]
        lines,n,m,marks = layout(raw.decode("utf8"),pairs)
        assert (n,m)==(int(r["lines"]),int(r["interior"]))
        print(name,"eligible lines with words",n,"readable comma boundaries",marks,flush=True)
        for lang in ("all","A","B","other"):
            rows = [slots for language,slots in lines if lang=="all" or
                    (language if language in ("A","B") else "other")==lang]
            cells = Counter((t,2*sep+sh) for line in rows for t,sh,sep in line)
            total = [sum(cells[t,j] for t in range(len(pairs))) for j in range(4)]
            totals.append((name,lang,len(rows),*total))
            for t,pair in enumerate(pairs):
                groups.append((name,lang,pair["ch"],pair["sh"],*(cells[t,j] for j in range(4))))
            print(totals[-1],flush=True)
        if name=="ZL3b":
            p = int(r["q_initial_interior"])/m
            recovered = forecast(lines,p,out) if marks else 0
            power.append((name,p,COPIES,DRAWS,EXTRA,recovered,recovered/COPIES,.95,
                          int(recovered/COPIES>=.95)))
            print(power[-1],flush=True)
    save(out/"counts.csv",totals)
    save(out/"by_twin.csv",groups)
    save(out/"forecast.csv",power)


def toy(mutate):
    text = "<f1r> <! $L=A>\n<f1r.1,@P0> <%>ch,a.sh<->x.ch.?.sh,b.c.ch<$>"
    rows,n,m,marks = layout(text,[{"ch":"ch","sh":"sh"}])
    assert rows==[("A",[(0,0,1),(0,1,1)])] and marks==2
    assert contrast([10,10,10,10,2,4,3,7])==(.3 if mutate else (7/10-3/10)-(4/10-2/10))
    obs = [(i,j%2,j//2,int(j==3 and i%2==0)) for i in range(5) for j in range(4)]
    rng = random.Random(1656)
    direct = sorted(sum(i%2==0 for i in rng.choices(range(5),k=5))/5 for _ in range(1000))
    assert interval(obs,weights(5,1000),1000)==(direct[24],direct[-25])


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        toy(sys.argv[1]=="--mutate")
    else:
        start = time.monotonic()
        run(Path(sys.argv[1]),Path(sys.argv[2]))
        print("elapsed seconds",time.monotonic()-start)

"""Freeze T652 candidates and record the retained slot on each physical line."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t663_lines as lines
from t652_verify import records
from t652_sources import old, ROOT, marked, panel

OUT = HERE.parent / "results/t929"
DL = Path(sys.argv[4])


def require(test, message):
    if not test:
        raise ValueError(message)


def save(name, header, rows):
    text = StringIO()
    w = csv.writer(text, lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    path = OUT / (name+".csv")
    data = text.getvalue().encode()
    if "--verify" in sys.argv:
        require(data==path.read_bytes(), "replay "+name)
    else:
        path.write_bytes(data)


class Trace(Counter):
    """Attach the producer's emitted reason and disposition to the current line."""
    def __init__(self):
        self.log = []
        super().__init__()

    def __setitem__(self, field, value):
        if field=="lines":
            self.log.append(["keep",None])
        elif field in ("marked","joined","rare"):
            require(self.log[-1][0]=="keep","duplicate reason")
            self.log[-1][0] = field
        else:
            require(field in ("first","later","empty") and self.log[-1][1] is None,"disposition")
            self.log[-1][1] = field
        super().__setitem__(field,value)


def stream(block, vocab):
    events = Trace()
    actual = list(marked(block,events) if vocab is None else old.clean(block,vocab,events))
    require(len(events.log)==len(block),"physical rows")
    rows, rebuilt = [], []
    for i,(line,(reason,disposition)) in enumerate(zip(block,events.log,strict=True)):
        s,words = line[:2]
        start = i==0 or s.startswith(("¶","⁋"))
        require(words,"empty physical line")
        rest = words[int(reason!="keep"):]
        state = ("first" if start else "later") if rest else "empty"
        require(disposition==state, "retained role")
        if rest:
            rebuilt.append((start,[w[0] for w in rest]))
        rows.append((start,0 if not rest else 1+len(words)-len(rest),reason))
    require(rebuilt==actual, "retained tokens")
    return rows,actual


def vocabulary(blocks):
    return Counter(w for block in blocks for _,words in block for w in words[1:-1])


def fixture():
    block = [("x ab",["x","ab"]),("cd cat",["cd","cat"])]
    local = Counter(cd=1)
    shared = local + Counter(abcd=2)
    if "--mutate=join" in sys.argv:
        del shared["abcd"]
    tests = [
        ("external join",block,local,shared,(False,1,"keep"),(False,2,"joined")),
        ("external rescue",block,Counter(),local,(False,2,"rare"),(False,1,"keep")),
        ("single loss",[block[0],("cd",["cd"])],local,Counter(),(False,1,"keep"),(False,0,"rare")),
        ("marked",[("ab-",["ab"]),block[1]],Counter(),shared,(False,2,"marked"),(False,2,"marked")),
        ("pilcrow",[block[0],("¶ cd",["cd"])],Counter(),shared,(True,1,"keep"),(True,1,"keep")),
        ("explicit",[("a",["a"],False,True),("cd",["cd"],False,False)],
         None,None,(False,0,"marked"),(False,0,"marked"))]
    report = []
    for label,b,a,z,ref1,ref2 in tests:
        x,y = stream(b,a)[0][-1],stream(b,z)[0][-1]
        require((x,y)==(ref1,ref2),label)
        report.append((label,*x,*y))
    single = [[("a cd ab",["a","cd","ab"]),block[1]]]
    v = vocabulary(single)
    require(v==local and stream(single[0],v)==stream(single[0],Counter()+v),"one witness")
    report.append(("one witness",False,1,"keep",False,1,"keep"))
    save("fixtures","case start_a slot_a reason_a start_b slot_b reason_b",report)


def gate():
    fixture()
    admitted = lines.frozen(DL,None)
    frozen = (ROOT/"candidates.md").read_text()
    inventory = {r[0]:r[1:] for r in records(frozen) if len(r)==8 and r[1].isdigit()}
    decisions = {r[0]:r for r in records(frozen) if len(r)==11 and r[1].isdigit()}
    require(set(decisions)==set(inventory) and len(inventory)==36,"candidate list")
    require([k for k,v in decisions.items() if v[-1]=="yes"]==list(admitted),"admitted IDs")
    physical = (ROOT.parent/"t641/t641.md").read_text().split("## Within-line",1)[0]
    prior = {r[0]:r for r in records(physical) if r[0] in old.SIZES and len(r)==9}
    require(set(prior)==set(old.SIZES),"earlier inventory")
    with redirect_stdout(StringIO()):
        earlier = old.parse(DL,None)
    new,counts,excluded = panel(DL)
    require(dict(excluded)=={r[0]:int(r[1]) for r in records(frozen) if r[-1]=="not tested"},
            "excluded rows")
    original = earlier | new
    blocks,pools,pool_of = defaultdict(list),defaultdict(Counter),{}
    for key,_,block,pool in lines.sources(DL):
        require(pool_of.setdefault(key,pool)==pool, "pool identity")
        blocks[key].append(block)
        if pool:
            pools[pool].update(vocabulary([block]))
    require(set(original)==set(inventory)==set(blocks),"missing source")
    samples,results = {},[]
    for key,row in inventory.items():
        pool = pool_of[key]
        vocab = pools[pool] if pool else None
        baseline = []
        for b,ref in zip(blocks[key],original[key],strict=True):
            trace,got = stream(b,vocab)
            require(got==ref,"native block "+key)
            baseline.append(trace)
        flat = [x for group in baseline for x in group]
        c = Counter(reason for _,_,reason in flat)
        first = sum(i and slot>0 for i,slot,_ in flat)
        later = sum(not i and slot>0 for i,slot,_ in flat)
        empty = len(flat)-first-later
        lost = c["marked"]+c["joined"]+c["rare"]
        vals = (len(flat),first,later,c["marked"],lost-c["marked"],f"{lost/len(flat):.2%}",empty)
        require(list(map(str,vals))==row and later==int(decisions[key][1]), "inventory "+key)
        if key in earlier:
            require([c["joined"],c["rare"]]==list(map(int,prior[key][4:6])), "T641 reasons "+key)
        else:
            require(all(c[k]==counts[key][k] for k in ("joined","rare","marked")), "T652 reasons "+key)
        digest = sha256(repr(baseline).encode()).hexdigest()
        results.append((key,int(key in admitted),pool or "explicit",len(baseline),*vals[:4],
                        c["joined"],c["rare"],empty,sum(not r[0] for r in flat),digest))
        if key in admitted:
            samples[key] = blocks[key],pool,baseline
    total = sum(r[6] for r in results if r[1])
    require(total==84556 and list(samples)==list(admitted),"selected later inventory")
    save("gate","id admitted pool blocks lines first later marked joined rare empty physical_later ordinal_sha256",results)
    print(len(results),len(samples),total,"native gate passed",flush=True)
    return samples


if __name__=="__main__":
    gate()

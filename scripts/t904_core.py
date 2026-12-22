"""Paired native and placeholder label measurements. No write to producer data."""
import inspect
import io
import sys
import re
from itertools import count
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t904_gate as g
from t904_gate import require, units, opaque, R, read, save
import vx

REPO, DL = Path(sys.argv[1]), Path(sys.argv[4])
BASE = REPO/"voynich_20261028/data"
vx.setup(REPO,DL)
ARGS = [int(s) for s in sys.argv[5:] if s.isdigit()]


def edges(words):
    words = list(words)
    return f"{len(words)} / {sum(opaque(w[0]) for w in words)} / {sum(opaque(w[-1]) for w in words)}"


def label_words(restore):
    import t193_200 as m
    if not restore:
        return m.label_words()
    text = inspect.getsource(m.label_words)
    text = text.replace('re.fullmatch(r"[a-z]+", w)', 're.fullmatch(r"[a-z?]+", w)')
    text = text.replace('(m[1], w)', '(m[1], encode(w, ids))')
    ns = dict(vars(m), encode=g.encode, ids=count())
    exec(text,ns)
    return ns["label_words"]()


def early(f, restore):
    import t193_200 as m
    import t201_205 as alt
    lab = label_words(restore)
    scope = edges(w for _,w in lab)
    log = io.StringIO()
    with patch.object(m,"label_words",lambda: lab), redirect_stdout(log):
        if f == 200:
            a,b,x,y = m.t197()
            value = f"{a:.1%} [{x[0]:.1%},{x[1]:.1%}] vs {b:.1%} [{y[0]:.1%},{y[1]:.1%}]"
            call = "supported" if x[0] > y[1] else "refuted"
            require(restore or (len(lab)==1010 and value=="52.5% [49.5%,55.4%] vs 20.6% [20.2%,21.0%]"),value)
        elif f == 201:
            a,b,n = m.t198(m.headers(REPO))
            value = re.search("Zodiac [0-9/]+, other [0-9/]+",log.getvalue())[0]
            require(restore or value=="Zodiac 8/11, other 25/32",value)
            call = "refuted" if a<=b else "higher"
        else:
            require(not restore, "F205 native precision guard")
            vocab = set(w for row in vx.lines() for w in row["words"])
            n,a,b,d,p = alt.o_test(sorted(set(w for _,w in lab)),vocab,vocab)
            value = f"{n} {a:.1%} vs {b:.1%} {d:+.1%} p={p:.4f}"
            require(value.startswith("380 43.7% vs 47.8% -4.1% p="),value)
            call = "supported" if d>=.1 and p<.01 else "refuted"
    return [("ZL", scope, value, call)]


def closing(restore):
    import t409_label_closers as m
    text = Path(m.__file__).read_text()
    if restore:
        text = text.replace('if re.fullmatch(r"[a-z]+", w):',
               'if re.fullmatch(r"[a-z?]+" if m[3]=="L" else r"[a-z]+", w):')
        text = text.replace("tuple(G.findall(w))","tuple(units(encode(w, ids)))")
    with TemporaryDirectory() as tmp:
        ns = dict(__name__="__main__", __file__=m.__file__, encode=g.encode, ids=count(), units=units)
        out = Path(tmp)/"out.md"
        with patch.object(sys,"argv",sys.argv[:5]+[str(out)]), redirect_stdout(io.StringIO()):
            exec(text,ns)
        report = out.read_text()
        if not restore:
            require(report.split("Per closer")[0] == (R/"t409/t409.md").read_text().split("Per closer")[0],
                    report[:460])
        rows = []
        for name,file in (("ZL","ZL3b"),("IT","IT2a")):
            stock = ns["words"](BASE/(file+"-n.txt"))
            if restore:
                require([w for w in stock if w[1]!="L"] == [w for w in m.words(BASE/(file+"-n.txt"))
                        if w[1]!="L"], "nonlabel change")
            lines = [r for r in report.splitlines() if r.startswith("| "+name+" |")]
            rows.append((name, edges(w for _,fam,w in stock if fam=="L"),lines[0],ns["verdict"]))
        return rows


def matched(restore):
    import t623_labels as m
    fn = m.source.labels
    if restore:
        text = inspect.getsource(fn).replace('[a-z]+','[a-z?]+').replace('vx.glyphs(x)','units(encode(x, ids))')
        ns = dict(vars(m.source),units=units,encode=g.encode,ids=count())
        exec(text,ns)
        fn = ns["labels"]
    log = io.StringIO()
    with patch.object(m.source, "labels", fn), redirect_stdout(log):
        m.main(REPO, None)
    lines = log.getvalue().strip().splitlines()
    if not restore:
        ref = (R/"t623/t623.md").read_text()
        require(all(r in ref for r in lines if r.startswith(("| ZL","| IT"))), "T623")
    out = []
    for name in ("ZL","IT2a"):
        words = [w for *_,w in fn(m.source.path_of(REPO,name))]
        value = next(r for r in lines if r.startswith("| "+name+" | Pharmacy"))
        out.append((name,edges(words),value,lines[-1]))
    return out


def audit(fn, f):
    rows = []
    for restore in (False, True):
        result = fn(restore)
        for name, sample, value, call in result:
            rows.append((("restored" if restore else "native"), name, sample, value, call))
    save(f"f{f}", "mode reading sample_firstUnknown_lastUnknown measure decision", rows)
    print(f,rows,flush=True)


if __name__ == "__main__":
    g.fixture()
    for f in ARGS:
        if f == 205:
            print(early(f, False))
        elif f in (200,201):
            audit(lambda alt: early(f,alt),f)
        else:
            audit({433:closing,696:matched}[f],f)

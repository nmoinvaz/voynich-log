"""Restore eligible labels at their original indexes under the producer guards."""
from itertools import count
from pathlib import Path
from unittest.mock import patch
from random import Random
import json
import sys
import re

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t904_core import edges, BASE, require, units, DL, R, read, save, audit, g, ARGS
import t527_ring_label_order as ring
import t542_ring_angle as angle


def cleaner(ids):
    def clean(raw):
        s = ring.CLKR.sub("", raw)
        s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", s).replace("<->", ".")
        s = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", s)).replace(",", ".")
        words = [g.encode(w, ids) for w in s.strip().split(".") if w]
        if not words or None in words:
            return None
        return [units(w) for w in words]
    return clean


def label_o(restore):
    import t863_score as study
    import t840_gate as old
    ids = count()
    def eligible(self):
        for piece in self.pieces:
            w = g.encode(piece,ids)
            if w and len(units(w))>=2:
                yield tuple(units(w))
    out = []
    with patch.object(old.Label,"eligible", eligible if restore else old.Label.eligible):
        for name,total in study.g.TARGETS.items():
            with (BASE/(name+"-n.txt")).open() as f:
                labels, _ = old.parse(f,[])
            stock = [w for group in labels.values() for item in group for w in item.eligible()]
            keep,_ = study.g.select(labels)
            if len(stock)!=total:
                require(restore, "T863 inventory")
                out.append((name,edges(stock),f"inventory {total} to {len(stock)}, retained loci {len(keep)}",
                            "inventory stop"))
                continue
            result = study.test(name, "all", keep)
            saved = next(r for r in read(R/"t863/score.csv") if r["reading"]==name and r["arm"]=="all")
            require(restore or list(map(str,result))==list(saved.values()), "T863 score")
            out.append((name,edges(stock),f"{result[2]}/{result[3]} p={result[-2]}",
                        "supported" if result[-1] else "refuted"))
    return out


def last(restore):
    import t861_gate as study
    with patch.object(ring,"clean",cleaner(count()) if restore else ring.clean):
        groups = angle.read_file(DL/"ivtff/ZL3b-n.txt")[0]
        stock = [sum(w,[]) for r in groups for w in r["W"] if w is not None]
        try:
            data = study.inventory(DL, True)
        except ValueError as e:
            require(restore and str(e) in ("T527 structure","label count","replay margins"), str(e))
            return [("ZL",edges(stock),str(e),"inventory stop")]
        hits = sum(study.hits(a,b) for _,b,a in data)
        links = sum(len(b) for _,b,a in data)
        p = study.upper(study.shuffled(data,9999,study.rng(2,0,1)),hits)
        require(restore or (hits,links,f"{p:.4f}") == (108,347,"0.3692"), "T861")
        return [("ZL",edges(stock),f"{hits}/{links} p={p:.4f}", "supported" if p<=.05 else "refuted")]


def rings(restore, f):
    path = DL/"ivtff/ZL3b-n.txt"
    raw = ring.get_rings(path, set(ring.page_info(path)))
    require(all("?" not in s for _,ty,ls in raw if not ty.startswith("L") for _,s in ls), "nonlabel mark")
    with patch.object(ring,"clean",cleaner(count()) if restore else ring.clean):
        groups = ring.prep(raw) if f == 609 else angle.read_file(path)[0]
    sample = edges(sum(w,[]) for r in groups for w in r["W"] if w is not None)
    if f == 609:
        require("Pass C1/C2: yes. Pass C3: yes." in (R/"t527/results.md").read_text(),"controls")
        v = ring.score(groups,Random(ring.SEED),ring.NMC)
        a,b = v["p1"],v["p2"]
        call = ("favored" if (a<.005 and v["rho"]<0) or b<.005 else
                "refuted" if min(a,b)>.2 else "undecided")
        value = f"{v['rho']:+.4f} {a:.5f} {v['obs']}/{v['nr']} {v['exp']:.2f} {b:.5f}"
        require(restore or value=="+0.1649 0.00303 28/32 24.62 0.16666",value)
    else:
        import t559_ring_angle_registered as study
        rho = angle.stat(groups,"loc")[0]
        if abs(rho-study.T527_RHO)>=.0005:
            require(restore,"C0")
            return [("ZL",sample,f"C0 {rho:+.4f} vs {study.T527_RHO:+.4f}","C0 stop")]
        v = angle.test(groups,study.KEY,Random(study.SEED),study.NMC)
        value = f"{v['rho']:+.4f} {v['p']:.5f}"
        require(restore or value=="-0.0020 0.97094",value)
        call = ("favored" if v["rho"]>0 and v["p"]<.01 else
                "refuted" if v["p"]>.2 else "undecided")
    return [("ZL",sample,value,call)]


def adjacent(restore):
    import t726_labels as study
    ids = count()
    out = []
    for name in ("ZL3b","IT2a"):
        loci = study.read_loci(DL,name)
        raw = (DL/"ivtff"/f"{name}-n.txt").read_text().splitlines()
        matched = [m for s in raw if (m:=study.LOCUS.match(s))]
        require(len(loci)==len(matched),"loci")
        words = []
        for j,(row,m) in enumerate(zip(loci,matched)):
            if row[3]!="L":
                continue
            s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]",r"\1",m[6]).replace("<->",".")
            s = re.sub(r"\{([^}]*)\}",r"\1",re.sub(r"<[^>]*>","",s)).replace(",",".")
            w = next(filter(None,s.split(".")), "")
            if not restore and "?" in w:
                continue
            word = g.encode(w,ids)
            if word is None:
                require(row[-1] is None,"unexpected first word")
                continue
            words.append(word)
            cls = study.classify(units(word)[0])
            if "?" not in w:
                require(cls == row[-1],"class changed")
            else:
                require(row[-1] is None, "new class")
                loci[j] = (*row[:-1],cls)
        gate = json.loads((R/f"t726/gate_{name}.json").read_text())
        saved = json.loads((R/f"t726/score_{name}.json").read_text())
        rows = study.to_rows(study.label_pairs(loci))
        if len(rows)!=gate["pairs"]:
            require(restore,"native pair count")
            out.append((name,edges(words),f"pairs {gate['pairs']} to {len(rows)}","inventory stop"))
            continue
        v = study.stat(rows)
        ref = saved["ref_all" if saved["ref_used"]=="all pages" else "ref"]["oe"]
        call = study.verdict(gate["testable"],v["p"],v["hi"],ref)
        require(restore or (call==saved["verdict"] and
                all(v[k]==saved["label"][k] for k in ("n","total","expected","oe","p","hi"))),"T726")
        value = f"{v['n']} pairs {v['total']} expected {v['expected']:.5f} p={v['p']:.6f} upper {v['hi']:.5f}"
        out.append((name,edges(words),value,call))
    return out


if __name__ == "__main__":
    g.fixture()
    for f in ARGS:
        if f in (609,638):
            audit(lambda restore: rings(restore,f),f)
        else:
            audit({821:adjacent,947:last,954:label_o}[f],f)

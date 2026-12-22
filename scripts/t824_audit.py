"""Compare shared repeated windows only after the archived gate passes."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t824_gate import OUT, compare, fixtures, gate, repeated, require, strings, table, verdict


def check_committed(dl):
    require(fixtures()==(OUT/"fixtures.csv").read_bytes(),"fixture drift")
    samples,anchors = gate(dl)
    require(anchors==(OUT/"gate.csv").read_bytes(),"source or anchor drift")
    return samples


def scan(left,right):
    # Visit physical copies in order, consuming at most one right-side copy.
    remaining = list(right.elements())
    common = []
    for item in left.elements():
        if item in remaining:
            remaining.remove(item)
            common.append(item)
    return Counter(k for k in common if any(k[0]!=z[0] and k[2]==z[2] for z in common))


def total(c):
    return sum(c.values())


def project(c):
    out = Counter()
    for key,n in c.items():
        out[key[:3]] += n
    return out


def audit(samples):
    summary,coverage,detail,dups,missing = [],[],[],[],[]
    span_rows = []
    for cell in ("B","A"):
        a,b = (samples[rd,cell] for rd in ("ZL3b","IT2a"))
        shared,focal,paired,same,strict = compare(a,b)
        ra,rb = repeated(a.windows),repeated(b.windows)
        require(scan(ra,rb)==paired,"copy scan")
        filtered = [Counter({k:n for k,n in sample.coordinates.items()
                             if k[:2] in same and k[:3] in rep})
                    for sample,rep in ((a,ra),(b,rb))]
        require(scan(*filtered)==strict,"span scan")
        strict_focal = project(filtered[0] & filtered[1])
        precise = project(strict)
        require(not (strict_focal-focal) and not (precise-paired),"nested matches")
        require(total(shared)>=total(focal)>=total(paired)>=total(precise),"attrition")
        comparable = Counter({k:n for k,n in focal.items() if k[:2] in same})
        comparable_both = repeated(comparable)
        require(not (strict_focal-comparable) and not (precise-comparable_both),"coverage bound")
        span_rows.append((cell,total(focal),total(comparable),total(strict_focal),
                          total(comparable_both),total(precise)))
        ids = {}
        for rep in (ra,rb):
            for key in rep:
                ids.setdefault(key[2],len(ids)+1)
        loci = defaultdict(set)
        for page,n,triple in focal:
            loci[triple].add((page,n))
        for key in sorted(ra.keys()|rb.keys()):
            page,n,triple = key
            partners = [f"{p}.{m}" for p,m in sorted(loci[triple]) if p!=page] if key in focal else []
            detail.append((cell,ids[triple],page,n,ra[key],rb[key],int(triple in shared),
                           focal[key],paired[key]," ".join(partners),int((page,n) in same),
                           strict_focal[key],precise[key]))
        for rd,x,y,rep,eligible in (("ZL3b",a,b,ra,filtered[0]),("IT2a",b,a,rb,filtered[1])):
            den = total(rep)
            represented = sum(n for k,n in rep.items() if k[2] in shared)
            require(den>=represented>=total(shared),"string attrition")
            summary.append((cell,rd,den,len(strings(rep)),len(shared),represented,total(shared),
                            total(focal),total(paired),len(strings(paired)),f"{total(paired)/den:.6f}",
                            verdict(total(paired),total(ra),total(rb)) if cell=="B" else "beside"))
            lines = {k for k in x.lines if k[0] in x.pages}
            other = {k for k in y.lines if k[0] in y.pages}
            absent = lines-y.lines.keys()
            excluded = (lines-other)-absent
            count = Counter()
            for (p,n,_),copies in rep.items():
                count[p,n] += copies
            for p,n in sorted(lines-other):
                missing.append((cell,rd,p,n,"absent" if (p,n) in absent else "page excluded",count[p,n]))
            duplicate = {k:v for k,v in rep.items() if v>1}
            for (p,n,triple),copies in sorted(duplicate.items()):
                dups.append((cell,rd,p,n,ids[triple],copies))
            both = repeated(eligible)
            require(total(precise)<=total(both)<=total(eligible)<=den,"span coverage")
            coverage.append((cell,rd,len(lines),len(absent),len(excluded),len(same),den,
                             sum(count[k] for k in absent),sum(count[k] for k in excluded),
                             sum(count[k] for k in other if len(y.lines[k][1])<3),
                             len(duplicate),total(duplicate),total(eligible),total(both),
                             total(strict_focal),total(precise),f"{total(precise)/den:.6f}",
                             f"{total(precise)/total(both):.6f}" if both else ""))
    return {
        "attrition":table("cell reading X distinct common_types represented string_min focal_min "
                          "shared_partner shared_types share decision",summary),
        "coverage":table("cell reading P_lines absent_lines excluded_lines same_stream_lines X "
                         "absent_X excluded_X other_short_X duplicate_keys duplicate_copies "
                         "eligible_focal eligible_both exact_focal exact_both exact_over_X exact_over_eligible",coverage),
        "loci":table("cell string_id page locus ZL IT common_type focal_min shared_partner "
                     "partner_loci same_stream exact_focal exact_both",detail),
        "spans":table("cell shared_focal identical_stream_focal identical_span_focal "
                      "identical_stream_both identical_span_both",span_rows),
        "duplicates":table("cell reading page locus string_id copies",dups),
        "missing":table("cell reading page locus reason repeated_slots",missing),
    }


if __name__=="__main__":
    results = audit(check_committed(Path(sys.argv[1])))
    for name,blob in results.items():
        path = OUT/(name+".csv")
        if "--verify" in sys.argv:
            require(path.read_bytes()==blob,"replay "+name)
        else:
            path.write_bytes(blob)
    for name in ("attrition","coverage"):
        print(results[name].decode(),end="")

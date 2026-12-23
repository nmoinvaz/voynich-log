"""T1126 stage 2b: effect of each unstated step on part f's counts (exploratory, chosen after seeing the recount).

Standard library only. Imports only my own t1126_b_recount (same folder). Reads GC2a-n, ZL3b-n, IT2a-n.
Usage: t1126_c_unstated.py REPO DLDIR TABLEJSON OUTDIR
Writes OUTDIR/unstated.json. No random draws.
"""
import importlib.util
import json
import os
import re
import sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('b', os.path.join(here, 't1126_b_recount.py'))
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


def main():
    repo, dl, tabj, outd = sys.argv[1:5]
    os.makedirs(outd, exist_ok=True)
    table = json.load(open(tabj))['GC']
    data = os.path.join(repo, 'voynich_20261028/data')
    ZL = b.parse(os.path.join(data, 'ZL3b-n.txt'))
    GC = b.parse(os.path.join(dl, 'ivtff', 'GC2a-n.txt'), table)
    gaps = b.gap_loci(dl)
    for l in GC:
        if (l['page'], l['num']) in gaps:
            l['gap'] = True
    out = {}
    base = b.held_out(GC)
    out['base_n'] = len(base)

    # 1. no gap exclusion
    for l in GC:
        l['gap'] = False
    nogap = b.held_out(GC)
    out['no_gap_exclusion_n'] = len(nogap)
    for l in GC:
        if (l['page'], l['num']) in gaps:
            l['gap'] = True

    # 2. what makes a held-out paragraph unclean: GC's own uncertainty marks vs table dropout
    raw = {}
    for ln in open(os.path.join(dl, 'ivtff', 'GC2a-n.txt'), encoding='utf-8'):
        m = b.LOCUS.match(ln)
        if m:
            raw[(m[1], int(m[2]))] = m[5]
    why_pure = {'has_native_?': 0, 'has_@code_no_?': 0, 'only_table_dropout': 0}
    paras = b.paragraphs(GC)
    for pg, ps in paras.items():
        for p in ps:
            if len(p) < 3 or not (GC[p[0]]['pstart'] and GC[p[-1]]['pend']) or GC[p[0]]['lang'] != 'B':
                continue
            if any(GC[i]['gap'] for i in p) or all(GC[i]['clean'] for i in p):
                continue
            txt = ' '.join(re.sub(r'<[^>]*>', '', raw[(GC[i]['page'], GC[i]['num'])]) for i in p)
            if '?' in txt:
                why_pure['has_native_?'] += 1
            elif '@' in txt:
                why_pure['has_@code_no_?'] += 1
            else:
                why_pure['only_table_dropout'] += 1
    out['held_out_by_cause_of_unclean'] = why_pure
    out['gc_native_question_marks_in_P_lines'] = sum(v.count('?') for v in raw.values())

    # 3. native-unit widths (v101 units per token, one unit per space) for the Voynich share
    def fill_native(p):
        w = [sum(GC[i]['native']) + len(GC[i]['native']) - 1 for i in p]
        return w[-1] / (sum(w[:-1]) / (len(w) - 1))
    fn = []
    for pg, ps in paras.items():
        for p in ps:
            if len(p) < 3 or not (GC[p[0]]['pstart'] and GC[p[-1]]['pend']) or GC[p[0]]['lang'] != 'B':
                continue
            if any(GC[i]['gap'] for i in p) or all(GC[i]['clean'] for i in p):
                continue
            fn.append(fill_native(p))
    out['native_width_share_in_band'] = [sum(.4 <= f < .7 for f in fn), len(fn)]

    # 4. lines with no plain token are dropped before paragraphs are built
    out['gc_P_loci_in_file'] = len(raw)
    out['gc_P_loci_kept'] = len(GC)
    out['gc_P_loci_dropped_no_plain_token'] = len(raw) - len(GC)

    # 5. paragraphs ending on a non-P0 line, set aside because the last P0 line carries no end mark
    seq = []
    for ln in open(os.path.join(dl, 'ivtff', 'GC2a-n.txt'), encoding='utf-8'):
        m = b.LOCUS.match(ln)
        if m:
            seq.append((m[1], int(m[2]), m[3], m[4], m[5], b.HEAD))
    heads = {}
    for ln in open(os.path.join(dl, 'ivtff', 'GC2a-n.txt'), encoding='utf-8'):
        h = b.HEAD.match(ln)
        if h:
            heads[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
    ends_on_nonp0 = 0
    cur = None
    for pg, num, loc, lt, body, _ in seq:
        st = '<%>' in body or loc == '@'
        en = '<$>' in body
        if st:
            cur = [lt]
        elif cur is not None:
            cur.append(lt)
        if en and cur is not None:
            if cur[-1] != 'P0' and cur[0] == 'P0' and heads.get(pg, {}).get('L') == 'B' and len(cur) >= 3:
                ends_on_nonp0 += 1
            cur = None
    out['gc_B_3plus_paragraphs_ending_on_non_P0_line'] = ends_on_nonp0

    # 6. <~> merged into one token by the reviewed loader, ZL
    n_tilde = 0
    for ln in open(os.path.join(data, 'ZL3b-n.txt'), encoding='utf-8'):
        m = b.LOCUS.match(ln)
        if m and '<~>' in m[5]:
            n_tilde += 1
    out['zl_P_loci_with_tilde_gap'] = n_tilde

    # 7. gap marks at a line end are not counted by the reviewed gap_loci (no token follows)
    def gaps_naive(dl):
        s = set()
        for f in ('ZL3b-n.txt', 'IT2a-n.txt'):
            for ln in open(os.path.join(dl, 'ivtff', f), encoding='utf-8'):
                m = b.LOCUS.match(ln)
                if m and m[4].startswith('P') and ('<->' in m[5] or '<~>' in m[5]):
                    s.add((m[1], int(m[2])))
        return s
    gn = gaps_naive(dl)
    out['gap_loci_token_follows'] = len(gaps)
    out['gap_loci_any_mark'] = len(gn)
    for l in GC:
        l['gap'] = (l['page'], l['num']) in gn
    out['n_with_any_mark_gap_rule'] = len(b.held_out(GC))
    json.dump(out, open(os.path.join(outd, 'unstated.json'), 'w'), indent=1, sort_keys=True)


if __name__ == '__main__':
    main()

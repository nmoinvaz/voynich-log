"""Usage: t1538_counts.py ZL3b T560_counts.md OUTDIR [braces] [ring_mode] [skip_marks]"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1538_parse as P


def main(zl, target, out, braces='keep', ring_mode='all_clocked', skip_marks=''):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pages, meta, rg, ring_lines = P.load(zl, braces, ring_mode, skip_marks)
    labels = [l for _, loci in pages for l in loci if l['type'].startswith('L')]
    inring = [l for l in labels if l['line'] in ring_lines]
    head = dict(label_loci=len(labels), in_rings=len(inring), non_ring=len(labels) - len(inring),
                rings=len(rg), ring_loci=sum(map(len, rg)),
                ring_unreadable=sum(l['len'] is None for r in rg for l in r),
                ring_types=' '.join(sorted({f"{meta[r[0]['page']].get('I')}:{r[0]['type']}" for r in rg})),
                ring_Lz=sum(r[0]['type'] == 'Lz' for r in rg),
                ring_R=sum(r[0]['type'][0] == 'R' for r in rg))
    arms = P.arms(pages, meta, ring_lines)
    logged = {m[1]: tuple(map(int, m.groups()[1:])) for m in re.finditer(
        r'^\| (R\d-\w+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|',
        Path(target).read_text(encoding='utf-8'), re.M)}
    big = [a for a, rs in arms.items() if P.arm_row(rs)[1] >= 150]
    lines = [f'{k}={v}' for k, v in head.items()]
    lines.append(f'arms_150={len(big)} ' + ' '.join(big))
    lines.append('arm,runs,labels,unreadable,pages,longest,logged,match')
    bad = 0
    for a, rs in arms.items():
        row = P.arm_row(rs)
        ok = row == logged[a]
        bad += not ok
        lines.append(f"{a},{','.join(map(str, row))},{'/'.join(map(str, logged[a]))},{int(ok)}")
    lines.append(f'arm_rows={len(arms)} mismatched={bad}')
    (out / 'counts.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(lines[:11]))
    print('\n'.join(x for x in lines[11:] if x.endswith(',0') or x.startswith('arm_rows')))


if __name__ == '__main__':
    main(*sys.argv[1:])

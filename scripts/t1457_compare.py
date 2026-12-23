"""T1457: judge recount.json against results/t421a/t421a.md.
Usage: t1457_compare.py REPORT RECOUNT_JSON OUT_CSV"""
import csv, json, math, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1457_recount import BOOT, DRAWS  # noqa: E402

HALF = 0.005


def rows(report):
    """Table rows as (section, line number, cells); verdict line as section 'verdict'."""
    section = None
    for no, line in enumerate(report.read_text(encoding='utf-8').splitlines(), 1):
        if line.startswith('###'):
            section = line[4:].split()[0] if 'Descriptive' not in line else line
        elif line.startswith('Verdict:'):
            yield 'verdict', no, [line]
        elif line.startswith('|') and not line.startswith('|---') and section:
            cells = [c.strip().replace('`', '') for c in line.strip('|').split('|')]
            if cells[0] not in ('Transcription', 'Subset'):
                yield section, no, cells


class Checks:
    def __init__(self, path):
        self.path, self.rows = path, []

    def add(self, line, item, target, own, ok, kind='exact', tol='', deciding=True):
        self.rows.append([f'{self.path}:{line}', item, target, own, kind, tol,
                          'yes' if deciding else 'no', 'pass' if ok else 'FAIL'])

    def exact(self, line, item, target, own, deciding=True):
        self.add(line, item, target, own, str(target) == str(own), deciding=deciding)

    def share(self, line, item, target, own, n):
        p, t = own, float(target)
        if p in (0, 1) or t in (0, 1):
            pbar = (round(t * n) + round(p * n) + 1) / (2 * n + 2)
        else:
            pbar = p
        se = math.sqrt(pbar * (1 - pbar) / n)
        tol = 4 * math.hypot(se, se) + HALF
        self.add(line, item, target, f'{own:.3f}', abs(own - t) <= tol + 1e-12, 'draw', f'{tol:.3f}')


def ll_list(text):
    return ' '.join(f'{x} {v}' for x, v in re.findall(r'(\w+) (-\d+\.\d\d)', text))


def fmt_ll(ll, k):
    return ' '.join(f'{x} {v:.2f}' for x, v in list(ll.items())[:k])


def main(report, recount, out):
    res = json.loads(Path(recount).read_text(encoding='utf-8'))
    ck = Checks(Path(report).as_posix().split('voynich-log-wt/t1457/')[-1])
    tag_of = {'ZL': 'ZL', 'IT': 'IT'}
    split_key = {'IT2a ends in g': 'g', 'IT2a ends in m': 'm', 'IT2a not aligned': 'none', 'IT2a other': 'other'}
    for section, no, c in rows(Path(report)):
        if section == 'Controls':
            v = res[tag_of[c[0]]]['cells'][c[1]]
            k, name = v['controls'], f'{c[0]} {c[1]}'
            ck.exact(no, f'{name} n', c[2], v['n'])
            ck.share(no, f'{name} m plant', c[3], k['plant'], DRAWS)
            tol = 4 * math.hypot(k['fit_bar_se'], k['fit_bar_se']) + HALF
            ck.add(no, f'{name} fit bar', c[4], f"{k['fit_bar']:.3f}",
                   abs(k['fit_bar'] - float(c[4])) <= tol, 'draw', f'{tol:.3f}')
            spec, true = re.match(r'([\d.]+) \(([\d.]+)\)', c[5]).groups()
            ck.share(no, f'{name} other source m wins', spec, k['other_m'], DRAWS)
            ck.share(no, f'{name} true source named', true, k['other_true'], DRAWS)
            ck.share(no, f'{name} own sign m wins', c[6], k['own_m'], DRAWS)
            ck.exact(no, f'{name} control call', c[7], 'pass' if k['pass'] else 'FAIL')
        elif section == 'Voynich':
            v = res[c[0]]['cells'][c[1]]
            name = f'{c[0]} {c[1]}'
            ck.exact(no, f'{name} n', c[2], v['n'])
            ck.exact(no, f'{name} best four LL', ll_list(c[3]), fmt_ll(v['ll'], 4))
            ck.exact(no, f'{name} LL_m', c[4], f"{v['ll']['m']:.2f}")
            winner, support = re.match(r'(\w+) \(([\d.]+)\)', c[5]).groups()
            ck.exact(no, f'{name} winner', winner, v['winner'])
            ck.share(no, f'{name} support', support, v['support'], BOOT)
            for feat, x in re.findall(r'(\w+) (\w+)', c[6]):
                ck.exact(no, f'{name} {feat} alone', x, v['per_feature'][feat])
            reading = v['reading'] if v['controls']['pass'] else 'not scored (control failed)'
            ck.exact(no, f'{name} reading', c[7], reading)
            ck.add(no, f'{name} m third or lower', '>=3', v['rank_m'], v['rank_m'] >= 3)
            if c[1] == 'A+B':
                met = v['winner'] != 'm' and v['support'] >= 0.8
                ck.add(no, f'{name} falsification clause (another closer, support >= .80)', 'met',
                       'met' if met else 'not met', met)
        elif 'split' in section:
            v = res['split'][split_key[c[0]]]
            ck.exact(no, f'split {c[0]} tokens', c[1], v['n'], False)
            ck.exact(no, f'split {c[0]} LL_m', c[2], f"{v['ll']['m']:.2f}", False)
            ck.exact(no, f'split {c[0]} best three', ll_list(c[3]), fmt_ll(v['ll'], 3), False)
        elif 'by layout' in section:
            v = res[c[0]]['descriptive']['layout'][c[1]]
            own = [v['g'], v['g_final'], v['m'], v['m_final'], f"{v['ratio']:.2f}"]
            for item, t, o in zip(('g', 'g final', 'm', 'm final', 'g/m'), c[2:], own):
                ck.exact(no, f'layout {c[0]} {c[1]} {item}', t, o, False)
        elif 'glyph before' in section:
            v = res[c[0]]['descriptive']['before'][c[1]]
            ck.exact(no, f'before {c[0]} {c[1]} tokens', c[2], v['n'], False)
            printed = re.findall(r'(\S+) (\d\.\d\d)', c[3])
            own = list(v['share'].items())[:6]
            ck.exact(no, f'before {c[0]} {c[1]} top six', ' '.join(f'{a} {b}' for a, b in printed),
                     ' '.join(f'{a} {b:.2f}' for a, b in own), False)
            if c[1] == 'm':
                ao = round(100 * (v['share']['a'] + v['share']['o']))
                ck.add(no, f'{c[0]} m after a or o', '89..93%', f'{ao}%', 89 <= ao <= 93)
        elif section == 'verdict':
            text = c[0]
            pooled = {t: res[t]['cells'] for t in ('ZL', 'IT')}
            for name in ('A+B', 'A', 'B'):
                a, b = pooled['ZL'][name], pooled['IT'][name]
                pa, pb = a['controls']['pass'], b['controls']['pass']
                if not (pa and pb):
                    own = 'control-failed' if name == 'A+B' else \
                        f"not scorable (ZL {'pass' if pa else 'fail'}, IT2a {'pass' if pb else 'fail'})"
                else:
                    own = a['reading'] if a['reading'] == b['reading'] else \
                        f"undecided (ZL {a['reading']}, IT2a {b['reading']})"
                want = re.search(r'(?:: |; )' + re.escape(name) + r': (.*?)(?:; [AB]: |\.$)', text)
                ck.exact(no, f'verdict {name}', want[1], own)
    spots = res['spots']
    for lang, want in (('B', '13 of 21'), ('A', '11 of 29')):
        ck.exact(74, f'exploratory {lang} aligned spots read m', want,
                 f"{spots[lang]['m']} of {spots[lang]['all']}", False)
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['file:line', 'item', 'target', 'own', 'kind', 'tolerance', 'deciding', 'result'])
        w.writerows(ck.rows)
    for flag, label in (('yes', 'deciding'), ('no', 'reported')):
        got = [r for r in ck.rows if r[6] == flag]
        print(f"{label}: {sum(r[7] == 'pass' for r in got)} of {len(got)} pass")
    for r in ck.rows:
        if r[7] == 'FAIL':
            print('FAIL', r[0], r[1], 'target', r[2], 'own', r[3])


if __name__ == '__main__':
    main(*sys.argv[1:4])

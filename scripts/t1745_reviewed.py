"""T1745 second pass: T316's conventions as read from its script, reimplemented. Usage: t1745_reviewed.py DL OUT"""
import sys, re, math, random, collections, statistics, html

DL, OUT = sys.argv[1], sys.argv[2]
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
NSHUF = 500


def load(brace):
    lang, out = {}, []
    for raw in open(DL + '/ivtff/ZL3b-n.txt', encoding='utf-8'):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start = "<%>" in t or m[3] == "@"
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", (r"\1" if brace == 'keep' else ''), t).replace(",", ".")
        w = [TOK.findall(x) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w:
            out.append((lang.get(m[1]), m[1], w, start))
    return out


def paragraphs(rows, lg0):
    out = []; cur = None
    for lg, page, words, start in rows:
        if lg != lg0:
            continue
        if start or cur is None or cur[0] != page:
            if cur and len(cur[1]) >= 2:
                out.append(cur[1])
            cur = (page, [])
            if start:
                continue
        cur[1].append(words)
    if cur and len(cur[1]) >= 2:
        out.append(cur[1])
    return out


def sym(line, end):
    w = line[0] if end == 0 else line[-1]
    return w[0] if end == 0 else w[-1]


def mi_off(paras, end):
    c = collections.Counter(); a = collections.Counter(); b = collections.Counter()
    for p in paras:
        s = [sym(l, end) for l in p]
        for x, y in zip(s, s[1:]):
            if x != y:
                c[(x, y)] += 1; a[x] += 1; b[y] += 1
    n = sum(c.values())
    return (sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items()) if n else 0.0), n


def score(paras, end, seed, nshuf=NSHUF):
    obs, n = mi_off(paras, end); r = random.Random(seed); null = []
    for _ in range(nshuf):
        sh = []
        for p in paras:
            q = p[:]; r.shuffle(q); sh.append(q)
        null.append(mi_off(sh, end)[0])
    sd = statistics.stdev(null)
    return dict(z=(obs - statistics.mean(null)) / (sd or 1e-9), mi=obs, null=statistics.mean(null), pairs=n, sd=sd)


def plant(paras, end, letters, seed, noise):
    r = random.Random(seed)
    glyphs = [g for g, _ in collections.Counter(sym(l, end) for p in paras for l in p).most_common()]
    lrank = {c: i for i, (c, _) in enumerate(collections.Counter(letters).most_common())}
    i = r.randrange(len(letters)); out = []
    for p in paras:
        q = []
        for l in p:
            g = glyphs[lrank[letters[i % len(letters)]] % len(glyphs)]; i += 1
            if r.random() < noise:
                q.append(l); continue
            w = list(l[0] if end == 0 else l[-1])
            if end == 0: w[0] = g
            else: w[-1] = g
            q.append([tuple(w)] + l[1:] if end == 0 else l[:-1] + [tuple(w)])
        out.append(q)
    return out


def pliny(books):
    s = open(DL + "/pliny/phi0978.phi001.perseus-lat2.xml", encoding="utf-8").read(); out = []
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', s)
    for n, body in zip(parts[1::2], parts[2::2]):
        if int(n) in books:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S)
            t = re.sub(r"<[^>]+>", " ", t)
            out += re.findall(r"[a-z]+", html.unescape(t).lower().replace("j", "i").replace("v", "u"))
    return out


TARGET = {('A', 'acrostic'): (1028, .4298, .3523, 6.71), ('B', 'acrostic'): (1345, .3843, .3090, 7.70),
          ('A', 'telestich'): (839, .4055, .4111, -0.45), ('B', 'telestich'): (1101, .4150, .4087, 0.65)}
PT = {('A', 'acrostic', 0): 21.71, ('A', 'acrostic', .2): 10.84, ('B', 'acrostic', 0): 26.52, ('B', 'acrostic', .2): 13.01,
      ('A', 'telestich', 0): 21.71, ('A', 'telestich', .2): 12.52, ('B', 'telestich', 0): 25.22, ('B', 'telestich', .2): 10.96}
PTV = {('A', 'acrostic', 0): (1044, .6815, .3340), ('A', 'acrostic', .2): (1033, .5014, .3371),
       ('B', 'acrostic', 0): (1456, .5708, .2606), ('B', 'acrostic', .2): (1420, .4062, .2602),
       ('A', 'telestich', 0): (1044, .6815, .3340), ('A', 'telestich', .2): (1022, .5151, .3369),
       ('B', 'telestich', 0): (1428, .4604, .2253), ('B', 'telestich', .2): (1380, .3483, .2393)}


def se_z(z):
    return math.sqrt((1 + z * z / 2) / NSHUF)


def main():
    letters = list("".join(pliny(range(20, 28))))
    lines = []
    def P(*a):
        s = ' '.join(str(x) for x in a); print(s, flush=True); lines.append(s)
    P('pliny letters', len(letters))
    csv = ['loader,row,own,target,tolerance,pass']
    for brace in ('del', 'keep'):
        rows = load(brace)
        P('== loader: braces', 'deleted (as logged)' if brace == 'del' else 'kept (committed)', 'lines', len(rows))
        for L in 'AB':
            paras = paragraphs(rows, L)
            P('paras', L, len(paras), 'lines', sum(len(p) for p in paras))
        for end_name, end in (('acrostic', 0), ('telestich', -1)):
            for L in 'AB':
                paras = paragraphs(rows, L)
                # planted first
                for noise, seed in ((0, 7), (.2, 8)):
                    sc = score(plant(paras, end, letters, seed, noise), end, seed)
                    P('planted', brace, L, end_name, noise, 'pairs %d MI %.4f null %.4f z %.2f' % (sc['pairs'], sc['mi'], sc['null'], sc['z']),
                      'target', PTV[(L, end_name, noise)], PT[(L, end_name, noise)])
                    csv.append('%s,planted z %s %s %s,%.2f,%s,-,%s' % (brace, L, end_name, noise, sc['z'], PT[(L, end_name, noise)], 'z>=3' if sc['z'] >= 3 else 'FAIL'))
                sc = score(paras, end, 9)
                t = TARGET[(L, end_name)]
                P('voynich', brace, L, end_name, 'pairs %d MI %.4f null %.4f z %.2f' % (sc['pairs'], sc['mi'], sc['null'], sc['z']), 'target', t)
                tolz = 4 * math.sqrt(se_z(sc['z']) ** 2 + se_z(t[3]) ** 2) + 0.005
                toln = 4 * math.sqrt(2) * sc['sd'] / math.sqrt(NSHUF) + 0.00005
                csv.append('%s,pairs %s %s,%d,%d,0,%s' % (brace, L, end_name, sc['pairs'], t[0], 'pass' if sc['pairs'] == t[0] else 'fail'))
                csv.append('%s,MI %s %s,%.4f,%s,0,%s' % (brace, L, end_name, sc['mi'], t[1], 'pass' if round(sc['mi'], 4) == t[1] else 'fail'))
                csv.append('%s,null %s %s,%.4f,%s,%.5f,%s' % (brace, L, end_name, sc['null'], t[2], toln, 'pass' if abs(sc['null'] - t[2]) <= toln else 'fail'))
                csv.append('%s,z %s %s,%.2f,%s,%.3f,%s' % (brace, L, end_name, sc['z'], t[3], tolz, 'pass' if abs(sc['z'] - t[3]) <= tolz else 'fail'))
    open(OUT + '/reviewed.csv', 'w').write('\n'.join(csv) + '\n')
    open(OUT + '/reviewed_run.txt', 'w').write('\n'.join(lines) + '\n')


main()

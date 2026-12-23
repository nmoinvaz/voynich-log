#!/usr/bin/env python3
"""T1141: independent recount of T406's word-join test (stdlib only).

usage: t1141_recount.py DL OUT [--set key=value ...] [--draws N]
"""
import csv, math, os, random, re, statistics, sys

CONV = dict(
    pages="all",       # all | rv  (rv: f<digits>[rv]<digit>? only)
    loci="P",          # P | all
    unread="break",    # break | skip   (word with ? breaks adjacency / is dropped)
    brace="keep",      # keep | drop    ({x} keeps letters / whole group dropped as unreadable)
    nonletter="skip",  # skip | unit    (word with @NNN; : skip / keep as one symbol)
    nsym_den="words",  # words | occ    (denominator of the 20% rule)
    typecount="row",   # row | file     (where type use >= 2 is counted)
    gap="break",       # break | keep   (<-> ends adjacency or is ignored)
    apos="drop",       # drop | skip    (' removed from the word / word holding ' is unreadable)
    trail="strip",     # strip | skip   (trailing - or = removed / word is unreadable)
    locre="loose",     # loose | strict (P loci: any flag and suffix / flag [@+*=~&]? and P\w? only)
    alt="colon",       # colon | any    ([a:b] only / also [a])
    nsd="sample",      # sample | pop   (sd of the draws: n-1 or n)
    join="string",     # string | glyphs (concatenate as strings / as glyph tuples, no re-merging of c+h, s+h)
    exact="yes",       # yes | no       (exact permutation null; slow)
)

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|[a-z]")


def set_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def clean_line(text, conv):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<->", " GAP ", text) if conv["gap"] == "break" else re.sub(r"<->", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    if conv["alt"] == "colon":
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    else:
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    if conv["brace"] == "keep":
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
    else:
        text = re.sub(r"\{[^}]*\}", "?", text)
    if conv["apos"] == "drop":
        text = text.replace("'", "")
    return text


def read_ivtff(path, conv):
    """returns list of pages: dict(page, lang, lines=[[word|None...]]) ; None marks a break."""
    pages = []
    cur = None
    hdr = re.compile(r"^<(f[0-9A-Za-z]+)>\s+<!(.*)>")
    if conv["locre"] == "strict":
        loc = re.compile(r"^<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(P\w?)>\s*(.*)$")
    else:
        loc = re.compile(r"^<(f[0-9A-Za-z]+)\.([0-9]+)[a-z]*,([-+=*@&~!%^]*)([A-Za-z]+)[0-9]*>\s*(.*)$")
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.rstrip("\r\n")
            if raw.startswith("#") or not raw.strip():
                continue
            m = hdr.match(raw)
            if m:
                lang = re.search(r"\$L=(\S+)", m.group(2))
                cur = dict(page=m.group(1), lang=lang.group(1) if lang else "?", lines=[])
                pages.append(cur)
                continue
            m = loc.match(raw)
            if not m or cur is None:
                continue
            ltype = m.group(4)
            if conv["loci"] == "P" and not ltype.startswith("P"):
                continue
            text = clean_line(m.group(5), conv)
            words = []
            for tok in re.split(r"[.,\s]+", text):
                if conv["trail"] == "strip":
                    tok = tok.rstrip("-=")
                if not tok:
                    continue
                if tok == "GAP":
                    words.append(None)
                    continue
                words.append(tok)
            cur["lines"].append((m.group(1) + "." + m.group(2), words))
    return pages


def page_ok(name, conv):
    if conv["pages"] == "rv":
        return re.fullmatch(r"f\d+[rv]\d?", name) is not None
    return True


def to_symbols(word, conv):
    if "?" in word:
        return None
    if "@" in word and conv["nonletter"] == "skip":
        return None
    toks = TOK.findall(word)
    if "".join(toks) != word:
        return None
    return toks


def build_row(pages, langs, conv, file_types=None):
    """words list per line with None for breaks; returns lines [(page, locus, [sym-lists or None])]."""
    lines = []
    for p in pages:
        if p["lang"] not in langs or not page_ok(p["page"], conv):
            continue
        for loc, words in p["lines"]:
            seq = []
            for w in words:
                if w is None:
                    seq.append(None)
                    continue
                syms = to_symbols(w, conv)
                if syms is None:
                    if conv["unread"] == "break":
                        seq.append(None)
                    continue
                seq.append((w, syms))
            lines.append((p["page"], loc, seq))
    return lines


def analyse(lines, conv, type_counts):
    # symbol rule
    held = {}
    ending = {}
    for page, loc, seq in lines:
        for item in seq:
            if item is None:
                continue
            w, syms = item
            if len(syms) < 2:
                continue
            if conv["nsym_den"] == "words":
                seen = set(syms)
                for s in seen:
                    held[s] = held.get(s, 0) + 1
            else:
                for s in syms:
                    held[s] = held.get(s, 0) + 1
            ending[syms[-1]] = ending.get(syms[-1], 0) + 1
    nset = sorted(s for s in held if ending.get(s, 0) / held[s] < 0.20)
    nset_all = set(nset)
    pairs = []  # (page, class, left, right)
    for page, loc, seq in lines:
        for a, b in zip(seq, seq[1:]):
            if a is None or b is None:
                continue
            cls = "N" if a[1][-1] in nset_all else "C"
            pairs.append((page, cls, a[0], b[0]))
    return nset, pairs


def make_joiner(tc, conv):
    if conv["join"] == "string":
        def J(l, r):
            return tc.get(l + r, 0) >= 2
    else:
        def J(l, r):
            w = l + r
            return tc.get(w, 0) >= 2 and TOK.findall(w) == TOK.findall(l) + TOK.findall(r)
    return J


def groups_of(pairs):
    g = {}
    for page, cls, l, r in pairs:
        g.setdefault((cls, page), []).append((l, r))
    return g


def sampled_null(groups, J, draws, seed):
    rng = random.Random(seed)
    keys = sorted(groups)
    lefts = {k: [l for l, r in groups[k]] for k in keys}
    rights = {k: [r for l, r in groups[k]] for k in keys}
    res = {"N": [], "C": []}
    tot = {"N": sum(len(groups[k]) for k in keys if k[0] == "N"), "C": sum(len(groups[k]) for k in keys if k[0] == "C")}
    for _ in range(draws):
        cnt = {"N": 0, "C": 0}
        for k in keys:
            rs = rights[k][:]
            rng.shuffle(rs)
            c = 0
            for l, r in zip(lefts[k], rs):
                if J(l, r):
                    c += 1
            cnt[k[0]] += c
        for c in "NC":
            res[c].append(cnt[c] / tot[c] if tot[c] else 0.0)
    return res


def exact_null(groups, J):
    """mean and variance of joined fraction under uniform permutation within each group."""
    out = {}
    for cls in "NC":
        mean_sum = 0.0
        var_sum = 0.0
        tot = 0
        for k, g in groups.items():
            if k[0] != cls:
                continue
            n = len(g)
            tot += n
            L = [l for l, r in g]
            R = [r for l, r in g]
            # a_ij = 1 if joined(L_i, R_j); group distinct to keep it cheap
            row = [0] * n
            col = [0] * n
            total = 0
            a = []
            for i in range(n):
                ai = []
                for j in range(n):
                    v = 1 if J(L[i], R[j]) else 0
                    ai.append(v)
                    row[i] += v
                    col[j] += v
                    total += v
                a.append(ai)
            mean_sum += total / n
            if n > 1:
                gm = total / (n * n)
                s2 = 0.0
                for i in range(n):
                    ri = row[i] / n
                    ai = a[i]
                    for j in range(n):
                        d = ai[j] - ri - col[j] / n + gm
                        s2 += d * d
                var_sum += s2 / (n - 1)
        out[cls] = (mean_sum / tot if tot else 0.0, math.sqrt(var_sum) / tot if tot else 0.0)
    return out


def run(dl, outdir, conv, draws=500, quiet=False):
    results = []
    for text, fname in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        pages = read_ivtff(os.path.join(dl, "ivtff", fname), conv)
        for lang, langs in (("A+B", ("A", "B")), ("A", ("A",)), ("B", ("B",))):
            lines = build_row(pages, langs, conv)
            tc = {}
            src = lines
            if conv["typecount"] == "file":
                src = build_row(pages, ("A", "B"), conv)
            for page, loc, seq in src:
                for item in seq:
                    if item is not None:
                        tc[item[0]] = tc.get(item[0], 0) + 1
            nset, pairs = analyse(lines, conv, tc)
            groups = groups_of(pairs)
            J = make_joiner(tc, conv)
            samp = sampled_null(groups, J, draws, f"t1141:{text}:{lang}") if draws else {"N": [], "C": []}
            ex = exact_null(groups, J) if conv["exact"] == "yes" else {"N": (0.0, 0.0), "C": (0.0, 0.0)}
            for cls in "NC":
                n = sum(1 for p in pairs if p[1] == cls)
                k = sum(1 for p in pairs if p[1] == cls and J(p[2], p[3]))
                d = samp[cls]
                if d:
                    nm = statistics.fmean(d)
                    sd = statistics.pstdev(d) if conv["nsd"] == "pop" else statistics.stdev(d)
                else:
                    nm, sd = float("nan"), float("nan")
                results.append(dict(text=text, lang=lang, cls=cls, nsyms="".join(nset) if cls == "N" else "",
                                    pairs=n, k=k, null=nm, sd=sd, exact_null=ex[cls][0], exact_sd=ex[cls][1]))
            if not quiet:
                print(text, lang, len(pairs), "pairs", file=sys.stderr, flush=True)
    return results


def write_results(results, outdir, name="counts.csv"):
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, name)
    with open(path, "w", newline="\n", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["text", "lang", "class", "n_symbols", "pairs", "joined_count", "joined", "null", "sd", "excess", "z",
                    "exact_null", "exact_sd", "exact_z"])
        for r in results:
            jr = r["k"] / r["pairs"] if r["pairs"] else 0.0
            ex = jr - r["null"]
            z = ex / r["sd"] if r["sd"] else 0.0
            xz = (jr - r["exact_null"]) / r["exact_sd"] if r["exact_sd"] else 0.0
            w.writerow([r["text"], r["lang"], r["cls"], r["nsyms"], r["pairs"], r["k"], f"{jr:.6f}", f"{r['null']:.6f}",
                        f"{r['sd']:.6f}", f"{ex:+.6f}", f"{z:.3f}", f"{r['exact_null']:.6f}", f"{r['exact_sd']:.6f}", f"{xz:.3f}"])
    return path


def main(argv):
    set_priority()
    if len(argv) < 3:
        print(__doc__)
        return 2
    dl, out = argv[1], argv[2]
    conv = dict(CONV)
    draws = 500
    i = 3
    while i < len(argv):
        if argv[i] == "--set":
            k, v = argv[i + 1].split("=")
            assert k in conv, k
            conv[k] = v
            i += 2
        elif argv[i] == "--draws":
            draws = int(argv[i + 1])
            i += 2
        else:
            raise SystemExit("bad arg " + argv[i])
    res = run(dl, out, conv, draws)
    p = write_results(res, out)
    with open(os.path.join(out, "conventions.txt"), "w", newline="\n") as fh:
        for k in sorted(conv):
            fh.write(f"{k}={conv[k]}\n")
        fh.write(f"draws={draws}\n")
    print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

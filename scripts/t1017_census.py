"""Audit token boundaries in local IVTFF readers. Never run an analysis entry point."""
import argparse
import ast
import collections
import csv
import io
import re
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import zip_longest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"
R = ROOT / "results/t1017"
MARKS = ("<->", "<~>", ",", "<$>")
NAMES = dict(s="space", j="join", d="drop")
CELLS = ("ZL3b-A", "ZL3b-B", "IT2a-A", "IT2a-B")
_, HEAD, TEST, CONTROL = (R / "fixture.txt").read_text().splitlines()
BODY = TEST.split("> ", 1)[1]
PLAIN = CONTROL.split("> ", 1)[1].removesuffix("<$>")
LABEL = "<f1r.1,@P0> "
BASE = "27b5db70"
SNAP = "0c2b0cd8"


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True)


def inventory(rev):
    return {ROOT / p for p in git("ls-tree", "--name-only", "-r", rev, "scripts").splitlines()
            if (m := re.match(r"scripts/t(\d+)", p)) and 800 <= int(m[1]) <= 1007}


FROZEN = inventory(BASE)
FILES = sorted(inventory(SNAP))
LATE = set(FILES) - FROZEN


@lru_cache(None)
def source(p):
    if p in LATE:
        return git("show", SNAP + ":" + p.relative_to(ROOT).as_posix())
    return p.read_text()


def fail(msg):
    raise ValueError(msg)


def task(p):
    if not p.stem.startswith("t"):
        return p.stem
    return "T" + re.match(r"t(\d+)", p.name)[1]


@lru_cache(None)
def path(key):
    if key in ("vx", "nulls_hapax_confirm"):
        return S/(key+".py")
    ps = [p for p in FILES if p.name.startswith("t"+key) and p.suffix == ".py"]
    if not ps:
        ps = sorted(S.glob("t" + key + "*.py"))
    if str(key).isdigit():
        ps = [p for p in ps if task(p) == "T" + str(key) and "graph" not in p.name]
    assert len(ps) == 1, (key, ps)
    return ps[0]


@lru_cache(None)
def local(key):
    """Isolate local function definitions and simple constants. No data file is code."""
    p = path(key)
    mod = ast.parse(source(p))
    env = dict(collections=collections, vx=SimpleNamespace(glyphs=tuple), REPO=ROOT,
               VAR=set(), OPT=dict(alt="first", brace="inner"), re=re, defaultdict=defaultdict, Counter=Counter, Path=Path)
    if key == "817_s":
        env["t"] = SimpleNamespace(**local("806_t"))
    if key == "824_g":
        iv = SimpleNamespace(**local("442_iv"))
        env["spans"] = SimpleNamespace(iv=iv, line=lambda t: SimpleNamespace(
            stream=tuple(g for w in iv.tokens(t)[0] for g in w)))
    if key in ("840_g", "872_g"):
        env.update(original=SimpleNamespace(**local("409_lab")),
                   require=lambda ok, msg: None if ok else fail(msg))
    if key == "872_g":
        env.update(Label=local("840_g")["Label"], base=SimpleNamespace(select=lambda rows: (rows,)))
    classes = {"763_units": ("Line",), "809_s": ("Row", "Text"), "840_g": ("Label",)}
    env.update(dataclass=dataclass, __name__=__name__)
    for node in mod.body:
        if isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) for t in node.targets):
            if any(isinstance(n, ast.Call) and ast.unparse(n.func) not in
                   ("re.compile", "dict", "tuple", "set", "frozenset", "dict.fromkeys", "list")
                   for n in ast.walk(node.value)):
                continue
            if any(isinstance(n, ast.Name) and n.id in ("sys", "os", "Path", "__file__")
                   for n in ast.walk(node.value)):
                continue
        elif isinstance(node, ast.ClassDef) and node.name in classes.get(key, ()):
            pass
        elif not (isinstance(node, ast.FunctionDef) and not node.decorator_list):
            continue
        try:
            exec(compile(ast.Module([node], []), str(p), "exec"), env)
        except (NameError, AttributeError, TypeError):
            continue
    if key == "906_r":
        env["ALT"] = "a"
    if key == "790_phrase":
        env["MINW"] = 0  # expose the ten-token toy before page eligibility
    if key == "957_r":
        env["opt"] = env["CONVENTIONS"]["guess"]
    if key == "960_r":
        env["opt"] = env["CONV"]["reviewed"]
    return env


def lengths(key, text):
    data = local(key)["parse"](text)
    n = int(key[:3])
    if n in (827, 828, 830):
        pages, meta, _ = data
        return [sum(len(ws) for p, rows in pages.items() if meta[p].get("L") == lang
                    for _, ws, _ in rows) for lang in "AB"]
    if n == 831:
        return [sum(t == lang for _, _, t in data) for lang in "AB"]
    if n in (834, 843):
        return [sum(len(ws) for para in data if para["L"] == lang for ws in para["lines"])
                for lang in "AB"]
    if n == 848:
        return [len(data[k]) for k in "AB"]
    if n == 859:
        return [len(data[k][0]) for k in "AB"]
    if n == 865:
        return [sum(len(ws) for page in data[0][k] for ws in page) for k in "AB"]
    if n == 974:
        return [sum(map(len, data[k])) for k in "AB"]
    if n == 918:
        return [sum(len(ws) for p, ws in data[1].items() if data[0][p].get("L") == k)
                for k in "AB"]
    raise ValueError(key)


# Script, source line, callable, optional argument and result projection.
# The right column names the input frame. Distinct paths stay separate.
WHOLE = "827:33 828:33 830:34 831_sq:30 834_m:34 843_m:36 848_b:45 859_s:45 865_a:38 918_run:43 974_z:40"
DIRECT = """
442_iv:32 tokens - 0
385_common:21 _clean - str
800_p:30 split
806_t:36 parse
807_b:49 cleaned - gap
810_reg:24 words_of 'base'
813_v:43 runs 'all' flatten
817_s:22 parse
824_g:57 offsets - 1
763_units:46 boundary
809_s:67 boundary
840_g:62 boundary
872_g:47 boundary
855_r:22 clean 'P'
855_r:22 clean 'join_nofros'
857_r:30 parse_words ''
858_r:26 words_of 'base'
868_r:18 clean - str
869_r:45 words_stated
869_r:70 tokens_numeric
870_r:27 parse
871_r:36 words
878_r:29 words_of
889_o:19 words
890_p:14 words_of
890_r:44 words_of
891_r:20 clean_words
892_r:21 words_of PRIMARY 0
894_r:41 clean_split - 0
896_r:26 tokens
902_c:38 words
905_r:25 tokens OPT
906_r:62 split_words - cleaned
907_r:32 clean - str
908_r:17 split_words - cleaned
909_r:48 tokens
911_r:34 tokens
913_a:22 words
915_r:60 words_gaps - 0
920_r:66 tokens_of - 0
923_r:32 clean A
923_r:32 clean B
924_r:40 words 'space'
925_pass:34 tokenize CONV 0
925_r:32 clean_text CONV 0
945_p:10 words_of DEFAULT
946_r:39 words_adopted
946_s:16 parse BASE
947_r:45 line_words
949_r:33 clean
955_r:75 tokens
957_e:10 words
957_r:28 parse_line opt
958_r:31 parse_text BASE
960_r:44 tokens opt
961_r:58 parse_text - toks
964_r:61 clean_words
967_rec:49 words_of REVIEWED
968_r:34 native_tokens
978_c:45 words CODE
978_r:36 words
979_r:35 clean
991_r:43 words_of
1003_r:41 voynich_words 'join'
""".strip().splitlines()


def project(key, spec, body):
    if spec[0] == "boundary":
        d = local(key)
        line = LABEL + body
        if key == "763_units":
            return [w for _, w, _ in d["parse"]([HEAD, line])[0].words]
        if key == "809_s":
            return d["Text"]([HEAD, line]).words
        if key == "840_g":
            return d["parse"]([line.replace("@P0>", "@Lz>")])[0]["f1r", 1][0].pieces
        if key == "872_g":
            return d["parse"]([line])[1]["f1r", 1][0].pieces
        raise ValueError(key)
    if spec[0].startswith("+"):
        return sensitivity(key, spec[0][1:], body)
    name, arg, take = (spec + ["-", "-"])[:3]
    env = local(key)
    args = [] if arg == "-" else [ast.literal_eval(arg) if arg.startswith("'") else env[arg]]
    if take == "cleaned":
        body, take = env["clean"](body), "0"
        if key == "908_r":
            body = body[1]
    got = env[name](body, *args)
    if take == "toks":
        got = got["toks"]
    if take == "flatten":
        got = [x for row in got for x in row]
    if key == "955_r":
        # The circular-text reader keeps the literal tag in the unbroken field.
        assert ("<$>" in body) == any("<$>" in w for w in got)
    if take.isdigit():
        got = got[int(take)]
    if take in ("str", "gap"):
        got = [w for w in re.split(r"[.,\s]+", got) if w and w != "GAP"]
    return got


# Code reads for loops embedded in a study, filters and imported legacy readers.
# Reference views are before the study's statistic, after locus and word admission.
READ = """

760_heads:33 sjsj P slots
093_094:66 sjsj L plain
726_lab:37 sjsj L slots
763_units:122 jjsj all plain
788_forms:44 sjsj GC slots
801_a:138 sjsj P plain
802_a:136 sjsj P plain
802_a:153 sjsj full slots
807_f:60 jjsj all plain
807_f:59 sjsj phrase plain
807_u:127 jjsj P pieces
808_o:142 jjsj all plain
808_o:149 sjsj P plain
809_i:83 sjsj P slots
895_p:28 sssj P plain
904_rep:19 sjsj L slots
904_rep:116 sjsj L slots
916_q:279 sssj P plain
942_h:41 sssj P plain
953_f:42 sssj P plain
918_pil:29 sssj full plain
930_f:51 sjsj GC slots
968_c:226 sssj f115r slots
968_c:228 ssjj f115r drop_comma
""".strip().splitlines()


FILE_READERS = """
nulls_hapax_confirm:22:P vx:36:P 130_133:17:P 162_169:20:P 294_cat:14:all 322_st:22:P 328_gap:20:P
409_lab:26:PRCL 435_zo:80:Lz 451_la:56:Lz 527_ring:23:L 790_phrase:22:phrase
877_r:38:full 944_r:28:P
"""


def reader(key, body):
    e = local(key)
    text = HEAD + "\n" + LABEL + body
    if key in ("435_zo", "451_la"):
        text = text.replace("@P0>", "@Lz>")
    e["open"] = lambda *a, **kw: io.StringIO(text)
    if key == "435_zo":
        return e["words"](ROOT)["f1r", 1]
    if key == "451_la":
        return next(iter(e["vlabels"](ROOT, {"Lz"})), [])
    if key == "nulls_hapax_confirm":
        return e["lines_from"](ROOT)[0][2]
    if key == "vx":
        e["REPO"] = ROOT
        return e["lines"]()[0]["words"]
    if key == "130_133":
        return e["zl_lines"](ROOT)[0][2]
    if key == "162_169":
        return e["raw_lines"](ROOT)[("f1r", 1)][1]
    if key == "294_cat":
        return e["loci"](ROOT)[0]["f1r"][0][1]
    if key in ("322_st", "328_gap"):
        return e["lines"](ROOT)[0][1 if key == "322_st" else 2]
    if key == "409_lab":
        return e["words"](ROOT)
    if key == "527_ring":
        return e["clean"](body)
    if key == "790_phrase":
        return e["load"](ROOT)[0][2][0]
    if key == "877_r":
        return e["read_cells"](SimpleNamespace(read_text=lambda **kw: text))[0]["A"][0][0]
    if key == "944_r":
        return e["parse"](ROOT)
    raise ValueError(key)


def register():
    for tag in WHOLE.split():
        key, ln = tag.split(":")
        scope = "all" if key[:3] in ("827", "828", "830", "831") else "P"
        if key == "918_run":
            scope = "full"
        yield key, ln, scope, "parse", "whole", []
    for tag in FILE_READERS.split():
        key, ln, scope = tag.split(":")
        yield key, ln, scope, "reader", "reader", []
    for item in DIRECT:
        tag, *spec = item.split()
        key, ln = tag.split(":")
        scope = {"840_g": "L", "872_g": "LP", "442_iv": "native", "810_reg": "register", "923_r": "PRCL",
                 "955_r": "Cc", "949_r": "interior", "978_r": "interior", "978_c": "interior",
                 "800_p": "full", "857_r": "para", "813_v": "phrase"}.get(key, "P")
        if key == "855_r" and spec[-1] == "'P'":
            scope = "full"
        yield key, ln, scope, " ".join(spec), "function", spec
    for item in VARIANTS.strip().splitlines():
        tag, option, scope = item.split()
        key, ln = tag.split(":")
        yield key, ln, scope, "option " + option, "function", ["+"+option]
    for item in READ:
        tag, code, scope, how = item.split()
        key, ln = tag.split(":")
        yield key, ln, scope, how, "read", code


def probe(key, mode, spec):
    if mode == "read":
        return spec
    def size(b):
        if mode == "whole":
            return lengths(key, HEAD + "\n" + LABEL + b)[0]
        if mode == "reader":
            return len(reader(key, b))
        return len(project(key, spec, b))
    n = size(PLAIN)
    assert n == 10, (key, n)
    code = ""
    for m in MARKS:
        b = BODY
        for k in MARKS:
            if m != k:
                b = b.replace(k, ".")
        assert size(b.replace(m, ".")) == n and size(b.replace(m, "")) == n - 1, key
        code += {n: "s", n - 1: "j"}.get(size(b), "d")
    assert size(BODY) == n - code.count("j"), (key, spec, code, size(BODY))
    return code


@lru_cache(None)
def records(ed, scope):
    lang, rows = {}, []
    for line in texts[ed].splitlines():
        h = re.match(r"<(f\w+)>\s*<!(.*)>", line)
        if h:
            lang[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = re.match(r"<(f\w+)\.(\d+),([@+*=~&/!]?)(\w+)>\s*(.*)", line)
        if not m:
            continue
        p, _, pre, kind, body = m.groups()
        info = lang.get(p, {})
        if info.get("L") not in ("A", "B"):
            continue
        if scope in ("P", "all", "phrase", "native", "Cc", "Lz") and not re.fullmatch(r"f\d+[rv]\d?", p):
            continue
        if scope in ("P", "all", "phrase", "PRCL", "L") and pre in ("/", "!"):
            continue
        if scope == "f115r" and p != "f115r":
            continue
        if scope == "register" and not re.fullmatch(r"f[0-9a-z]+", p):
            continue
        if scope == "phrase" and info.get("Q") == "T":
            continue
        if scope == "para" and pre not in list("@*+=&"):
            continue
        if scope == "interior" and "<%>" in body:
            continue
        if scope in ("Cc", "Lz") and kind != scope:
            continue
        if scope in ("PRCL", "L", "LP"):
            if kind[0] not in scope:
                continue
        elif scope not in ("all", "native", "register", "Cc", "Lz", "f115r") and kind[0] != "P":
            continue
        rows.append(("AB".index(info["L"]), body))
    return rows


def split_body(text, marks):
    for m in marks:
        text = text.replace(m, ".")
    return text


def by_reading(text, code, how):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    t = split_body(t, [m for m, c in zip(MARKS, code) if c == "s"])
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
    if code[2] == "j":
        t = t.replace(",", "")
    if how == "pieces":
        return len(t.split("."))
    if how == "plain":
        return sum(bool(re.fullmatch("[a-z]+", w)) for w in t.split("."))
    return sum(bool(w.strip()) for w in t.split("."))


def count(reg, code, ed, marks):
    key, ln, scope, how, mode, spec = reg
    if mode == "whole":
        return lengths(key, split_body(texts[ed], marks))
    if key == "790_phrase":
        e = local(key)
        e["MINW"] = 40
        try:
            e["open"] = lambda *a, **kw: io.StringIO(split_body(texts[ed], marks))
            pages = e["load"](ROOT)
            return [sum(len(w) for p, lang, rows in pages if lang == cell for w in rows)
                    for cell in "AB"]
        finally:
            e["MINW"] = 0
    totals = [0, 0]
    for i, text in records(ed, scope):
        b = split_body(text, marks)
        if mode == "reader":
            if key == "409_lab":
                m = local(key)
                m["open"] = lambda *a, **kw: io.StringIO(LABEL + b)
                n = len(m["words"](ROOT))
            elif key in ("527_ring", "435_zo", "451_la"):
                n = len(reader(key, b) or [])
            else:
                n = by_reading(b, code, "slots" if key == "162_169" else "plain")
        elif mode == "read":
            n = by_reading(b, code, how)
        else:
            ws = project(key, spec, b)
            n = len(ws[1:-1] if scope == "interior" else ws)
        totals[i] += n
    return totals


def changed(reg, code, marks, delta):
    """Compare local indices only when the token list or its plain-word projection is available."""
    key, ln, scope, how, mode, spec = reg
    if not marks:
        return [0]*4
    if mode == "read" and how not in ("plain", "pieces"):
        return [""]*4
    if key == "790_phrase":
        return [""]*4
    def words(b):
        if mode == "reader" and key in ("435_zo", "451_la", "409_lab", "527_ring", "162_169"):
            return reader(key, b) or []
        if mode == "function":
            ws = project(key, spec, b)
            return ws[1:-1] if scope == "interior" else ws
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", b)
        t = split_body(t, [m for m,c in zip(MARKS, code) if c == "s"])
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        return [w for w in t.split(".") if how == "pieces" or re.fullmatch("[a-z]+", w)]
    net, slots = [0]*4, [0]*4
    for z, ed in enumerate(texts):
        for i, t in records(ed, scope):
            if not any(m in t for m in marks):
                continue
            a, b = words(t), words(split_body(t, marks))
            net[2*z+i] += len(b) - len(a)
            slots[2*z+i] += sum(u != v for u, v in zip_longest(a, b, fillvalue=object()))
    assert net == delta, (key, marks, net, delta)
    return slots


def effects(reg, code):
    # Only internal marks can move the inventory. No locus has internal <$>.
    active = [m for m, c in zip(MARKS[:3], code) if c == "j"]
    delta = {m: [0]*4 for m in (*MARKS, "combined")}
    if not active:
        return [], delta
    def both(ms):
        return sum([count(reg, code, ed, ms) for ed in texts], [])
    base = both([])
    for m in active:
        delta[m] = [v-u for u, v in zip(base, both([m]))]
    delta["combined"] = delta[active[0]] if len(active) == 1 else [
        v-u for u, v in zip(base, both(active))]
    if reg[0] in ("974_z", "1003_r"):
        assert base == [10672, 22782, 10534, 22584], (reg, base)
        assert delta["combined"] == [522, 220, 547, 213], (reg, delta)
    return base, delta


def inputs(folder):
    docs = {ed: (folder / "ivtff" / (ed + "-n.txt")).read_text() for ed in ("ZL3b", "IT2a")}
    for ed, text in docs.items():
        assert not re.search(r"<\$>[^\n]*\S", text), ed
    return docs


# Explicit alternate conventions are kept apart from the ordinary reader.
VARIANTS = """809_s:67 fused-gap P
809_s:68 join P
810_reg:26 merge register
857_r:30 V4 para
857_r:37 V3 para
858_r:26 gapjoin full
870_r:27 naive full
890_r:58 join_commas P
891_r:22 commajoin P
892_r:21 comma_no P
895_l:20 join_commas P
906_r:63 join_commas P
907_r:41 comma_no P
909_r:48 drawing P
909_r:57 comma P
911_r:34 drawing P
911_r:44 comma P
924_r:46 comma_no full
925_pass:34 gaps P
925_pass:36 comma P
925_r:33 gaps P
925_r:43 comma P
945_p:10 gaps P
945_p:16 comma P
946_s:13 gap P
946_s:18 comma P
947_r:44 gap P
947_r:46 comma P
957_r:36 comma P
964_r:73 comma P
967_rec:48 gaps P
967_rec:57 comma P
"""


def sensitivity(key, opt, b):
    d = local(key)
    if key == "809_s":
        return d["Text"]([HEAD, LABEL + b], opt).words
    if key == "810_reg":
        return d["words_of"](b, opt)
    if key == "857_r":
        return d["parse_words"](b, opt)
    if key == "858_r":
        return d["words_of"](b, opt)
    if key == "870_r":
        return d["parse"](b, True)
    if key == "890_r":
        return d["words_of"](b.replace(",", ""))
    if key == "891_r":
        d["VAR"].add(opt)
        try:
            return d["clean_words"](b)
        finally:
            d["VAR"].clear()
    if key == "892_r":
        return d["words_of"](b, dict(d["PRIMARY"], comma_space=False))[0]
    if key == "895_l":
        pages = local("865_a")["parse"](HEAD + "\n" + LABEL + b.replace(",", ""))[0]
        return [w for page in pages["A"] for row in page for w in row]
    if key == "906_r":
        return d["split_words"](d["clean"](b), True)[0]
    if key == "907_r":
        return [w for w in d["clean"](b).split(".") if w]
    if key in ("909_r", "911_r", "964_r"):
        prev = d["OPT"][opt]
        d["OPT"][opt] = "join"
        try:
            return d["clean_words" if key == "964_r" else "tokens"](b)
        finally:
            d["OPT"][opt] = prev
    if key == "924_r":
        return d["words"](b, False)
    if key == "925_pass":
        return d["tokenize"](b, dict(d["CONV"], **{opt.rstrip("s")+"_split": False}))[0]
    if key == "925_r":
        return d["clean_text"](b, dict(d["CONV"], **{opt.rstrip("s"): "join"}))[0]
    if key == "945_p":
        return d["words_of"](b, dict(d["DEFAULT"], **{opt: "join"}))
    if key == "946_s":
        return d["parse"](b, dict(d["BASE"], **{opt: "join"}))
    if key == "947_r":
        return d["line_words"](b, **{opt: "join"})
    if key == "957_r":
        return d["parse_line"](b, dict(d["opt"], legible=True, comma="drop"))
    if key == "967_rec":
        return d["words_of"](b, dict(d["REVIEWED"], **{opt: False}))
    raise ValueError(key)


# Direct and transitive users of the named input stream. A script can have several
# inputs. The units here are reader implementations, not copies of import statements.
USERS = """
093_094 904_core
130_133 807_branches 904_core
162_169 851_gate 851_check
294_cat 807_findings 827_direction 828_direction 830_turnkind 866_gate
322_st 866_gate 873_gate
328_gap 802_audit 807_branches 860_gate 860_check 922_gate 982_smoke50 992_t395_slot_columns 998_f388 998_t375_final_forms_686ca25c 999_fold_linelevel
385_common 904_core 927_gate
435_zo 866_gate
451_la 866_gate
409_lab 807_units 840_gate 840_check 904_core
442_iv 802_audit 811_run 819_gate 824_gate 832_gate 833_gate 841_gate 841_check 847_gate 847_check 852_gate 852_check 853_gate 853_check 860_check 862_gate 866_gate 866_inventory 873_gate 874_gate 880_gate 882_gate 897_gate 898_gate 899_gate 900_gate 904_gate 919_score 926_probe 937_gate 941_gate 948_gate 950_gate 954_gate 956_gate 956_score 962_gate 1007_gate
527_ring 883_later 861_gate 861_check 904_repaired
726_lab 883_later 904_repaired
760_heads 801_audit 888_gate
763_units 807_branches 807_findings 807_units 809_map 866_inventory
788_forms 930_forms
790_phrase 883_later 805_strings 807_findings 813_variants 816_bar 816_pilot 824_gate
vx 807_branches 904_core
nulls_hapax_confirm 801_audit 822_wrap 926_probe 927_gate
800_p 800_after
806_t 817_spaces 823_reset 825_above 829_junction 835_clumps 839_check 842_clumps 854_carry 854_stability 829_after 835_chance 867_bframes 875_scale 866_gate 867_squeeze 875_head 881_order 901_edges 910_par 943_gate
807_b 807_findings 807_units
809_s 809_audit 809_map
810_reg 810_score 812_far 812_score
813_v 816_bar 822_wrap
817_s 823_reset 823_where 825_above 829_junction
824_g 824_audit 826_position
840_g 840_score 840_check 863_gate 904_repaired
859_s 864_curves
865_a 879_decomp 879_pilot_dec 895_lags 895_run 912_template 912_pilot_free 916_quota 921_burst 928_leftnbr 936_repeat 940_slot 942_hapax 951_run 953_fill 967_reference
913_a 935_same
918_run 932_run 933_run 938_run
979_r 988_run
""".strip().splitlines()


def consumers():
    lookup = {p.stem[1:]:p for p in FILES if p.suffix == ".py"}
    uses = defaultdict(set)
    for line in USERS:
        key, *items = line.split()
        uses[path(key)].update(lookup[t] for t in items)
    for p in FILES:
        if p.stem.startswith("t879_pilot_p") and ".load(" in source(p):
            uses[path("865_a")].add(p)
    for key in ("827", "828", "830", "831_sq", "834_m", "843_m", "848_b", "859_s"):
        uses[path(key)].add(lookup["866_gate"])
    return uses


def serialize(header, rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return out.getvalue()


def ledger(rev):
    return {row["id"]:row["finding_ids"] for row in csv.DictReader(io.StringIO(
        git("show", rev + ":tasks.csv")))}


def variant(how):
    return how.startswith("option ") or how in ("clean 'join_nofros'", "drop_comma")


def mark_counts():
    counts = {k:[0]*4 for k in MARKS}
    for j, doc in enumerate(texts.values()):
        meta = {}
        for line in doc.splitlines():
            h = re.match(r"<(f\w+)>\s*<!(.*)>", line)
            if h:
                meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("L")
            m = re.match(r"<(f\w+)\.[^>]+>\s*(.*)", line)
            if not m or meta.get(m[1]) not in ("A", "B"):
                continue
            body = re.sub(r"<!.*?>", "", m[2])
            for k in MARKS:
                counts[k][2*j+"AB".index(meta[m[1]])] += body.count(k)
    return [[k,*v] for k,v in counts.items()]


def analyze(folder, mutate):
    global texts
    texts = inputs(folder)
    uses = consumers()
    findings = ledger(SNAP)
    rows, inv, links, joint = [], [], [], []
    positions = []
    registry = list(register())
    # Fail if a benchmark reader stops matching the fixed toy.
    for key, expected in (("974_z", "jjsj"), ("865_a", "sssj"), ("894_r", "ssss")):
        reg = next(row for row in registry if row[0] == key)
        got = probe(key, *reg[-2:])
        if mutate and key == "974_z":
            got = "s" + got[1:]
        if got != expected:
            raise SystemExit(f"{path(key).name} fixture class mismatch: {got} != {expected}")
    owners = {path(reg[0]) for reg in registry}
    assert set(uses) <= owners
    assert len(FROZEN) == 462 and len(FILES) == 474
    assert len(texts) == 2 and sum(doc.count("<$>") for doc in texts.values()) == 1512
    assert all(p in FILES or p in uses for p in owners)
    ids = {}
    for p in sorted(owners):
        ids[p] = set()
        for q in [p] + sorted(uses[p]):
            if q in FILES:
                ids[p].update(findings.get(task(q), "").split())
            if q != p:
                links.append([q.name, p.name, task(q), findings.get(task(q), "")])
    for p in FILES:
        note = []
        if p in owners:
            note.append("parser")
        upstream = sorted(q.name for q in uses if p in uses[q])
        if upstream:
            note.append("consumer")
        if not note:
            note.append(other(p))
        inv.append([p.name, task(p), " ".join(note), " ".join(upstream),
                    findings.get(task(p), ""), "later" if p in LATE else "frozen"])
    for reg in registry:
        k, ln, scope, how, mode, spec = reg
        p = path(k)
        evidence = source(p).splitlines()[int(ln)-1].strip()
        assert evidence, (p, ln)
        code = probe(k, mode, spec)
        assert set(code) <= set(NAMES)
        base, delta = effects(reg, code)
        method = "read" if mode == "read" else "fixture"
        group = "option" if variant(how) else "reader"
        when = "shared" if p not in FILES else "later" if p in LATE else "frozen"
        details = [method, f"{p.name}:{ln}", scope, how, group, when]
        for m, c in zip(MARKS, code):
            rows.append([p.name, m, NAMES[c], *details, *delta[m], " ".join(sorted(ids[p]))])
        for m in (*MARKS, "combined"):
            active = [k for k, c in zip(MARKS[:3], code) if c == "j" and m in (k, "combined")]
            if active:
                slot = changed(reg, code, active, delta[m])
                shares = [f"{100*n/d:.5f}" if d else "" for n, d in zip(delta[m], base)]
                positions.append([p.name, how, m, *delta[m], *shares, *slot])
        joint.append([p.name, code, *details, *delta["combined"], *(base or [""]*4),
                      " ".join(sorted(ids[p]))])
    header = ["method", "file:line", "frame", "path", "role", "snapshot"]
    files = {
        "positions.csv":serialize(["script", "path", "mark", *CELLS, *["pct_"+c for c in CELLS],
                                   *["different_"+c for c in CELLS]], positions),
        "marks.csv":serialize(["mark", *CELLS], mark_counts()),
        "census.csv":serialize(["script", "mark", "treatment", *header, *CELLS, "findings"], rows),
        "combined.csv":serialize(["script", "code", *header, *CELLS,
                                  *["base_"+c for c in CELLS], "findings"], joint),
        "consumers.csv":serialize(["consumer", "reader", "task", "findings"], links),
        "inventory.csv":serialize(["script", "task", "role", "readers", "findings", "snapshot"], inv)
    }
    return files


def other(p):
    n = int(task(p)[1:])
    if n in (814, 815, 844, 845, 963, 966, 969, 983, 986, 989, 1001):
        return "outside transcription audit"
    if p.suffix != ".py":
        return "launcher or data"
    if "graph" in p.name:
        return "graph"
    if n in (856, 885, 886, 893, 914, 934, 939, 952, 965, 975):
        return "metadata, length or first glyph only"
    if n in (821, 822, 866, 883, 903, 904, 926):
        return "audit or replay driver"
    if n == 884:
        return "ordinary text control"
    return "helper, downstream or no IVTFF tokenization"


def summary(files):
    table = list(csv.DictReader(io.StringIO(files["combined.csv"])))
    groups = []
    for name, rows in [
            ("Frozen including shared readers", [r for r in table if r["snapshot"] != "later"]),
            ("Later additions", [r for r in table if r["snapshot"] == "later"]),
            ("Full range including shared readers", table),
            ("Full range excluding explicit options", [r for r in table if r["role"] == "reader"]),
            ("In range only", [r for r in table if r["snapshot"] != "shared"])]:
        def number(test):
            return len({r["script"] for r in rows if test(r)})
        groups.append([name, number(lambda r: True), number(lambda r: "j" in r["code"]),
                       number(lambda r: "j" in r["code"][:3]),
                       number(lambda r: "j" in r["code"][:2]),
                       number(lambda r: r["code"][2] == "j"),
                       number(lambda r: any(int(r[c]) for c in CELLS))])
    files["summary.csv"] = serialize(["scope", "parsers", "literal", "drawing_or_comma",
                                      "drawing", "comma", "nonzero"], groups)
    results = defaultdict(lambda: defaultdict(set))
    for row in table:
        if "j" not in row["code"]:
            continue
        status = "option" if row["role"] == "option" else (
            "dollar only" if "j" not in row["code"][:3] else
            "nonzero" if any(int(row[c]) for c in CELLS) else "zero in A/B")
        for f in row["findings"].split():
            results[f][status].add(row["script"])
    categories = ["nonzero", "zero in A/B", "dollar only", "option"]
    files["exposure.csv"] = serialize(["finding", *categories],
        [[f, *[" ".join(sorted(results[f][c])) for c in categories]]
         for f in sorted(results, key=lambda f: int(f[1:]))])
    return groups


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path, help="directory containing ivtff/")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--mutate", action="store_true")
    args = ap.parse_args()
    files = analyze(args.data, args.mutate)
    groups = summary(files)
    print("refuted" if groups[0][2] > 10 else "supported")
    for name, text in files.items():
        if args.verify:
            if (R/name).read_bytes() != text.encode():
                raise SystemExit("replay mismatch in " + name)
        else:
            (R/name).write_bytes(text.encode())
    print(files["summary.csv"], end="")


if __name__ == "__main__":
    main()

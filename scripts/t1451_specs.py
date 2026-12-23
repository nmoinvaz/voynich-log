"""T1451 reader table: how each reader's parser is run, or how it is transcribed from its source."""
import re
from pathlib import Path
from collections import Counter

LOC = re.compile(r"<(f\w+)\.\d+[a-z]?,[@+*=&~/!-]?(\w)(\w?)[^>]*>\s*(.*)")
AZ = re.compile(r"[a-z]+")
R = {}


def reader(name, cite, frame="P", method="run", shared=False, later=False, note="", post=False):
    def add(fn):
        configs = fn() if fn.__code__.co_argcount == 0 else {"default": fn}
        R[name] = dict(cite=cite, frame=frame, method=method, shared=shared, later=later,
                       configs=configs, note=note, post=post)
        return fn
    return add


def bodies(c, frame="P", ab=False):
    lang = {}
    for s in c.lines:
        h = re.match(r"<(f\w+)>\s*<!(.*)>", s)
        if h:
            v = re.search(r"\$L=(\w)", h[2])
            lang[h[1]] = v[1] if v else None
            continue
        m = LOC.match(s)
        if m and (frame == "all" or (m[2] + m[3]).startswith(frame)):
            yield m[4]


def per_line(f, frame="P"):
    return lambda m, c: sum(len(f(m, t)) for t in bodies(c, frame))


def az(words):
    return [w for w in words if AZ.fullmatch(w)]


def nested(x):
    """number of word strings in nested lists of lines"""
    if isinstance(x, dict):
        return sum(map(nested, x.values()))
    return len(x)


def line(name, cite, f, frame="P", opts=(), **kw):
    def configs():
        out = {"default": per_line(f, frame)}
        for label, g in opts:
            out[label] = per_line(g, frame)
        return out
    reader(name, cite, frame, **kw)(configs)


def withopt(opt_name, **change):
    """run f(m, t) with entries of the module's option dict replaced"""
    def wrap(f):
        def g(m, t):
            d = getattr(m, opt_name)
            old = dict(d)
            d.update(change)
            try:
                return f(m, t)
            finally:
                d.clear()
                d.update(old)
        return g
    return wrap


def sub_brackets(t):
    return re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)


def standard(t, comma=".", gap=".", braces=True):
    """the common inline cleanup: first alternative, <-> to a space, tags deleted"""
    t = sub_brackets(t).replace("<->", gap)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1" if braces else "", t)
    return t.replace(",", comma)


# range readers
line("t800_padding", "scripts/t800_padding.py:28-32", lambda m, t: m.split(t))


@reader("t801_audit", "scripts/t801_audit.py:135-138", method="read")
def _(m, c):
    return sum(len(az(standard(t).split("."))) for t in bodies(c))


line("t806_tie", "scripts/t806_tie.py:30-41", lambda m, t: m.parse(t))
line("t807_branches", "scripts/t807_branches.py:48-50", lambda m, t: az(m.cleaned(m.choose(t)).split(".")))
line("t807_findings", "scripts/t807_findings.py:57-61",
     lambda m, t: az(standard(t, gap=".").split(".")), method="read", note="para path")


@reader("t807_units", "scripts/t807_units.py:127-128", method="read")
def _(m, c):
    return sum(len([w for w in re.split("[.,]", re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", sub_brackets(t)))) if w])
               for t in bodies(c))


@reader("t808_order", "scripts/t808_order.py:141-149", method="read")
def _(m, c):
    return sum(len(az(standard(t, gap=".").split("."))) for t in bodies(c))


reader("t809_independent", "scripts/t809_independent.py:82-95")(
    lambda m, c: len(m.load(c.path)[2]))


@reader("t809_slots", "scripts/t809_slots.py:64-97")
def _():
    return {k: (lambda mode: lambda m, c: len(m.Text(c.lines, mode).words))(v)
            for k, v in (("default", "plain"), ("option fused-gap", "fused-gap"), ("option join", "join"))}


@reader("t810_register", "scripts/t810_register.py:23-28")
def _():
    out = {"default": per_line(lambda m, t: m.words_of(t, "base"))}
    out["option merge"] = per_line(lambda m, t: m.words_of(t, "merge"))
    return out


line("t813_variants", "scripts/t813_variants.py:42-51",
     lambda m, t: [w for r in m.runs(t, "all") for w in r])
reader("t815_gate", "scripts/t815_gate.py:38-56")(
    lambda m, c: sum(len(r["words"]) for r in m.transcript(c.path)[2]))
line("t817_spaces", "scripts/t817_spaces.py:20-30", lambda m, t: m.parse(t))
line("t824_gate", "scripts/t824_gate.py:57-62", lambda m, t: [w for w in m.offsets(t)[1] if w])


def _textparse(name, cite, count):
    reader(name, cite)(lambda m, c: count(m.parse(c.text)))


for _n, _c in (("t827_direction", "26-36"), ("t828_direction", "26-36"), ("t830_turnkind", "27-37")):
    _textparse(_n, f"scripts/{_n}.py:{_c}", lambda r: sum(len(ws) for v in r[0].values() for _, ws, _ in v))
_textparse("t831_squares", "scripts/t831_squares.py:23-32", len)
for _n, _c in (("t834_menzerath", "26-44"), ("t843_menzerath", "28-46")):
    _textparse(_n, f"scripts/{_n}.py:{_c}", lambda r: sum(len(w) for p in r for w in p["lines"]))


@reader("t840_gate", "scripts/t840_gate.py:50-72", frame="L")
def _(m, c):
    labels = m.parse(c.lines, [], True)[0]
    return sum(len(x.pieces) for v in labels.values() for x in v)


_textparse("t848_brevity", "scripts/t848_brevity.py:38-47", lambda r: sum(map(len, r.values())))


@reader("t855_recount", "scripts/t855_recount.py:20-29")
def _():
    return {("default" if v == "split" else "option " + v):
            (lambda v: per_line(lambda m, t: m.clean(t, v)))(v) for v in ("split", "join", "comma_keep")}


line("t857_recount", "scripts/t857_recount.py:28-44", lambda m, t: m.parse_words(t, ""),
     opts=[("option V4", lambda m, t: m.parse_words(t, "V4")), ("option V8", lambda m, t: m.parse_words(t, "V8"))])
line("t858_recount", "scripts/t858_recount.py:23-34", lambda m, t: m.words_of(t, "base"),
     opts=[("option gapjoin", lambda m, t: m.words_of(t, "gapjoin"))])
_textparse("t859_surprisal", "scripts/t859_surprisal.py:38-48", lambda r: sum(len(v[0]) for v in r.values()))
_textparse("t865_alternation", "scripts/t865_alternation.py:31-42",
           lambda r: sum(len(x) for v in r[0].values() for p in v for x in p))
line("t868_recount", "scripts/t868_recount.py:15-20",
     lambda m, t: [w for w in re.split(r"[.,\s]+", m.clean(t)) if w], "L")
line("t869_recount", "scripts/t869_recount.py:42-49", lambda m, t: m.words_stated(t),
     opts=[("option tilde", lambda m, t: m.words_stated(t, "space"))])
line("t870_recount", "scripts/t870_recount.py:24-35", lambda m, t: m.parse(t),
     opts=[("option naive", lambda m, t: m.parse(t, True))])
line("t871_recount", "scripts/t871_recount.py:31-40", lambda m, t: m.words(t))


@reader("t872_gate", "scripts/t872_gate.py:39-51", frame="L")
def _(m, c):
    return sum(len([w for w in re.split("[.,]", re.sub(r"<[^>]*>", "", re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", re.sub(r"<!.*?>", "", t))
                    .replace("<->", ".").replace("<~>", ".").replace("{", "").replace("}", ""))) if w])
               for t in bodies(c, "L"))


R["t872_gate"]["method"] = "read"
reader("t877_recount", "scripts/t877_recount.py:38-43")(
    lambda m, c: sum(len(w) for v in m.read_cells(Path(c.path))[0].values() for p in v for w in p))
line("t878_recount", "scripts/t878_recount.py:28-33", lambda m, t: m.words_of(t))
line("t889_order", "scripts/t889_order.py:18-22", lambda m, t: m.words(t))
line("t890_pilot", "scripts/t890_pilot.py:13-18", lambda m, t: m.words_of(t))
line("t890_run", "scripts/t890_run.py:43-58", lambda m, t: m.words_of(t),
     opts=[("option join_commas", lambda m, t: m.words_of(t.replace(",", "")))])


def commajoin(on):
    def f(m, t):
        old = m.VAR
        m.VAR = {"commajoin"} if on else set()
        try:
            return m.clean_words(t)
        finally:
            m.VAR = old
    return f


line("t891_recount", "scripts/t891_recount.py:19-29", commajoin(False), opts=[("option commajoin", commajoin(True))])


@reader("t892_recount", "scripts/t892_recount.py:19-32")
def _():
    f = lambda ch: per_line(lambda m, t: m.words_of(t, dict(m.PRIMARY, **ch))[0])
    return {"default": f({}), "option comma": f(dict(comma_space=False))}


line("t895_pilot", "scripts/t895_pilot.py:28-31", lambda m, t: az(standard(t.replace("<~>", ".")).split(".")),
     method="read")
line("t896_restart", "scripts/t896_restart.py:24-36", lambda m, t: m.tokens(t))
line("t902_corebreak", "scripts/t902_corebreak.py:36-45", lambda m, t: m.words(t))


@reader("t904_repaired", "scripts/t904_repaired.py:18-21,116-118", frame="L", method="read")
def _(m, c):
    return sum(len([w for w in standard(t).split(".") if w]) for t in bodies(c, "L"))


line("t905_recount", "scripts/t905_recount.py:22-37", lambda m, t: m.tokens(t, dict(alt="first", brace="inner")))
line("t906_recount", "scripts/t906_recount.py:22-33,59-76", lambda m, t: m.split_words(m.clean(t), False)[0],
     opts=[("option join_commas", lambda m, t: m.split_words(m.clean(t), True)[0])])


def words907(comma):
    return lambda m, t: [w for w in re.split(r"[.,]" if comma else r"[.]", m.clean(t, comma_split=comma)) if w]


line("t907_recount", "scripts/t907_recount.py:28-44", words907(True), opts=[("option comma_split", words907(False))])
line("t908_recount", "scripts/t908_recount.py:15-30", lambda m, t: m.split_words(m.clean(t)[1])[0])


def opt_tokens(name, cite, drawing="drawing"):
    line(name, cite, lambda m, t: m.tokens(t),
         opts=[("option drawing join", withopt("OPT", **{drawing: "join"})(lambda m, t: m.tokens(t))),
               ("option comma join", withopt("OPT", comma="join")(lambda m, t: m.tokens(t)))])


opt_tokens("t909_recount", "scripts/t909_recount.py:43-68")
opt_tokens("t911_recount", "scripts/t911_recount.py:30-52")
line("t913_above", "scripts/t913_above.py:21-25", lambda m, t: m.words(t))


@reader("t914_recount", "scripts/t914_recount.py:32-59", method="read",
        note="keeps one glyph class of the first word; gap marks become spaces, <$> deleted")
def _(m, c):
    return None


line("t915_recount", "scripts/t915_recount.py:53-85", lambda m, t: m.words_gaps(t)[0])
reader("t916_quota", "scripts/t916_quota.py:272-282")(
    lambda m, c: (lambda r: sum(len(ws) for v in r.values() for p in v for ws, _ in p))(m.parse_flags(c.text)))


@reader("t918_pilot", "scripts/t918_pilot.py:29-31")
def _(m, c):
    m.DL = str(c.dl)
    return sum(len(w) for L in "AB" for _, w in m.margins(c.name, L))


_textparse("t918_run", "scripts/t918_run.py:35-48", lambda r: sum(map(len, r[1].values())))
line("t920_recount", "scripts/t920_recount.py:56-77", lambda m, t: m.tokens_of(t)[0])
line("t923_recount", "scripts/t923_recount.py:28-36", lambda m, t: m.clean(t, m.A),
     opts=[("option tilde join", lambda m, t: m.clean(t, m.B))])
line("t924_recount", "scripts/t924_recount.py:39-47,77-82", lambda m, t: az(m.words(t, True, True, True)),
     opts=[("option V3 comma", lambda m, t: az(m.words(t, False)))])


def tok925(**kw):
    return lambda m, t: m.tokenize(t, dict(m.CONV, **kw))[0]


line("t925_pass2", "scripts/t925_pass2.py:24-48", tok925(),
     opts=[("option gap_split", tok925(gap_split=False)), ("option comma_split", tok925(comma_split=False))])


def clean925(**kw):
    return lambda m, t: m.clean_text(t, dict(m.CONV, **kw))[0]


line("t925_recount", "scripts/t925_recount.py:28-45", clean925(),
     opts=[("option gap", clean925(gap="join")), ("option comma", clean925(comma="join"))])


@reader("t930_forms", "scripts/t930_forms.py:49-53", method="read")
def _(m, c):
    return sum(len([w for w in re.split(r"[.,\s]+", re.sub(r"[{}']", "", re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1",
               re.sub(r"<[%$~]>", "", re.sub(r"<!.*?>", "", t)).replace("<->", ".")))) if w]) for t in bodies(c))


reader("t942_hapax", "scripts/t942_hapax.py:33-47")(
    lambda m, c: sum(len(ws) for v in m.parse_para(c.text).values() for p in v for _, ws in p))


@reader("t944_recount", "scripts/t944_recount.py:16-37")
def _():
    return {"default": lambda m, c: len(m.parse(c.path)), "option code": lambda m, c: len(m.parse(c.path, "code"))}


def words945(**kw):
    def f(m, t):
        o = dict(gaps="space", branch=0, apos="drop", comma="space", bad="drop")
        o.update(kw)
        return m.words_of(t, o)
    return f


line("t945_parse", "scripts/t945_parse.py:8-27", words945(),
     opts=[("option gaps", words945(gaps="join")), ("option comma", words945(comma="join"))])
line("t946_recount", "scripts/t946_recount.py:35-41", lambda m, t: m.words_adopted(t),
     opts=[("path plan only", lambda m, t: m.words_plan_only(t))])


def sens946(**kw):
    return lambda m, t: m.parse(t, dict(dict(gap="space", comma="space", brk="first", bad="drop"), **kw))


line("t946_sensitivity", "scripts/t946_sensitivity.py:11-28", sens946(),
     opts=[("option gap", sens946(gap="join")), ("option comma", sens946(comma="join"))])
line("t947_recount", "scripts/t947_recount.py:42-60", lambda m, t: m.line_words(t),
     opts=[("option gap", lambda m, t: m.line_words(t, gap="join")),
           ("option comma", lambda m, t: m.line_words(t, comma="join"))])
line("t949_run", "scripts/t949_run.py:32-37", lambda m, t: m.clean(t))
reader("t953_fill", "scripts/t953_fill.py:33-50")(
    lambda m, c: sum(len(x[2]) for v in m.parse_lines(c.text).values() for pg in v for para in pg for x in para))
line("t955_recount", "scripts/t955_recount.py:61-81", lambda m, t: m.tokens(t),
     opts=[("option tags keep", withopt("OPT", tags="keep")(lambda m, t: m.tokens(t)))])
line("t961_recount", "scripts/t961_recount.py:42-72", lambda m, t: m.parse_text(t)["toks"])
line("t964_recount", "scripts/t964_recount.py:59-77", lambda m, t: m.clean_words(t),
     opts=[("option comma join", withopt("OPT", comma="join")(lambda m, t: m.clean_words(t)))])


def words967(**kw):
    return lambda m, t: m.words_of(t, dict(m.DEFAULTS, **kw))


line("t967_recount", "scripts/t967_recount.py:46-62", words967(),
     opts=[("option gaps", words967(gaps=False)), ("option comma", words967(comma=False))])
line("t968_recount", "scripts/t968_recount.py:31-37", lambda m, t: m.native_tokens(t))
_textparse("t974_zipfshape", "scripts/t974_zipfshape.py:33-42",
           lambda r: sum(len(p) for v in r.values() for p in v))


@reader("t978_compare", "scripts/t978_compare.py:44-52")
def _():
    base = dict(any_count=False, keep_apostrophe=False, space_ignored=False, all_tags=True,
                bare_bracket=False, comment_free_opener=True)
    f = lambda o: per_line(lambda m, t: m.words(t, o))
    return {"default": f(base), "option all_tags": f(dict(base, all_tags=False))}


line("t978_recount", "scripts/t978_recount.py:32-39", lambda m, t: m.words(t))
line("t979_run", "scripts/t979_run.py:34-39", lambda m, t: m.clean(t))
line("t991_recount", "scripts/t991_recount.py:41-47", lambda m, t: m.words_of(t))
line("t1003_recount", "scripts/t1003_recount.py:39-46", lambda m, t: m.voynich_words(t, set()), "all",
     opts=[("option join", lambda m, t: m.voynich_words(t, {"join"}))])
line("t894_recount", "scripts/t894_recount.py:35-43", lambda m, t: m.clean_split(t)[0])

# later additions
line("t957_examples", "scripts/t957_examples.py:9-15", lambda m, t: m.words(t), later=True,
     opts=[("option comma", lambda m, t: m.words(t, False))])


def cv957(name):
    return lambda m, t: m.parse_line(t, m.CONVENTIONS[name])


line("t957_recount", "scripts/t957_recount.py:26-42", cv957("rev"), later=True,
     opts=[("option comma drop", cv957("v_comma_drop"))])


def o958(**kw):
    return lambda m, t: m.parse_text(t, dict(m.BASE, **kw))


line("t958_recount", "scripts/t958_recount.py:29-52", o958(), later=True)
line("t960_recount", "scripts/t960_recount.py:41-54", lambda m, t: m.tokens(t, m.CONV["reviewed"]), later=True,
     opts=[("option gap join", lambda m, t: m.tokens(t, dict(m.CONV["reviewed"], gap="join"))),
           ("option no comma split", lambda m, t: m.tokens(t, dict(m.CONV["reviewed"], tok_split=".")))])


# shared readers reached from the range
def shared(name, cite, frame="P", method="run", **kw):
    return reader(name, cite, frame, method, shared=True, **kw)


def repo_call(m, c):
    """point a module's repository globals at the case folder"""
    vx = __import__("vx")
    vx.setup(c.repo, c.dl)


shared("chant_match", "scripts/chant_match.py:28-39")(lambda m, c: sum(len(w) for _, w in m.voynich_lines(c.path)))


shared("fold", "scripts/fold.py:26-45")(
    lambda m, c: (setattr(m, "R", str(c.repo) + "/"), sum(len(w) for p in m.voynich() for w in p))[1])


shared("nulls_hapax_confirm", "scripts/nulls_hapax_confirm.py:14-30")(
    lambda m, c: sum(len(r[2]) for r in m.lines_from(c.path)))


@shared("repeat_screen", "scripts/repeat_screen.py:66-79")
def _(m, c):
    m.REPO = c.repo
    return sum(map(len, m.voynich_by_language().values()))


@shared("t072_uncertain", "scripts/t072_uncertain.py:23-30", method="read")
def _(m, c):
    return sum(len(az(re.split(r"[.,]", re.sub(r"<[^>]*>|\{[^}]*\}", "", sub_brackets(t).replace("<->", "."))))) for t in bodies(c))


@shared("t086_087_line_shape", "scripts/t086_087_line_shape.py:12-24")
def _(m, c):
    repo_call(m, c)
    return sum(len(w) for _, _, w in m.rows())


@shared("t088_labels", "scripts/t088_labels.py:12-16", frame="L", method="read")
def _(m, c):
    return sum(len(az(re.sub(r"<[^>]*>|\{[^}]*\}", "", sub_brackets(t).replace("<->", ".")).replace(",", ".").split(".")))
               for t in bodies(c, "L"))


shared("t127_129_092", "scripts/t127_129_092.py:32-45")(lambda m, c: sum(len(r[2]) for r in m.para_lines(c.repo)))
shared("t130_133", "scripts/t130_133.py:9-22")(lambda m, c: sum(len(r[2]) for r in m.zl_lines(c.repo)))
shared("t162_169", "scripts/t162_169.py:14-25")(
    lambda m, c: sum(len(v[1]) for v in m.raw_lines(c.path).values()))
shared("t201_205", "scripts/t201_205.py:163-173")(
    lambda m, c: sum(map(len, m.zl_fixed_by_language(c.repo).values())))
shared("t294_catchwords", "scripts/t294_catchwords.py:7-18", frame="all")(
    lambda m, c: sum(len(ws) for v in m.loci(c.repo)[0].values() for _, ws in v))
shared("t322_stacked_margin", "scripts/t322_stacked_margin.py:15-27")(
    lambda m, c: (repo_call(m, c), sum(len(r[1]) for r in m.lines(c.path)))[1])
shared("t328_gap_junction", "scripts/t328_gap_junction.py:12-30")(
    lambda m, c: (repo_call(m, c), sum(len(r[2]) for r in m.lines(c.path)))[1])
shared("t338_339", "scripts/t338_339.py:18-45")(
    lambda m, c: (repo_call(m, c), sum(len(r[2]) for r in m.flagged_rows(c.repo)))[1])


@shared("t385_common", "scripts/t385_common.py:20-22")
def _(m, c):
    return sum(len(az(m._clean(t).split("."))) for t in bodies(c))


shared("t409_label_closers", "scripts/t409_label_closers.py:20-32", frame="all")(
    lambda m, c: len(m.words(c.path)))
@shared("t414_load", "scripts/t414_load.py:20-33")
def _():
    def f(variant):
        def g(m, c):
            repo_call(m, c)
            m.FILES[variant] = "ZL3b-n.txt" if c.name == "ZL3b" else "IT2a-n.txt"
            return sum(len(r[2]) for r in m.lines_any(c.repo, variant))
        return g
    return {"default": f("ZL"), "option ZL-join": f("ZL-join")}


shared("t418c_short_line_end", "scripts/t418c_short_line_end.py:33-56")(
    lambda m, c: (repo_call(m, c), sum(len(r["toks"]) for r in m.full_lines(c.path)))[1])
shared("t434_load", "scripts/t434_load.py:17-41")(
    lambda m, c: (repo_call(m, c), sum(len(r["words"]) for r in m.vlines(c.repo, "ZL")))[1])
shared("t435_zodiac_room", "scripts/t435_zodiac_room.py:75-83", frame="Lz")(
    lambda m, c: sum(map(len, m.words(c.path).values())))


@shared("t442_ivtff", "scripts/t442_ivtff.py:22-55")
def _(m, c):
    return sum(len(m.tokens(t)[0]) for t in bodies(c, "all"))


@shared("t451_label_names", "scripts/t451_label_names.py:50-66", frame="L")
def _():
    def f(split):
        def g(m, c):
            repo_call(m, c)
            return sum(map(len, m.vlabels(c.path, {"Lz", "L0", "Ls", "Ln", "Lf", "La", "Lc", "Lp", "Lt", "Lx"}, split)))
        return g
    return {"default": f(False), "option comma_splits": f(True)}


@shared("t527_ring_label_order", "scripts/t527_ring_label_order.py:20-26", frame="L")
def _(m, c):
    return sum(len(az(standard(t).split("."))) for t in bodies(c, "L"))


R["t527_ring_label_order"]["method"] = "read"
shared("t621_forms", "scripts/t621_forms.py:17-35")(
    lambda m, c: (repo_call(m, c), sum(len(r[2]) for r in m.read(c.lines)))[1])
line("t729_marks", "scripts/t729_marks.py:20-23", lambda m, t: m.words(t), shared=True)


@shared("t732_transfer", "scripts/t732_transfer.py:33-64")
def _(m, c):
    repo_call(m, c)
    return sum(len(r["words"]) for r in m.zl_records(c.path))


@shared("t742_pairs", "scripts/t742_pairs.py:52-80")
def _(m, c):
    out = m.read_records(c.path, None)
    return sum(len(r["toks"]) for r in out)


shared("t760_heads", "scripts/t760_heads.py:30-35", method="read",
       note="first word of each paragraph line")(lambda m, c: None)


@shared("t762_rerun", "scripts/t762_rerun.py:53-83")
def _(m, c):
    repo_call(m, c)
    return sum(len(r[2]) for r in m.loader("logged")(c.path))


shared("t763_units", "scripts/t763_units.py:31-60")(
    lambda m, c: sum(len(r.words) for r in m.parse(c.lines)))
shared("t790_phrase", "scripts/t790_phrase.py:14-27")(
    lambda m, c: sum(len(w) for _, _, ls in m.load(c.path) for w in ls))


@shared("t793_gaps", "scripts/t793_gaps.py:32-50")
def _(m, c):
    return sum(len(m.parse(t)[0]) for t in bodies(c))


shared("vx", "scripts/vx.py:27-41")(lambda m, c: (repo_call(m, c), sum(len(r["words"]) for r in m.lines()))[1])


# added after T1017's census was opened; reported apart from the blind census
def post(name, cite, frame="P", method="read", **kw):
    return reader(name, cite, frame, method, post=True, **kw)


def count_az(frame, f):
    return lambda m, c: sum(len(az(f(t))) for t in bodies(c, frame))


post("t763_units#catchwords", "scripts/t763_units.py:122-125", frame="all", shared=True)(
    count_az("all", lambda t: re.split("[.,]", re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", sub_brackets(t))))))
post("t807_findings#foot", "scripts/t807_findings.py:57-61", frame="all")(
    count_az("all", lambda t: standard(t, gap="<->").split(".")))
post("t808_order#readable", "scripts/t808_order.py:141-143", frame="all",
     note="feeds a page flag, not a count")(count_az("all", lambda t: standard(t, gap="<->").split(".")))
line("t857_recount#V3", "scripts/t857_recount.py:37", lambda m, t: m.parse_words(t, "V3"), post=True)
post("t093_094_145_146_148", "scripts/t093_094_145_146_148.py:62-68", frame="L", method="run", shared=True)(
    lambda m, c: (repo_call(m, c), len(m.label_words()))[1])
post("t726_labels", "scripts/t726_labels.py:35-42", frame="L", shared=True, note="first word only")(
    lambda m, c: None)


def gc_words(t):
    t = re.sub(r"<[%$~]>", "", re.sub(r"<!.*?>", "", t)).replace("<->", ".")
    return [w for w in re.split(r"[.,\s]+", re.sub(r"[{}']", "", re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t))) if w]


post("t788_forms", "scripts/t788_forms.py:42-46", shared=True)(
    lambda m, c: sum(len(gc_words(t)) for t in bodies(c)))
post("t802_audit", "scripts/t802_audit.py:136-139,153-156")(
    count_az("P", lambda t: standard(t, gap=".GAP.").split(".")))


@post("t968_compare", "scripts/t968_compare.py:225-229")
def _():
    def f(seps):
        def g(m, c):
            return sum(len([p for p in re.split(seps, re.sub(r"<[^>]*>|[{}\s]", "", re.sub(r"<->|<~>", ".",
                        re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", re.sub(r"<!.*?>", "", t))))) if p])
                       for t in bodies(c, "all"))
        return g
    return {"default": f(r"[.,]"), "option drop_comma": f(r"\.")}


@post("t895_lags", "scripts/t895_lags.py:18-25", method="run")
def _():
    def f(m, c):
        text = re.sub(r"(?m)^(<f[^>]*\.\d+,[^>]*>)(.*)$", lambda x: x[1] + x[2].replace(",", ""), c.text)
        pages = m.R.T865.parse(text)[0]
        return sum(len(line) for L in ("A", "B") for page in pages[L] for line in page)
    return {"option join_commas": f}

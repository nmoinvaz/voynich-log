"""Exercise the word-boundary operations in the frozen local IVTFF loaders."""
import ast
import importlib
from tempfile import TemporaryDirectory
from collections import defaultdict
import csv
import io
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "results/t866"
SHORT = "294 322 390 413e 432 432b 435 451 468 481 569 757 785 796 827 828 830 831 834 835 842 843 848 859".split()
PROBES = ("a<->b", "a.<->b", "a<~>b")
SKIP = {"t468_clean": "HTML/templates", "t481_sworn": "HTML", "t558_it2a_split": "comma rewrite",
        "t734_rows": "comma rewrite", "t757_edits": "comma rewrite", "t785_rerun": "patch strings",
        "t796_rerun": "patch strings", "t390_star_labels": "decoding excluded",
        "t382_f116v_cribs": "decoding excluded", "t815_gate": "decoding excluded",
        "t476_key_order": "decoding excluded"}
STREAM = {"t413e": "character positions", "t569": "letter stream", "t757": "comma count",
          "t432": "Lz glyph count", "t432b": "label glyph count", "t840_check": "letter stream"}
STOP = {"t827", "t830", "t834", "t859"}
NO_ZL = {"t088", "t093", "t434f", "t456_gates", "t527", "t726", "t734", "t781", "t788",
         "t791", "t840", "t434_load.vlabels", "t779_lead.words_of"}


def check(cond, msg):
    if not cond:
        raise ValueError(msg)


def save(name, header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    path = OUT/(name+".csv")
    if "--verify" in sys.argv:
        check(path.read_bytes() == buf.getvalue().encode(), name)
    else:
        path.write_bytes(buf.getvalue().encode())


def relevant(n):
    if not isinstance(n,ast.Call) or not isinstance(n.func,ast.Attribute) or not n.args: return False
    f=n.func.attr
    arg=n.args[0]
    if isinstance(arg,ast.Name): return f=="replace" and arg.id=="DASH"
    if not isinstance(arg,ast.Constant) or not isinstance(arg.value,str): return False
    a=arg.value
    if f=="sub" and len(n.args)>=3 and ("<[^>]*>" in a or "<[%$~]>" in a or "<(?!->)" in a):
        return not (isinstance(n.args[1],ast.Constant) and n.args[1].value==" ")
    return f in ("replace","split") and a in ("<->","<~>")
def ops(f):
    t=ast.parse(f.read_text())
    names={}
    for node in ast.walk(t):
        if isinstance(node,ast.FunctionDef):
            names.update({x:node.name for x in ast.walk(node)})
    return sorted(((n.lineno, names.get(n,'top'),n) for n in ast.walk(t) if relevant(n)),key=lambda x:(x[0],x[2].end_col_offset))


def transform(body, calls, variant="normal", mode="plain"):
    # Run only the original tag and gap expressions. Bind the incoming text at each step.
    env = dict(re=re, DASH="<->", GAP=".GAP.", GAPCH="\x01", DRAW="\x01", variant=variant, mode=mode)
    for _, _, node in calls:
        fun, args = node.func.attr, node.args
        def value(arg):
            if isinstance(arg, ast.Name):
                return env[arg.id]
            if isinstance(arg, ast.Constant):
                return arg.value
            if isinstance(arg, ast.Lambda):
                check(ast.unparse(arg) == "lambda x: '.' if x[0] == '<->' else ''", "tag callback")
                return lambda x: "." if x[0] == "<->" else ""
            if isinstance(arg, ast.IfExp):
                return value(arg.body if (mode == "fused-gap" or variant in ("join", "V4", "V8", "gapjoin")
                                          and any(s in ast.unparse(arg.test) for s in [variant, "startswith"]))
                             else arg.orelse)
            raise ValueError(ast.unparse(arg))
        if fun == "replace":
            body = body.replace(value(args[0]), value(args[1]))
        elif fun == "split":
            body = ".".join(body.split(value(args[0])))
        else:
            body = re.sub(value(args[0]), value(args[1]), body)
    return body


def classify(s):
    if s == "ab":
        return "join"
    if "<" in s:
        return "residual-tag"
    check(re.fullmatch(r"a(?:[.\s\x01\x02|]|GAP)+b", s), repr(s))
    return "split"


def programs(stem, group, calls):
    p = stem.split("_")[0]
    if p in ("t835", "t842"):
        import t806_tie
        yield group, lambda s: ".".join("".join(w) for w, _ in t806_tie.parse(s))
    elif stem == "t793_gaps" and group == "parse":
        import t793_gaps
        yield group, lambda s: ".".join(t793_gaps.parse(s)[0])
    elif p in ("t653", "t747"):
        import t442_ivtff
        yield group+"-legacy", lambda s: ".".join(map("".join, t442_ivtff.tokens(transform(s, calls))[0]))
    elif p == "t808":
        yield "readable", lambda s: transform(s, calls[:1])
        yield "length", lambda s: transform(s, calls[::-1])
    elif stem == "t807_findings":
        yield "foot", lambda s: transform(s, calls[1:])
        yield "para", lambda s: transform(s, calls)
    elif p == "t729" and group == "main":
        yield group, lambda s: transform(s, calls[1:])
    elif stem == "t809_slots":
        yield "default", lambda s: transform(s, calls)
        yield "fused-gap", lambda s: transform(s, calls, mode="fused-gap")
    elif p in ("t855", "t857", "t858"):
        for variant in {"t855":["split", "join"], "t857":["base", "V4", "V8"], "t858":["base", "gapjoin"]}[p]:
            yield variant, lambda s, v=variant: transform(s, calls, variant=v)
    else:
        yield group, lambda s: transform(s, calls)


def scope(stem, part, probes):
    p = stem.split("_")[0]
    if stem in STREAM or p in STREAM:
        return STREAM.get(stem, STREAM.get(p))
    if p in ("t835", "t842"):
        return "T806 delegate"
    if stem == "t435_zodiac_room" and part == "labels":
        return "Lz glyph count"
    if part in ("join", "V4", "fused-gap", "gapjoin"):
        return "intentional reference"
    if probes[0] == "join":
        if p in STOP:
            return "gate stop"
        if p in ("t435", "t451"):
            return "labels"
        if p in ("prep", "prep3"):
            return "preparation only"
        return "direct"
    return "tilde only" if probes[2] == "join" else "other"


def actual():
    # Compare the return values of the complete parsers with two anchor inputs.
    import t294_catchwords as catch
    import t322_stacked_margin as stack
    import t413e_ink_dip as ink
    import t435_zodiac_room as zodiac
    import t451_label_names as labels
    tests = []
    with TemporaryDirectory() as d:
        folder = Path(d)/"voynich_20261028/data"
        folder.mkdir(parents=True)
        path = folder/"ZL3b-n.txt"
        for probe in ("ab", "a.b", *PROBES):
            text = f"<f1r> <! $L=A $I=H>\n<f1r.1,@P0> {probe}\n<f1r.2,+P0> ok.?\n"
            path.write_text(text)
            row = {"T294":catch.loci(Path(d)), "T322":stack.lines(path), "T413e":ink.parse(path)}
            for n in (827, 828, 830, 831, 834, 843, 848, 859):
                name = {827:"t827_direction",
                    828:"t828_direction", 830:"t830_turnkind", 831:"t831_squares",
                    834:"t834_menzerath", 843:"t843_menzerath", 848:"t848_brevity",
                    859:"t859_surprisal"}[n]
                row[f"T{n}"] = importlib.import_module(str(name)).parse(text)
            path.write_text(text.replace("@P0", "@Lz"))
            row["T435.words"] = zodiac.words(path)
            row["T451"] = labels.vlabels(path, {"Lz"})
            tests.append(row)
    result = []
    for k, v in tests[0].items():
        obs = [r[k] for r in tests[2:]]
        if k == "T413e":
            check(v and all(r[k] == v for r in tests), "position invariance")
            result.append((k, *["invariant"]*3))
        else:
            check(v != tests[1][k] and obs == [v, tests[1][k], v], k+" whole parser")
            result.append((k, "join", "split", "join"))
    return result


def audit():
    sys.path.insert(0, str(HERE))
    fixtures, excluded = [], []
    for f in sorted(HERE.glob("*.py")):
        stem = f.stem
        if stem.startswith("t866_"):
            continue
        if stem in SKIP:
            excluded.append((stem, SKIP[stem]))
            continue
        if "<" not in f.read_text():
            continue
        groups = defaultdict(list)
        for item in ops(f):
            groups[item[1]].append(item)
        for group, calls in groups.items():
            for part, program in programs(stem, group, calls):
                probes = tuple(classify(program(s)) for s in PROBES)
                if "--mutate=drop" in sys.argv and stem == "t294_catchwords":
                    probes = ("split",)*3
                fixtures.append((stem, part, " ".join(str(c[0]) for c in calls), *probes,
                                 scope(stem, part, probes)))
    by = {r[0].split("_")[0]:r[3:6] for r in fixtures}
    for number in SHORT:
        check("t"+number in by or any(s.startswith("t"+number+"_") for s,_ in excluded), number)
    for key in "t294 t322 t827 t828 t830 t831 t834 t843 t848 t859".split():
        check(by[key] == ("join", "split", "join"), key)
    for key in ("t442", "t806", "t835", "t842"):
        check(by[key] == ("split",)*3, key)
    check(by["vx"] == ("split", "split", "join"), "legacy reference")
    save("whole", "parser dash dotted tilde", actual())
    save("fixtures", "module path source_lines dash dotted tilde scope", fixtures)
    save("excluded", "module reason", excluded)
    print(len(fixtures), "fixture paths")
    print([r[:2] for r in fixtures if r[-1] == "direct"])


if __name__ == "__main__":
    audit()

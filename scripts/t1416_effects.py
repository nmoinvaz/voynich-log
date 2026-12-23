import importlib.util, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("judge", os.path.join(here, "t1416_judge.py"))
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)
blind = judge.blind


def rosettes():
    out = []
    for row in open(blind.DATA, encoding="utf-8"):
        locus = re.match(r"<fRos\.\d+,[@+*=~&]?P\w?>\s*(.*)", row)
        if locus:
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[1]).replace("<->", ".")
            text = re.sub(r"<[^>]*>|\{[^}]*\}", "", text).replace(",", ".")
            words = [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
            if words:
                out.append(words)
    return out


def glyph_near(a, b):
    split = lambda w: tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", w))
    return blind.near(split(a), split(b))


def main(out_path):
    base = judge.load(True)
    with_ros = {"A": base["A"], "B": base["B"] + rosettes()}
    eva_near = judge.near
    rows = ["variant,language,lines,raw,excess,near"]
    for name, lines, test in (("reviewed", base, eva_near), ("rosettes_included", with_ros, eva_near),
                              ("edit_distance_on_glyph_units", base, glyph_near)):
        judge.near = test
        for x in "AB":
            v = judge.measure(lines[x], 20, True)
            rows.append(f"{name},{x},{v['lines']},{v['raw']:.6f},{v['excess']:.6f},{v['near']:.6f}")
    with open(out_path, "w") as f:
        f.write("\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main(sys.argv[1])

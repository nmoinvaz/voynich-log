"""Check published inventories and exercise IVTFF hand scope on synthetic records."""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from itertools import groupby
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442a_survey as survey
import t950_gate as it
import t954_gate as prior
from t950_gate import require

V = survey.V
OUT = HERE.parent / "results/t956"
EXPECTED = {"ZL3b": prior.EXPECTED["ZL3b-n.txt"], "IT2a": it.EXPECTED[0],
            "GC2a": prior.EXPECTED["GC2a-n.txt"]}
KNOWN = set("12345")


def save(stem, header, rows, verify):
    path = OUT / (stem + ".csv")
    buf = StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    data = buf.getvalue().encode()
    if verify:
        require(data == path.read_bytes(), "replay " + stem)
    else:
        path.write_bytes(data)


def setting(raw, header=False):
    if header:
        values = re.findall(r"\$H=([^\s>]*)", raw)
    else:
        tags = re.findall(r"<@H[^<>]*(?:>|(?=<|$))", raw)
        values = [t[4:-1] if t.startswith("<@H=") and t.endswith(">") else "" for t in tags]
    if not values:
        return "", ""
    if any(v not in KNOWN | {"@"} for v in values):
        return "?", "malformed"
    if len(set(values)) != 1:
        return "?", "conflict"
    return values[0], ""


@dataclass(frozen=True)
class Record:
    page: str
    locator: str
    tag: str
    hand: str
    flag: str
    para: int
    start: bool
    end: bool
    tokens: int


def assign(lines, late=False):
    page, header, state = None, "", "@"
    para, ended = 0, False
    result = []
    for raw in lines:
        h = V.HEAD.match(raw)
        if h:
            page, para, ended = h[1], 0, False
            header, issue = setting(h[2], header=True)
            state = header or "@"
            header_issue = issue or ("" if header else "missing_header")
            continue
        m = V.LOCUS.match(raw)
        if not m:
            continue
        require(page == m[1], "locus outside its page")
        body = re.sub(r"<!.*?>", "", m[5])
        tag, flag = setting(body)
        if tag and header != "@":
            tag, flag = "?", "incompatible_header"
        before = state
        state = tag or state
        is_p = m[4].startswith("P")
        start, end = "<%>" in body, "<$>" in body
        if is_p:
            if para == 0 or start or ended:
                para += 1
            ended = end
        result.append(Record(page, raw.split(">", 1)[0][1:], tag, before if late else state,
                             flag or header_issue, para if is_p else 0, start, end,
                             len(V.tokens(m[5])[0])))
    return result


def paragraphs(records):
    rows = (r for r in records if r.para)
    for _, group in groupby(rows, key=lambda r: (r.page, r.para)):
        block = list(group)
        hands = {r.hand for r in block}
        if len(hands & KNOWN) > 1:
            label = "mixed"
        elif len(hands) == 1 and hands <= KNOWN:
            label = block[0].hand
        else:
            label = "unknown"
        yield label, block


def verdict(samples):
    complete = len(samples) == 3
    for rows in samples:
        labels = [label for label, _ in paragraphs(rows)]
        if "mixed" in labels:
            return "refuted"
        if "unknown" in labels or len(set(labels)) < 2 or any(r.flag for r in rows):
            complete = False
    return "supported" if complete else "undecided"


def fixtures(late=False):
    header = "<f1r> <! $H=@ $L=B>"
    head = assign([header, "<f1r.1,@P0> <%><@H=1>a.b", "<f1r.2,@P0> c",
                   "<f1r.3,+P0> <%>d<@H=2>", "<f1r.4,+P0> ?<$>"], late)
    require([r.hand for r in head] == list("1122"), "whole-locus assignment")
    require([r.para for r in head] == [1, 1, 2, 2], "explicit starts only")
    require(verdict([head] * 3) == "supported", "head switch")
    mid = assign([header, "<f1r.1,@P0> <%><@H=1>a", "<f1r.2,+P0> <@H=2>b<$>"])
    require(verdict([head, mid, head]) == "refuted", "mid-paragraph switch")
    carry = assign([header, "<f1r.1,@P0> <@H=3><@H=3>x<$>", "<f1r.2,=L0> <@H=4>y",
                    "<f1r.3,+P0> z<!example <@H=1>>", "# <@H=2>",
                    "<f1r.4,+P0> z<@H=@>", "<f1r.5,+P0> z",
                    "<f1r.6,+P0> <@H=2><@H=3>z", "<f1r.7,+P0> z",
                    "<f1r.8,+P0> <@H=6>z", "<f1r.9,+P0> <@H=5>z",
                    "<f1v> <! $H=@>", "<f1v.1,@P0> z"])
    require("".join(r.hand for r in carry) == "344@@???5@", "carry, unset and reset")
    require([r.para for r in carry[:3]] == [1, 0, 2], "end-only split across label")
    require([r.flag for r in carry if r.flag] == ["conflict", "malformed"], "tag errors")
    require(verdict([head, carry, head]) == "refuted", "mixed despite unknowns")
    require(verdict([head, carry[:8], head]) == "undecided", "uncertain")
    require(verdict([head, head, []]) == verdict([head, head, head[:2]]) == "undecided", "missing")
    require(setting("<@H=2") == ("?", "malformed"), "unterminated tag")
    require(assign(["<f1r> <! $H=1>", "<f1r.1,@P0> <@H=2>a"])[0].flag ==
            "incompatible_header", "header conflict")


def gate(dl, verify=True):
    fixtures()
    try:
        fixtures(True)
    except ValueError as err:
        require(str(err) == "whole-locus assignment", "wrong mutation failure")
    else:
        raise ValueError("missed delayed assignment")
    manifest = (OUT.parent / "t442/sources.md").read_text().splitlines()
    inventory, paths = [], {}
    for name, expected in EXPECTED.items():
        path = dl / "ivtff" / (name + "-n.txt")
        digest = sha256(path.read_bytes()).hexdigest()
        require([s.split("|")[-2].strip() for s in manifest if s.startswith("| " + path.name + " ")]
                == [digest], "source " + name)
        meta, rows = V.read(path)
        c = survey.coverage(meta, rows)
        actual = tuple(c[k] for k in it.FIELDS)
        require(actual == expected, "inventory " + name)
        inventory.append((name, digest, *actual))
        paths[name] = path
        if name != "GC2a":
            skipped = sorted({r["page"] for r in rows if r["ltype"].startswith("P")
                              and meta.get(r["page"], {}).get("L") == "B"
                              and meta[r["page"]].get("H") not in KNOWN})
            published = OUT.parent / "t689" / ("sizes_" + name + ".json")
            require(skipped == json.loads(published.read_text())["no_hand"]["B"] == ["f115r"],
                    "T689 no-hand B pages")
    # Use the original aggregate selector without recording any values or locations.
    pattern = re.compile(r"<f\d+[rv]\d?\.\d+,[@+*=~&]?P\w?>\s*(.*)")
    n = sum(len(re.findall(r"<@H=\d+>", m[1])) for line in paths["GC2a"].read_text().splitlines()
            if (m := pattern.match(line)))
    require(n == 2, "T729 GC tags")
    save("inventory", "file sha256 " + " ".join(it.FIELDS), inventory, verify)
    save("gate", "ZL_B_no_hand IT_B_no_hand GC_P_tags fixtures late",
         [("f115r", "f115r", n, "pass", "caught")], verify)
    return paths


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--mutate", choices=["late"])
    args = parser.parse_args()
    if args.mutate:
        fixtures(True)
    gate(args.dl, args.verify)
    print("Gate passed")

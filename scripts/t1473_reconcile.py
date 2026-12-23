"""Reconcile the two reader inventories by script and input path."""
import csv
import hashlib
import io
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "3c519b5f28068afdcb36954f7b6cd5395a0df2e5"
MARKS = ("<->", "<~>", ",", "<$>")
KEYS = ("readers", "any", "drawing_or_comma", "drawing", "comma", "nonzero")


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def indicators(paths):
    codes = {code for code, moved in paths}
    drawing = any("j" in c[:2] for c in codes)
    comma = any(c[2]=="j" for c in codes)
    return (bool(codes), any("j" in c for c in codes), drawing or comma,
            drawing, comma, any(moved for code, moved in paths))


def totals(readers):
    return tuple(sum(values) for values in zip(*(indicators(v) for v in readers.values())))


def fixture(mutate):
    toy = {"both":[("sjss",True),("ssjs",False),("sjss",True)],
           "terminal":[("sssj",False)], "drop":[("dddd",False)], "absent":[]}
    if mutate:
        toy["both"][1] = ("ssds",False)
    require(totals(toy)==(3,2,1,1,1,1),"union of reader paths")
    require(indicators([("jsss",False)])==(1,1,1,1,0,0),"drawing")
    require(indicators([("ssds",False)])==(1,0,0,0,0,0),"discard")


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        fixture(sys.argv[1]=="--mutate")
    else:
        raise SystemExit("Use --verify or --mutate")

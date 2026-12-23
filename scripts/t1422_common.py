"""Glyph units and moment statistics shared by the T1422 scripts."""
import re

UNITS = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def stats(lengths):
    n = len(lengths)
    mean = sum(lengths) / n
    m2 = sum((x - mean) ** 2 for x in lengths) / n
    m3 = sum((x - mean) ** 3 for x in lengths) / n
    return n, mean, m2 ** 0.5 / mean, m3 / m2 ** 1.5

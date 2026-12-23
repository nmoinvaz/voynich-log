"""Small first step: locus types, paragraph ends and word classes. No statistic."""
import collections
import os
import re
import sys

for name in ("ZL3b-n.txt", "IT2a-n.txt"):
    path = os.path.join(sys.argv[1], name)
    types = collections.Counter()
    ends = collections.Counter()
    langs = collections.Counter()
    lang = None
    with open(path, encoding="latin-1") as f:
        for line in f:
            head = re.match(r"<(f[^.>]+)>\s*(<!.*>)?", line)
            if head:
                m = re.search(r"\$L=(\w)", line)
                lang = m.group(1) if m else "-"
                continue
            m = re.match(r"<[^>]*,.(\w+)[^>]*>", line)
            if m:
                types[m.group(1)] += 1
                if "<$>" in line:
                    ends[m.group(1)] += 1
                    langs[lang] += 1
    print(name, "locus types", sorted(types.items()))
    print(name, "paragraph ends by type", sorted(ends.items()), "by language", sorted(langs.items()))

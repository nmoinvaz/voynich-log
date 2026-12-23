"""Clean step: vocabulary, exclusion rule and retained token of each physical line."""
import collections
import unicodedata

Opt = collections.namedtuple("Opt", "split interior vocab_first cross punct herne_pool")
DEFAULT = Opt("nonalpha", "both", True, False, "P", "screened")

LATIN = "L1 L2 L3 L4 L5 L6 L7 B3".split()
FRENCH = "F1 F2 B1 B2".split()
EXPLICIT_ONLY = "V D".split()


def is_first(i, line):
    return i == 0 or line.pilcrow


def vocabulary(blocks_of, ids, opt):
    voc = collections.Counter()
    for wid in ids:
        for b in blocks_of[wid]:
            for i, line in enumerate(b):
                if not opt.vocab_first and is_first(i, line):
                    continue
                voc.update(line.words[1:-1] if opt.interior == "both" else line.words[1:])
    return voc


def pool_ids(wid, opt, admitted):
    if wid in LATIN:
        return LATIN
    if wid in FRENCH:
        return FRENCH
    if wid == "P1":
        return ["P1"]
    ids = ["H%d" % k for k in range(1, 14)]
    return ids if opt.herne_pool == "screened" else [w for w in ids if w in admitted]


def punctuated(raw, how):
    if how == "nonalnum":
        raw = "".join(c for c in unicodedata.normalize("NFD", raw)
                      if unicodedata.category(c)[0] != "M").rstrip()
        return bool(raw) and not raw[-1].isalnum()
    return bool(raw) and unicodedata.category(raw[-1])[0] in how


def decide(wid, prev, line, voc, opt):
    """Exclusion reason of the line's first word, or None when it is kept."""
    if line.link:
        return "marked"
    if prev is not None:
        if prev.hyphen:
            return "marked"
        if wid[0] not in EXPLICIT_ONLY and prev.raw.endswith(("-", "=")):
            return "marked"
    if wid[0] in EXPLICIT_ONLY:
        return None
    first = line.words[0]
    if prev is not None:
        joined = voc[prev.words[-1] + first]
        if joined > 0 and voc[first] < joined:
            return "joined"
    if voc[first] == 0 and not (prev is not None and punctuated(prev.raw, opt.punct)):
        return "rare"
    return None


def lines_of(blocks, opt):
    """(block number, line number, first-line flag, predecessor, line), numbers from 1."""
    prev = None
    for bn, b in enumerate(blocks, 1):
        if not opt.cross:
            prev = None
        for i, line in enumerate(b):
            yield bn, i + 1, is_first(i, line), prev, line
            prev = line


def slot(reason, line):
    """1 first token, 2 second, 0 empty."""
    if reason is None:
        return 1
    return 2 if len(line.words) > 1 else 0


def screen(wid, blocks, voc, opt):
    c = collections.Counter()
    for _, _, first, prev, line in lines_of(blocks, opt):
        c["physical"] += 1
        reason = decide(wid, prev, line, voc, opt)
        if first:
            c["first"] += 1
        else:
            kept = slot(reason, line) != 0
            c["later"] += kept
            c["empty"] += not kept
        c["marked"] += reason == "marked" and (not first or wid[0] == "D")
        c["guessed"] += reason in ("joined", "rare") and not first
    return c

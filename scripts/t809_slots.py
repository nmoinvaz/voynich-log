"""T809. Trace native paragraph slots through deletion and compare directed occurrences."""
from collections import Counter, defaultdict
from dataclasses import dataclass
import re

REASONS = ("unreadable", "numeric", "mixed", "other")
CODE = r"@\d+;"
GLYPH = re.compile(r"\{[^}]*\}|@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z]|\?")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def reason(w):
    if "?" in w:
        return "unreadable"
    residue = re.sub(CODE, "", w)
    if residue != w:
        if not residue:
            return "numeric"
        if re.fullmatch("[a-z]+", residue):
            return "mixed"
    return "other"


@dataclass(frozen=True)
class Row:
    page: str
    number: int
    language: str
    hand: str
    quire: str
    start: bool
    end: bool
    marked: bool
    slots: tuple
    gaps: frozenset


class Text:
    """An integer indexes one occurrence, even when its printed spelling repeats."""

    def __init__(self, raw, mode="plain"):
        self.rows, self.labels, self.words, self.excluded = [], [], [], {}
        meta = {}
        for line in raw:
            header = re.match(r"<(f\d+[rv]\d?)>\s", line)
            if header:
                meta[header[1]] = dict(re.findall(r"\$(\w)=(\w+)", line))
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", line)
            if not m:
                continue
            page, num, mark, text = m.groups()
            info = meta.get(page, {})
            if info.get("L") not in ("A", "B"):
                continue
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
            marked, end = "<%>" in text, "<$>" in text
            text = text.replace("<->", "" if mode == "fused-gap" else ".GAP.")
            text = re.sub(r"<[^>]*>", "", text).replace(",", "" if mode == "join" else ".")
            slots, gaps, gap = [], set(), False
            for raw_word in text.split("."):
                if raw_word == "GAP":
                    gap = True
                    continue
                if not raw_word.strip():
                    continue
                slot = len(self.words)
                self.labels.append(f"{page}.{num}/{len(slots)+1}")
                if gap and slots:
                    gaps.add(slot)
                slots.append(slot)
                gap = False
                plain = re.sub(r"\{([^}]*)\}", r"\1", raw_word)
                word = re.sub(r"\{[^}]*\}", "", raw_word) if mode == "braceless" else plain
                if mode == "written":
                    word = raw_word.strip()
                elif not re.fullmatch(r"(?:[a-z]|@\d+;)+" if mode == "rare" else "[a-z]+", word):
                    self.excluded[slot] = reason(plain)
                self.words.append(word)
            if slots:
                self.rows.append(Row(page, int(num), info["L"], info.get("H"), info.get("Q"),
                                     marked or mark == "@", end, marked, tuple(slots), frozenset(gaps)))
        require(len(set(self.labels)) == len(self.labels), "nonunique source IDs")

    def lines(self, rows, native):
        for row in rows:
            if native:
                yield row, row.slots, row.gaps
                continue
            slots, gaps, gap = [], set(), False
            for i in row.slots:
                gap |= i in row.gaps
                if i in self.excluded:
                    continue
                if gap and slots:
                    gaps.add(i)
                gap = False
                slots.append(i)
            if slots:
                yield row, slots, gaps


def units(text, rows, native, kind):
    """One yield per unit. Within-line filters are applied on each view separately."""
    old = tail = head = None
    for row, slots, gaps in text.lines(rows, native):
        if kind.startswith("break-"):
            if old and row.page == old.page:
                if (kind == "break-page" or
                        (not row.start and (kind == "break-start" or not old.end))):
                    yield (tail, slots[0])
            old, tail = row, slots[-1]
            continue
        if not old or old.page != row.page or old.end or row.marked:
            head = row
        old = row
        if kind in ("triple", "triple-space"):
            for i in range(len(slots) - 2):
                if kind == "triple" or (slots[i+1] not in gaps and slots[i+2] not in gaps):
                    yield tuple(slots[i:i+3])
            continue
        for k, (a, b) in enumerate(zip(slots, slots[1:])):
            if kind == "space" and b in gaps or kind == "gap" and b not in gaps:
                continue
            if kind == "touch":
                if not 2 <= k <= len(slots) - 3 or any(x in gaps for x in slots[k:k+3]):
                    continue
            if kind == "plume":
                if b in gaps or len(re.findall(r"(?:ch|sh)", text.words[a])) != 1:
                    continue
            if kind.startswith("marked-"):
                if not head.marked or b in gaps or (head is row) != (kind == "marked-first"):
                    continue
                left, right = [GLYPH.findall(re.sub(r"\{([^}@]*)\}", r"\1", text.words[x])) for x in (a, b)]
                if len(left) < 2 or "?" in left or not right or right[0] == "?":
                    continue
            yield (a, b)


def compare(text, rows, kind, mutate=False):
    original = set(units(text, rows, True, kind))
    emitted = set(units(text, rows, False, kind))
    counts = Counter(native=len(original), emitted=len(emitted))
    examples = []
    for link in sorted(emitted - original):
        skipped = {text.excluded[i] for i in range(link[0]+1, link[-1]) if i in text.excluded}
        if skipped:
            counts["false"] += 1
            counts["false_" + next(s for s in REASONS if s in skipped)] += 1
            counts["blocked_unknown"] += "unreadable" in skipped and not mutate
            counts["multiple"] += len(skipped) > 1
            if len(examples) < 2:
                examples.append(" ".join(text.labels[i] for i in link))
        else:
            counts["new_selection"] += 1
    for link in original - emitted:
        why = {text.excluded[i] for i in link if i in text.excluded}
        counts["lost"] += 1
        counts["lost_" + next((s for s in REASONS if s in why), "retained")] += 1
    counts["lost_excluded"] = counts["lost"] - counts["lost_retained"]
    counts["unknown_kept"] = counts["emitted"] - counts["blocked_unknown"]
    counts["unknown_false"] = counts["false"] - counts["blocked_unknown"]
    counts["all_kept"] = counts["emitted"] - counts["false"]
    require(counts["all_kept"] - counts["new_selection"] == counts["native"] - counts["lost"],
            "occurrence conservation")
    return counts, " | ".join(examples)


def fixtures(mutate):
    def make(*lines):
        return Text(["<f1r> <! $L=A>"] + [f"<f1r.{i},+P0> {s}" for i, s in enumerate(lines, 1)])
    t = make("a.a.?.a.a.a")
    c, _ = compare(t, t.rows, "pair", mutate)
    require([c[k] for k in ("native", "emitted", "false", "lost", "unknown_kept")] == [5,4,1,2,3],
            "repeated words or broken unknown barrier")
    c, _ = compare(t, t.rows, "triple")
    require((c["native"], c["emitted"], c["false"], c["lost"]) == (4,3,2,3), "overlapping triples")
    t = make("a.?.@123;.z", "a.@132;.b.a@123;.a.a'.a", "a<->?.c")
    c, _ = compare(t, t.rows, "pair")
    require([c["false_"+s] for s in REASONS] == [2,1,1,1] and c["multiple"] == 1, "reason priority")
    require(compare(t, t.rows, "gap")[0]["false"] == 1, "drawing gap")
    t = make("a.b.?", "?.c.d", "?", "a.b<$>", "<%>a.b")
    c, _ = compare(t, t.rows, "break-para")
    require((c["native"], c["emitted"], c["false"], c["lost"]) == (3,2,2,3), "edges and missing line")
    require(compare(t, t.rows, "break-page")[0]["emitted"] == 3, "paragraph boundary")
    t = make("a.b.c.d.e.f", "?.b.c.d.e.f", "a.b.c<->d.e.f")
    c, _ = compare(t, t.rows, "touch")
    require((c["native"], c["emitted"], c["lost_retained"]) == (4,3,1), "touch positions")

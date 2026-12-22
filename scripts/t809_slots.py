"""T809. Trace native paragraph slots through deletion and compare directed occurrences."""
from collections import Counter, defaultdict
from fractions import Fraction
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
    clean_body: bool


class Text:
    """An integer indexes one occurrence, even when its printed spelling repeats."""

    def __init__(self, raw, mode="plain"):
        self.rows, self.labels, self.words, self.excluded = [], [], [], {}
        self.uncertain = set()
        meta = {}
        for line in raw:
            header = re.match(r"<(f\d+[rv]\d?)>\s", line)
            if header:
                meta[header[1]] = dict(re.findall(r"\$(\w)=(\w+)", line))
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", line)
            if mode == "layout":
                m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)P\w?>\s*(.*)", line)
            if not m:
                continue
            page, num, mark, text = m.groups()
            info = meta.get(page, {})
            if mode != "layout" and info.get("L") not in ("A", "B"):
                continue
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
            body = "P0>" in line and "<->" not in text
            marked, end = "<%>" in text, "<$>" in text
            text = text.replace("<->", "" if mode == "fused-gap" else ".GAP.")
            text = re.sub(r"<[^>]*>", "", text).replace(",", "" if mode == "join" else ".,")
            slots, gaps, gap = [], set(), False
            for raw_word in text.split("."):
                if raw_word.startswith(","):
                    self.uncertain.add(len(self.words))
                    raw_word = raw_word[1:]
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
                elif mode == "long" and len(GLYPH.findall(word)) < 2:
                    self.excluded[slot] = "other"
                self.words.append(word)
            if slots:
                self.rows.append(Row(page, int(num), info.get("L", "-"), info.get("H"), info.get("Q"),
                                     marked or mark == "@", end, marked, tuple(slots), frozenset(gaps),
                                     body and not any(i in self.excluded for i in slots)))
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


def far(a, b, threshold):
    if abs(len(a) - len(b)) > threshold:
        return True
    dist = list(range(len(b) + 1))
    for i, left in enumerate(a, 1):
        row = [i]
        for j, right in enumerate(b, 1):
            row.append(min(row[-1] + 1, dist[j] + 1, dist[j-1] + (left != right)))
        dist = row
    return dist[-1] > threshold


def clean_units(text, rows, native, kind):
    br, mid = defaultdict(list), defaultdict(list)
    prev = None
    for row, slots, gaps in text.lines(rows, native):
        if row.clean_body:
            mid[row.page].extend(zip(slots[1:-2], slots[2:-1]))
            if (prev and prev.page == row.page and prev.clean_body and not prev.end and not row.start
                    and len(prev.slots) >= 2 and len(slots) >= 2):
                br[row.page].append((prev.slots[-1], slots[0]))
        prev = row
    for page, pairs in br.items():
        if kind == "break-clean" or len(pairs) >= 2:
            if kind != "clean-mid":
                yield from pairs
            elif len(mid[page]) >= 2:
                yield from mid[page]


def plume_units(text, rows, native, kind):
    # Freeze the matched left slots and their strata before checking the following slot.
    groups = defaultdict(list)
    for row, slots, gaps in text.lines(rows, False):
        share = Fraction(sum(text.words[i].startswith("q") for i in slots), len(slots))
        for a, b in zip(slots, slots[1:]):
            glyphs = GLYPH.findall(text.words[a])
            marks = [j for j, g in enumerate(glyphs) if g in ("ch", "sh")]
            if b in gaps or not marks or len(marks) > 1 and kind != "plume-all":
                continue
            frame = tuple("C" if g in ("ch", "sh") else g for g in glyphs)
            group = {"plume-all": (), "plume-lang": (row.language,), "plume-q": (row.language, share),
                     "plume-page": (row.page, share)}[kind]
            for j in marks:
                groups[frame, j, group].append((glyphs[j], a, a+1 if native else b, j))
    for group in groups.values():
        if len({g[0] for g in group}) > 1:
            for mark, a, b, j in group:
                # Repeated marks in one word have distinct identities but the same endpoints.
                yield a, -1-j, b


def units(text, rows, native, kind):
    """One yield per unit. Within-line filters are applied on each view separately."""
    if kind in ("break-clean", "break-clean2", "clean-mid"):
        yield from clean_units(text, rows, native, kind)
        return
    if kind.startswith("plume-"):
        yield from plume_units(text, rows, native, kind)
        return
    if kind == "break-longpage":
        valid = Counter(row.page for row, *_ in text.lines(rows, native))
        rows = [row for row in rows if valid[row.page] >= 4]
    old = tail = head = None
    if kind in ("common", "top30", "one-off", "rare-word"):
        pool = [r for r in text.rows if r.language == "B"] if kind in ("one-off", "rare-word") else rows
        freq = Counter(text.words[i] for row in pool for i in row.slots if i not in text.excluded)
        top = {w for w, _ in freq.most_common(30)}
    for row, slots, gaps in text.lines(rows, native):
        if kind.startswith("break-"):
            if old and row.page == old.page:
                if (kind in ("break-page", "break-longpage", "break-trim") or
                        (not row.start and (kind == "break-start" or not old.end))):
                    if kind == "break-trim":
                        last = GLYPH.findall(text.words[tail[-1]])
                        if len(last) > 2 and last[-1] not in ("m", "g"):
                            yield (tail[-1], slots[0])
                    elif kind == "break-four":
                        if len(tail) >= 2 and len(slots) >= 2:
                            yield (*tail[-2:], *slots[:2])
                    elif kind != "break-unmarked" or (
                            not text.words[tail[-1]].endswith("m") and
                            GLYPH.findall(text.words[slots[0]])[:1] not in (["y"], ["s"], ["t"], ["d"])):
                        yield (tail[-1], slots[0])
            old, tail = row, slots
            continue
        if not old or old.page != row.page or old.end or row.marked:
            head = row
        old = row
        if kind == "four":
            for i in range(len(slots)-3):
                yield tuple(slots[i:i+4])
            continue
        if kind in ("triple", "triple-space", "one-off", "rare-word"):
            for i in range(len(slots) - 2):
                if kind in ("one-off", "rare-word"):
                    f = freq[text.words[slots[i+1]]]
                    if f == 1 and kind == "one-off" or 2 <= f <= 4 and kind == "rare-word":
                        yield tuple(slots[i:i+3])
                elif kind == "triple" or (slots[i+1] not in gaps and slots[i+2] not in gaps):
                    yield tuple(slots[i:i+3])
            continue
        for k, (a, b) in enumerate(zip(slots, slots[1:])):
            if kind == "space" and b in gaps or kind == "gap" and b not in gaps:
                continue
            if kind == "stroke":
                left, right = (GLYPH.findall(text.words[x]) for x in (a, b))
                if (b in gaps or not left or not right or left[-1] not in "y n l r o s d m e k t a".split()
                        or right[0] not in "o ch q sh d a l k y s t r cth ckh p cph e f".split()):
                    continue
            if kind == "no-open" and k == 0:
                continue
            if kind in ("literal-clear", "literal-doubtful"):
                if b != a+1 or (b in text.uncertain) != (kind == "literal-doubtful"):
                    continue
            if kind.startswith("pos-"):
                pos = "first" if not k else "last" if k == len(slots)-2 else str(min(k+1, 6))
                if kind != "pos-" + pos:
                    continue
            if kind.startswith("junction-"):
                if not k or b in gaps:
                    continue
                label = ("plast" if row.end else "last") if k == len(slots)-2 else "mid"
                if kind != "junction-" + label:
                    continue
            if kind in ("gap-unmarked", "space-unmarked"):
                right = GLYPH.findall(text.words[b])
                if ((b in gaps) != (kind == "gap-unmarked") or text.words[a].endswith("m") or
                        right and right[0] in ("y", "s", "d", "t")):
                    continue
            if kind in ("long-right", "space-long"):
                if len(GLYPH.findall(text.words[b])) < 2 or (kind == "space-long" and b in gaps):
                    continue
            if kind == "far2" and not far(text.words[a], text.words[b], 2):
                continue
            if kind == "far1" and not far(GLYPH.findall(text.words[a]), GLYPH.findall(text.words[b]), 1):
                continue
            if kind == "common" and min(freq[text.words[a]], freq[text.words[b]]) < 5:
                continue
            if kind == "top30" and not (text.words[a] in top and text.words[b] in top):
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
            counts["apostrophe"] += any("'" in text.words[i] for i in range(link[0]+1, link[-1])
                                        if text.excluded.get(i) == "other" and "unreadable" not in skipped)
            if len(examples) < 2:
                examples.append(" ".join(text.labels[i] for i in link if i >= 0))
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
    t = Text(["<f1r> <! $L=A>", "<f1r.1,+P0> al.ch.ok"], "long")
    require(compare(t, t.rows, "pair")[0]["false_other"] == 1, "single glyph filter")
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

"""T710: the Latin Bible's verses, and closing a paragraph at the nearest verse end. Plan: results/t710/plan.md."""
import html, os, random, re, unicodedata
from bisect import bisect_left
from itertools import accumulate
from pathlib import Path


def verses(bibles):
    """((book, chapter), words) per verse, with words split as slot_types.bible splits them."""
    raw = (Path(bibles) / "Latin.xml").read_text(encoding="utf-8")
    out = []
    for attrs, body in re.findall(r"<seg(\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        book, chapter = re.search(r"\bb\.(\w+)\.(\d+)\.\d+", attrs).groups()
        words, cur = [], ""
        for ch in unicodedata.normalize("NFC", html.unescape(body).lower()) + " ":
            if unicodedata.category(ch)[0] in "LM": cur += ch
            elif cur: words.append(cur); cur = ""
        out.append(((book, chapter), words))
    return out


def unit_ends(all_verses, clean, units, shuffle=None):
    """{units used: whether the last one crosses into the next verse} at each verse end in the stream.
    With shuffle, the verses' letter counts are put in a random order first, so the places fall anywhere in the text."""
    text, total, offsets = "".join(units), 0, []
    for _, words in all_verses:
        if total >= len(text): break
        s = clean("".join(words))
        assert text[total:total + len(s)] == s[:len(text) - total], "verses and plaintext differ"
        total += len(s)
        if total <= len(text): offsets.append(total)
    if shuffle is not None:
        sizes = [b - a for a, b in zip([0, *offsets], offsets)]
        random.Random(shuffle).shuffle(sizes)
        offsets = list(accumulate(sizes))
    cum = list(accumulate(map(len, units)))
    ends = {}
    for off in offsets:
        k = bisect_left(cum, off)
        ends[k + 1] = cum[k] > off
    return ends


class Cut:
    """find(units) gives the places a paragraph may close; None lets it close after any unit."""

    def __init__(self, find=None):
        self.find, self.units, self.pipe, self.log = find, None, None, []

    def start(self, i, units):
        if units is not self.units:
            self.units = units
            self.ends = self.find(units) if self.find else {n: False for n in range(1, len(units) + 1)}
            self.sorted = sorted(self.ends)
        read, write = os.pipe()
        pid = os.fork()
        if not pid:
            os.close(read); self.pipe = write
            return
        os.close(write)
        with os.fdopen(read, "rb") as f: got = f.read()
        if os.waitpid(pid, 0)[1] or not got: raise RuntimeError("the look-ahead copy failed")
        target = int(got)
        j = bisect_left(self.sorted, target)
        near = [e for e in self.sorted[max(j - 1, 0):j + 1] if e > i]
        if not near: raise RuntimeError("no verse end left")
        self.end = min(near, key=lambda e: (abs(e - target), e))
        self.log.append((i, target, self.end))

    def stop(self, i, theirs):
        """theirs: whether T595's rule would close here."""
        if self.pipe is None: return i == self.end
        if theirs:
            os.write(self.pipe, str(i).encode()); os._exit(0)
        if i == len(self.units): os._exit(1)
        return False

"""T144: a B page on piano as verse lines (T134 phrasing) with a held D-A-D cadence and a rest after
each paragraph-final line. Usage: t144_b_piano.py ZL_FILE FOLIO LINES OUT_WAV"""
import math, re, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import variants as va  # noqa: E402
from roles import melody_on_beat  # noqa: E402

EIGHTH, BREATH = 0.17, 3

def page_lines(zl, folio, n):
    out = []
    for raw in open(zl, encoding="utf-8"):
        m = re.match(rf"<{folio}\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", "."); end = "<$>" in t
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
        w = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: out.append((w, end))
        if len(out) == n: break
    return out

if __name__ == "__main__":
    zl, folio, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    events, clock, ends = [], 0.6, 0
    for line, end in page_lines(zl, folio, n):
        mel, _ = melody_on_beat([line], "length"); mel = mel[:-1]
        if not mel: continue
        span = max(s + d for s, _, d in mel)
        warp = lambda x, k=0.75 * span: EIGHTH * (x if x <= k else k + (x - k) * (1.3 if end else 1.15))
        for s, m, d in mel:
            vel = 0.5 + 0.4 * math.sin(math.pi * min(s / span * 1.1, 1))
            events.append((clock + warp(s), m, warp(s + d) - warp(s), vel))
        s, m, d = mel[-1]; events[-1] = (clock + warp(s), m, warp(s + d) - warp(s) + 2 * EIGHTH, 0.55)
        for mm in (38, 45):
            events.append((clock, mm, warp(span) + EIGHTH, 0.22))
        clock += warp(span)
        if end:
            ends += 1
            for mm in (50, 57, 62): events.append((clock, mm, 6 * EIGHTH, 0.4))
            clock += 8 * EIGHTH
        else:
            clock += BREATH * EIGHTH
    buf = np.zeros(int(va.SR * (clock + 4)))
    for start, m, hold, vel in events:
        x = va.piano(m, hold, vel); s0 = int(va.SR * start); buf[s0:s0 + len(x)] += x[: len(buf) - s0]
    mix = va.reverb(buf); mix = 0.9 * mix / np.max(np.abs(mix))
    with wave.open(str(out), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(va.SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
    print(f"{out}: {len(mix) / va.SR:.0f} s, {len(events)} notes, {ends} paragraph cadences")

"""T134: f75r on piano with each line played as one phrase: glyph roles as roles.py (on beat),
a swell to mid-line and fade at the end, slight slowing over the last quarter of the line, the last
note held, a breath between lines, and a soft open fifth on D under each line.
Usage: t134_verse_piano.py ZL_FILE FOLIO LINES OUT_WAV"""
import math, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import variants as va  # noqa: E402
from roles import melody_on_beat  # noqa: E402
from sonify import lines_of  # noqa: E402

EIGHTH, BREATH = 0.17, 3

if __name__ == "__main__":
    zl, folio, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    events, clock = [], 0.6
    for line in lines_of(zl, folio, n):
        mel, _ = melody_on_beat([line], "length"); mel = mel[:-1]
        if not mel: continue
        span = max(s + d for s, _, d in mel)
        def warp(x):  # eighths -> seconds, 15% slower over the last quarter
            k = 0.75 * span
            return EIGHTH * (x if x <= k else k + (x - k) * 1.15)
        for s, m, d in mel:
            pos = s / span; vel = 0.5 + 0.4 * math.sin(math.pi * min(pos * 1.1, 1))
            events.append((clock + warp(s), m, warp(s + d) - warp(s), vel))
        s, m, d = mel[-1]; events[-1] = (clock + warp(s), m, warp(s + d) - warp(s) + 2 * EIGHTH, 0.55)
        for mm in (38, 45):
            events.append((clock, mm, warp(span) + EIGHTH, 0.22))
        clock += warp(span) + BREATH * EIGHTH
    buf = np.zeros(int(va.SR * (clock + 4)))
    for start, m, hold, vel in events:
        x = va.piano(m, hold, vel); s0 = int(va.SR * start); buf[s0:s0 + len(x)] += x[: len(buf) - s0]
    mix = va.reverb(buf); mix = 0.9 * mix / np.max(np.abs(mix))
    with wave.open(str(out), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(va.SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
    print(f"{out}: {len(mix) / va.SR:.0f} s, {len(events)} notes")

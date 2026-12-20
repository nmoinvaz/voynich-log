"""Play a Voynich page on a synthesized piano, faster, with i/e strokes lengthening the next note.

Same glyph -> note map as sonify.py (D Dorian). Left hand: a soft low D-A chord at each line start.
Usage: piano.py ZL_FILE FOLIO LINES OUT_DIR [BEAT_SECONDS]
"""
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from sonify import TOK, lines_of, midi_of  # noqa: E402

SR = 44100


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def piano(m, hold, vel=1.0):
    """Struck string: inharmonic partials, faster decay for higher partials, damped on release."""
    f = hz(m)
    ring = hold + 0.35
    t = np.arange(int(SR * ring)) / SR
    tone = np.zeros_like(t)
    for k in range(1, 9):
        fk = k * f * np.sqrt(1 + 0.0004 * k * k)
        if fk > SR / 2.2:
            break
        tone += np.sin(2 * np.pi * fk * t) * np.exp(-t * (0.8 + 0.5 * k + f / 900)) / k ** 1.1
    env = np.clip(t / 0.003, 0, 1) * np.where(t < hold, 1.0, np.exp(-(t - hold) * 14))
    return vel * tone * env


def reverb(x):
    out = x.copy()
    for delay, gain in ((0.0297, 0.5), (0.0371, 0.46), (0.0411, 0.42), (0.0437, 0.38)):
        d = int(SR * delay); y = x.copy()
        for i in range(d, len(y), d):
            y[i:i + d] += gain * y[i - d:i][: len(y[i:i + d])]
        out += 0.12 * y
    return out


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    beat = float(sys.argv[5]) if len(sys.argv) > 5 else 0.12
    events, now = [], 0.4  # (start, midi, hold, velocity)
    for line in lines_of(zl, folio, n):
        events += [(now, 38, 2.4, 0.35), (now, 45, 2.4, 0.3)]
        for w in line:
            pending, notes = 0, []
            for g in TOK.findall(w):
                if g in "ie":
                    pending += 1
                elif m := midi_of(g):
                    notes.append([m, 1 + pending]); pending = 0
            if pending and notes:
                notes[-1][1] += pending
            for i, (m, b) in enumerate(notes):
                accent = 0.95 if i == 0 else 0.75
                events.append((now, m, beat * b * 1.1, accent))
                now += beat * b
            now += beat * 0.6
        now += beat * 2.5
    events += [(now, 62, 2.5, 0.9), (now, 38, 3.0, 0.4), (now, 45, 3.0, 0.35), (now, 50, 3.0, 0.3)]
    buf = np.zeros(int(SR * (now + 4)))
    for start, m, hold, vel in events:
        x = piano(m, hold, vel); s = int(SR * start)
        buf[s:s + len(x)] += x[: len(buf) - s]
    mix = reverb(buf)
    mix = 0.9 * mix / np.max(np.abs(mix))
    wav = outdir / f"{folio}_piano.wav"
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((mix * 32767).astype(np.int16).tobytes())
    print(f"{wav} {len(mix) / SR:.0f} s")

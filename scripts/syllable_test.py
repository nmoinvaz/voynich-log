"""One Voynich word = one plaintext syllable (syllable code). Rule fixed before running:
pass = round 2 repeat bar (lag 1 >= 1.06, lag 2 >= 1.17, mean 3-10 >= 1.09).
Extra spellings per syllable can't raise these ratios and dummy words only pull them toward 1."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, repeat_screen as rs  # noqa: E401,E402

V = "aeiouyàèéìòùäöü"
def syllables(word):
    parts = re.findall(rf"[^{V}]*[{V}]+", word)
    if not parts:
        return [word]
    tail = word[len("".join(parts)):]
    parts[-1] += tail
    out = []
    for i, p in enumerate(parts):
        if i:
            m = re.match(rf"([^{V}]*)", p)[1]
            keep = 1 if len(m) < 2 else (2 if re.search(r"[bcdfgptv][lr]$", m) else 1)
            move = m[:len(m) - keep] if len(m) > 1 else ""
            out[-1] += move; p = p[len(move):]
        out.append(p)
    return out

texts = {"Latin Bible": rs.bible_words(rs.BIBLES / "Latin.xml"), "Italian Bible": rs.bible_words(rs.BIBLES / "Italian.xml"),
         "German Bible": rs.bible_words(rs.BIBLES / "German.xml"), "Macer (Latin herbal)": ds.macer()}
vy = rs.voynich_by_language()
print("| Text | Units | Types/10k | Lag 1 | Lag 2 | Mean 3-10 | Pass |\n|---|---:|---:|---:|---:|---:|---|")
for L in "AB":
    p = rs.ratios(vy[L], range(1, 11)); print(f"| Voynich {L} | {len(vy[L]):,} | {len(set(vy[L][:10000])):,} | {p[0]:.2f} | {p[1]:.2f} | {sum(p[2:])/8:.2f} | |")
for name, words in texts.items():
    syl = [s for w in words[:60000] for s in syllables(w)][:120000]
    p = rs.ratios(syl, range(1, 11)); m = sum(p[2:]) / 8
    ok = p[0] >= 1.06 and p[1] >= 1.17 and m >= 1.09
    print(f"| {name}, syllables | {len(syl):,} | {len(set(syl[:10000])):,} | {p[0]:.2f} | {p[1]:.2f} | {m:.2f} | {'yes' if ok else 'no'} |")
print("\nsample:", " ".join("-".join(syllables(w)) for w in texts["Italian Bible"][:12]))

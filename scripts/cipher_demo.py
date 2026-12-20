"""Build T335's cipher key from Voynich glyph groups and use it: encipher a plaintext left to right, then decipher it back.
Writes the key (CSV), a key summary and the enciphered sample. Usage: cipher_demo.py REPO BIBLES WORK DL LAYOUT OUTDIR"""
import collections, csv, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t250_layout as L250  # noqa: E402
import t331_edge_chained as C  # noqa: E402
from codebook_models import edge_ratio  # noqa: E402
from scorecard import structure  # noqa: E402
from t231_naibbe_hybrid import Naibbe  # noqa: E402
from t241_contest import clean  # noqa: E402
from t334_family_tables import Tables  # noqa: E402
from t335_left_to_right import generate, glyph_tables  # noqa: E402

SAMPLE = ("Im Anfang schuf Gott Himmel und Erde. Und die Erde war wüst und leer, und es war finster auf der Tiefe; "
          "und der Geist Gottes schwebte auf dem Wasser. Und Gott sprach: Es werde Licht! und es ward Licht.")  # Genesis 1:1-3, Luther 1912
SEED = 20261219


def to_units(text, known, rnd):
    """Letters run together without spaces, cut into units of one or two letters (17/36 single), as in L250.setup."""
    s = "".join(clean(w) for w in text.split()); out, i = [], 0
    while i < len(s):
        if i + 1 < len(s) and rnd.random() >= 17 / 36 and s[i:i + 2] in known: out.append(s[i:i + 2]); i += 2
        else: out.append(s[i]); i += 1
    return s, out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, bib, dl, Lg, od = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), sys.argv[5], Path(sys.argv[6])
    rd = Path(sys.argv[3]).parent / "results"; od.mkdir(parents=True, exist_ok=True)
    V = structure(Lg); ratio = edge_ratio(V); M = C.margin_ratio(V); TB = Tables(V); N = Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    allf = collections.Counter(w[0] for pg in V for para in pg for ln in para for w in ln); Pg = {g: v / sum(allf.values()) for g, v in allf.items()}
    cfg = json.loads((rd / "t241/German__W.json").read_text())["layouts"][Lg]; hab = dict(lam=1.15 if Lg == "A" else 1.3, phi=1 if Lg == "A" else .05)
    toks = L250.setup(N, V, "German", bib, dl, Lg); by_g, spell, dec = glyph_tables(TB, toks)
    plain, units = to_units(SAMPLE, {u for u in spell if spell[u]}, random.Random(SEED))
    missing = sorted({u for u in units if not spell.get(u)})
    if missing: sys.exit(f"units with no spelling: {missing}")
    width = round(sum(len(w) for pg in V for para in pg for ln in para for w in ln) / sum(1 for pg in V for para in pg for ln in para))
    TT, used = generate(TB, by_g, spell, Pg, units, [[(len(units), width)]], ratio, M, 1, cfg["gamma"], cfg["sigma"], SEED, **hab)
    lines = [ln for pg in TT for para in pg for ln in para]; words = [w for ln in lines for w in ln]
    back = "".join(dec[(w[0], w[1:])] for w in words)

    with open(od / f"key_{Lg}.csv", "w", newline="") as f:
        cw = csv.writer(f); cw.writerow(["plaintext_unit", "first_glyph", "spelling_eva", "voynich_count"])
        for u in sorted(spell, key=lambda u: (len(u), u)):
            for g in sorted(spell[u]):
                for r in spell[u][g]: cw.writerow([u, g, g + "".join(r), by_g[g][r]])
    gl = [g for g, _ in allf.most_common(10)]; letters = sorted(u for u in spell if len(u) == 1 and u.isalpha())
    top = lambda u, g: max(spell[u][g], key=lambda r: by_g[g][r]) if spell[u].get(g) else None
    md = [f"## Cipher key from Voynich glyph groups (Currier {Lg}), and a test encipherment\n",
          f"The key has {len(dec):,} spellings for {len(spell)} plaintext units (single letters and letter pairs). Every spelling is a Voynich "
          f"word as written in the manuscript, split into a first glyph and the rest. Each first glyph has its own column; a unit's spellings "
          f"under one glyph are listed by how often the Voynich uses them. Full key: `key_{Lg}.csv`.\n",
          "How to encipher, one unit at a time:",
          "1. Inside a line, look at the last glyph you just wrote and pick a first glyph that usually follows it. At a line start, pick one that differs from the opening above.",
          "2. Open that glyph's column and write a spelling of the next plaintext unit from it.",
          "3. Start a new line when the next word won't fit.\n",
          "To decipher, look up each word by its first glyph and the rest.\n",
          "### Single letters: the most common spelling in each of the 10 most common first-glyph columns (EVA)\n",
          "| Letter | " + " | ".join(f"`{g}`" for g in gl) + " | Spellings in all |", "|---|" + "---|" * (len(gl) + 1)]
    for u in letters:
        cells = [(f"`{g}{''.join(top(u, g))}`" if top(u, g) else "·") for g in gl]
        md.append(f"| {u} | " + " | ".join(cells) + f" | {sum(len(v) for v in spell[u].values())} |")
    md += ["\n### Test: Genesis 1:1–3 (Luther 1912)\n", "Plaintext as enciphered (spaces dropped, then cut into units):\n",
           "```", " ".join(units), "```\n", "Ciphertext in EVA, one manuscript-width line per row:\n", "```"]
    md += [".".join("".join(w) for w in ln) for ln in lines]
    md += ["```\n", "Deciphered by key lookup:\n", "```", back, "```\n",
           f"- Round trip: {'exact' if back == plain else 'MISMATCH'} ({len(units)} units, {len(words)} words, {len(lines)} lines of about {width} glyphs).",
           "- The ciphertext reuses Voynich words, so it looks like Voynichese by construction. It does not show that the manuscript was made this way: "
           "this key fails vocabulary traits the manuscript has (T335, T336).\n"]
    (od / f"demo_{Lg}.md").write_text("\n".join(md)); print("\n".join(md))

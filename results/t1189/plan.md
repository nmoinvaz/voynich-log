# T1189 plan: replay of T797

Written before any replay run. Base: origin/main 243716fa. T797's script and results date from 311e0507.

## Command

T797 committed one script, `scripts/t797_source.py`. Its usage line is `t797_source.py REPO BIBLES SCRIPTS DL OUTDIR`.
It has no seed, no random draw, no pool and no solver. It runs unchanged, no patched copy:

```sh
cd <worktree>
nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t797_source.py \
  . ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl results/t1189/replay
```

Full replay, no subset. Loading one IT2a file took 0.1 s; the whole run is expected to take a few seconds. Cap: 600 s.
Solver last change on origin/main: 73d38a1c (not called). No drift values.

## Comparison

- `results/t1189/replay/source.json` against `results/t797/source.json`, byte for byte.
- `results/t797/README.md` and `rows.md` are written by hand. Each number in them and in F890 is checked against the
  replayed source.json, the producers' logged files (gate and score files of T721, T724, T772, T778, T793) or the
  producers' code. `scripts/t1189_check.py` does the recounts that source.json does not carry.

## Decisive numbers

All counts in source.json and F890: units per reading (452/465, 569/572, 181/190), 4,005 of 4,023, 18, 0, and the
T721 overlap (419, 33, 46).

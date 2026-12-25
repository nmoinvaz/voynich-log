# T1803 hash seed check

**Pass.** Both runs gave the same reports and exit codes. The runner
caught the known variation at 052a23b8. The fix at 3f923b2d passed.

| Command or control | First difference | Exit |
|---|---|---:|
| Set iteration | stdout line 1 | 1 |
| Sorted set | Byte-identical | 0 |
| 052a23b8 | stdout line 49 | 1 |
| 3f923b2d | Byte-identical | 0 |
| Mixed outputs | stdout line 1, two files at line 2, third file identical | 1 |
| Constant output with `-I`, `-E` or `-BsI` | Byte-identical, warning on stderr | 0 |
| Missing executable, missing file, failed command or bad usage | No verdict | 2 |

The planted set failed before the historical runs. Its first word was
red, blue and orange at seeds 0, 1 and 2 respectively. The file checks
covered binary bytes, CRLF versus LF and early EOF.

## Usage

From the repository root, set `PY` to the 3.14 interpreter. Use one
`--out PATH` per file. The command must overwrite each named file on
every run. It runs in the current directory and leaves the last run's
files in place. Stderr passes through. Captured bytes must fit in memory.

```sh
nice -n 10 "$PY" -B -s scripts/hashseed_check.py --out output.txt -- COMMAND ARG
```

A match covers only these seeds and inputs. A difference can also come
from clocks, randomness or other state shared between runs. With `-I`
or `-E` the interpreter ignores the seed, so a match proves nothing
about seed sensitivity.

## Repeat the controls

Use a fresh scratch directory for `d`. The historical revisions differ
in only two scripts. The other changed script is a separate entry point.

```sh
d='<scratch>'
dl=~/Source/voynich-log/dl
repo=~/Source/voynich-research
nice -n 10 git archive 3f923b2d scripts > "$d/scripts.tar"
nice -n 10 tar -xf "$d/scripts.tar" -C "$d"
nice -n 10 git show 052a23b8:scripts/codebook_models.py > "$d/scripts/parent.py"
cat > "$d/set.py" <<'PY'
import sys
words = {"red", "green", "blue", "orange", "yellow", "violet"}
print(*(sorted(words) if sys.argv[1:] else words))
PY

check_seed_output() {
    nice -n 10 "$PY" -B -s scripts/hashseed_check.py -- "$PY" -B -s "$@"
}

check_seed_output "$d/set.py"
check_seed_output "$d/set.py" sorted
check_seed_output "$d/scripts/codebook_models.py" "$repo" "$dl/bible" "$d" "$dl"
check_seed_output "$d/scripts/parent.py" "$repo" "$dl/bible" "$d" "$dl"
```

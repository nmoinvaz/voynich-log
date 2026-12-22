# Controls before agreement

The independent reader reproduced all 51 archived T793 IT2a spacing-only moves by
locus, glyph offset and both word indices. The check uses the same T442 token
conventions and cached files. It reconstructs the residual alignment from token
endpoints and uses T793's output only as the expected set.

| Deliberate fault | Failure observed |
|---|---|
| switch | switched left boundary |
| glyph | changed stream |
| drop | T793 exact set |

The fixtures also check a changed word index, both and neither, exclusion of
alternate marks and the cap on length bins. No neighbor agreement on manuscript
cuts was scored at this stage.

From the repository root run the following with the project's Python environment.
Append an argument from the table to exercise its failure.

```sh
nice -n 10 python3 -I -B scripts/t798_controls.py "$HOME/Source/voynich-log/dl"
```

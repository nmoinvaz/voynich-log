# T813 · Stability of T790 under reading choices

[Issue 416](https://github.com/nmoinvaz/voynich-log/issues/416) at `ffb9d723`. Correction check for
F884. The published scores and T807 exposure are known. The new comparisons are exploratory.
No new hypothesis about A. Use T790's original script, original plan and hash, with the
existing seeds, input selection, gate, controls, null, bar and call.

| File set | ZL3b | IT2a |
|---|---|---|
| V0 | Original | Original |
| V1 | Second branches | Original |
| V2 | Question barriers | Question barriers |
| V3 | All omission barriers | All omission barriers |
| V4 | Second branches then question barriers | Question barriers |

* Select the second member of every alternative at a transcription locus simultaneously,
  including three-way groups. Leave comments alone. This differs from T807's union of
  one-at-a-time changes. Retain T790's selection on the resulting text.
* Wait for T809's barrier definition before V2–V4. Resolve the selected branch before
  testing a word. Use T790's P reader, brace contents, separator handling and exclusions.
  A question barrier blocks a dropped token containing `?`. An all-omission barrier blocks
  any dropped nonempty token. Preserve the original treatment of drawing gaps.
  Write the surviving runs of a P line as consecutive nonempty P fragments, so T790
  inserts its native break between runs. No sentinel becomes a word. This changes the
  page's pair graph and control layout as well as the windows. Ignore empty fragments.
* Generate transient variant files under this directory. Commit only digests, scripts,
  aggregate outputs and reports. Verify layout and counts, the IT2a identities and the
  V2 and V3 surviving windows against T809. Check synthetic edge, middle, adjacent,
  mixed and third choices and an intentionally broken case.
* Run T790's selftest, then gate (also writes counts) and controls in both readings.
  Commit before score. Require all V0 JSON files including the score to match the
  archived bytes before any variant. Repeat every phase and check output bytes.
* Use unrounded strict `X > bar` per cell. A hold requires B to clear its own bar in
  both readings of every variant, with B gates and pooled gates and controls passing.
  Report failed gates separately from below-bar cases. Give T790's full original
  call and pooled and A cells beside this B check. No changes to the ledger.

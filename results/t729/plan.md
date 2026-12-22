# T729 plan: do restarts after a stem carry the opening pairs in GC2a?

Rule as filed in #332. Step 1 is a check, run before any pair count: does GC2a mark drawing gaps inside lines with its own markup, and how many of T721's 452 ZL post-stem pairs does it reproduce at the same loci? If it marks none, stop and report. Only if it does: T721's and T724's statistics on GC2a's own gaps, with the 1.37 gate (20 trials, 16 needed) committed before any GC2a count.

Step 1 (`scripts/t729_marks.py`, output `marks.md`) lists GC2a's inline tags, compares every non-alphanumeric symbol at ZL's gap loci with the other loci, and checks the one enriched symbol's position against the gap. No pair, seven-pair total or O/E was computed. Result: GC2a marks none, so the task stops here. See `notes.md`.

# Null screen progress

## 23:06 PST 2026-12-19

- Read S74 (nulls in a letter cipher: solver finds none) and S81 (line-start added glyph).
- RULES.md: N1 (bridge transparency, post-hoc null words), N2 (left-unlinked + constant page rate, on-the-fly nulls), N3 (null prefix glyph), written before running.
- nulls_gen.py: T331 model text, seed 7, no nulls and with on-the-fly nulls (realized share 3.9% A, 4.0% B at nominal 5%). Seed 8 running.
- N1/N2 (nulls_screen.py -> n1n2.jsonl, n1n2.md): positive controls FAILED (A 0/4 at 5%; N2 B 2/4). Negatives 0 flags everywhere. Cause: per-side se gate, A has 2 testable types. Voynich values not interpreted.
- rho values behave as predicted: post-hoc plants rho_B ~1, rho_L/rho_R ~0; on-the-fly plants rho_R ~1, rho_L/rho_B ~0.
- Next: N1b/N2b exact likelihood-ratio variant + mixture share (rules in RULES.md), new seeds.

## 23:05 PST

- N1b (exact per-type LLR): positive 12/12 A and B at 5%; Latin false flags 2/3 -> control-failed (specificity). N2b: confound confirmed (T331 fixed-spelling units y, aiin, daiin look like on-the-fly nulls). Mixture: floor -> control-failed.
- N1c (all three sides required, fresh controls): A 10/12, Latin B 2 -> control-failed. Stop rule: Voynich 0 flagged types under N1, N1b, N1c in both layouts.
- N3 (null affix glyph): all positive controls pass; T331 0; Latin 2 per layout -> control-failed; Voynich every glyph psi -0.09..0.32 (fitted, not transparent).
- N4 (class CMI): gibberish control failed (MI dilution). N4b (class LLR shift): gibberish passes, one-glyph fails, negatives pass; Voynich hapax shifted (A z 3.1, B 6.4).
- E1 (exploratory): B hapax shows all three post-hoc-insertion signs (left 3.8, bridge 2.9, right 4.1); A hapax edges only.
- E2 (confirmation): IT2a B reproduces (3.6, 3.0, 3.3; page-matched bridge 4.3); ZL B halves: bridge 1.5 and 0.6 -> undecided by the fixed rule.
- Next: exploratory section breakdown and token listing (E3).

## 23:08 PST: final

- E3: B hapax signal sits mostly in sections S (left 2.5, bridge 2.3, right 4.2) and B (2.2, 1.3, 2.4). E3b: survives removal of paragraph first lines (ZL bridge 2.6, IT 2.0). E4: bridge link confined to B hapaxes (ZL 3.9, IT 4.0; types seen 2+ times about 0); edge shifts are partly a frequency artifact.
- Exploratory estimate: about 17% (bridge-based, roughly 6-29%) of B mid-line hapax tokens behave like words inserted after the junction was fitted, about 0.5-2.4% of B tokens. Undecided under E2 (page halves 1.5 / 0.6).
- Verdicts: N1/N1b/N1c control-failed (Latin specificity, A power), Voynich 0 flags throughout; N2/N2b control-failed (fixed-spelling confound); N3 control-failed (Latin), Voynich every affix fitted; N4 control-failed (power); N4b control-failed (one-glyph), gibberish control passed; E1-E4 exploratory.
- Report delivered to the coordinator.

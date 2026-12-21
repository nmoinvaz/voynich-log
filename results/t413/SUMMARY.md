# T413: new structure on the page (issue #39)

Archive revision 816e49d8. Transcriptions ZL3b-n and IT2a-n. Each sub-test fixes its process, falsifier, controls and rule in its
script's docstring before running.

| Sub-test | Verdict | Key numbers | Controls | Caveats | For the log |
|---|---|---|---|---|---|
| T413a labels in their own page's text | control-failed | L_lab (own-page over same-section presence, size-matched windows) ZL 1.09 (.91-1.29), IT2a 1.08 (.92-1.30); R vs matched text words 1.10 / .98 | Latin negative pass (R .09); Latin 25% plant FAIL (R .76, CI .55-1.12) because Latin words are 3x page-bound (L_txt 3.2) against the Voynich's 1.0-1.2 | Voynich not scored by the rule | The own-page label test can't be scored with a Latin control: Latin words are three times more bound to their page than Voynich words, so the planted labels don't stand out. |
| T413a2 label power (exploratory) | exploratory | real L_lab 1.09 / 1.08; section draw 1.15 / 1.05; 10% plant 1.98 (1.72-2.26) / 1.69 (1.45-1.95); 25% plant 3.00 / 3.03 | Voynich text kept, labels replaced | designed after T413a's failure and after seeing its numbers | Exploratory: labels recur in their own page's text no more than words drawn at random from the section; fewer than about one label in ten is a word of its page's text. |

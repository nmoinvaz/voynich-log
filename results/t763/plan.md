# T763 · Which positional counts move when rare words stay?

[Issue 366](https://github.com/nmoinvaz/voynich-log/issues/366).
Audit only. Freeze the repository at 5621a759 for the script, task,
result and finding inventories. Never execute the studies or edit their
outputs. Exclude T413d and T418 from scoring because T762 covers them.

## Inventory

Scan scripts statically for T328 imports, calls, wrappers and copies
of the paragraph loader’s deletion rule, including the earlier vx,
T130, T414 and T434 implementations. Trace downstream users. Separate
mere imports, validation use, token pools without a positional claim,
and readers that keep an invalid slot or reject a whole line. Reconcile
the producers with results paths, task metadata, result names, source
references and the result_file column of findings.csv. Keep multi-result
tasks and corrections visible. Report unresolved links.

## Position check

Keep parsing, layout and language selection fixed. Change only the
acceptance of words composed of lowercase EVA and complete @ddd;
units, as in T621. A question mark or malformed code still disqualifies
a word. Track physical token locations, including repeated spellings.
Compare with T328 and T621 on the same inputs. Require the T760
inventory of 16/234 shifted ZL A heads and 7/475 B heads.

For both ZL3b-n and IT2a-n count shifted first words, last words,
paragraph heads and words after drawing gaps. Also check page heads,
continuing lines and relevant subsets where identifiable. Use the
union of matched physical units. Added and lost units count as shifted.
Identify exact input frames separately from screening counts when
later filters, fitted samples or external inputs would require study
reruns. For a pool without an edge-defined unit give no edge percentage.

Flag strictly above 2% for any applicable positional denominator.
Report per-language and combined counts. Treat flags as a rerun queue.
No finding changes by this audit. Keep coverage limits explicit.

Check synthetic rare words at each position, chain and gap behavior,
repeated spellings, line loss, invalid tokens, strict endpoints,
script discovery and result links. Deliberately break inputs to make
the checks fail.

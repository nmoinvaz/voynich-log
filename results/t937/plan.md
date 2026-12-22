# T937 · Short final words in recorded circular texts

[Issue 540](https://github.com/nmoinvaz/voynich-log/issues/540), base cdf06d19.
Use T442.read unchanged on ZL3b-n and IT2a-n under dl/ivtff. Include only
Cc loci within its numeric folio scope, all hands and languages. Keep at least
five tokens and require every token to match [a-z]+. Reject the whole locus
otherwise. T442 uses the first alternative, removes comments and braces,
retains brace contents and splits on dots, commas, <-> and <~>. T409 G counts
cth, ckh, cph, cfh, ch and sh as single glyphs. Short means one or two glyphs.

## Frozen gate

Freeze the SHA256 of the UTF-8 repr of sorted ((page, numeric locus), 1, n−1, k)
tuples, with k short tokens among n. The pilot used sorted tokens. Example
records were inspected for markup before filing. No endpoint count was made.

| Reading | Loci | Pages | Variable | Tokens | Cut | SHA256 |
|---|---:|---:|---:|---:|---:|---|
| ZL3b | 40 | 23 | 36 | 1050 | 11 | 7afc0f15ced0385943066133bb9981d57ded6912c4d421acc3ceb370fb0dfa26 |
| IT2a | 49 | 24 | 43 | 1281 | 11 | fff11478e798284556188fe7d6532c77ee431e47dc273365d9c0254fb71b75d7 |

Check tokenization and reject a swap of the ends. Exhaust toy rotations with
ties and constant cases. Verify the exact distribution against a convolution
of integer rotation counts. For the gate, draw from T862's integer weights
in ascending X order as in T882. Multiply the weight for X by 4^X for the
plant. This gives each short final four times the odds within its locus.
The threefold pilot had excessive risk of missing the simulation gate in ZL.
Use Random(937) once, ZL then IT, null then plant. Require exact size ≤ .05
and power ≥ .80. Of 200 draws per arm require ≤16 null calls and ≥160
planted calls in each reading. Any miss means control-failed. Commit this
gate before counting actual short finals.

## Score

X counts eligible loci with a short last token. Under independent uniform
rotation of each locus, each token has probability 1/n of being last.
Convolve the Bernoulli laws with probabilities k/n and use the inclusive
upper tail. Supported at p ≤ .05 in both readings, refuted at the gated
size if in neither, undecided if in one. Report first slots and the shared
eligible subset (same page and numeric locus) separately without a verdict.
List pages to show possible dependence among recorded cuts on a page.
The recorded boundary need not be the writer's physical finish.

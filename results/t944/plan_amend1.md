# Amendment 1 (made after control (b) output, before any manuscript count)

Control (b) as planned (chain trained on ZL3b types, each once) read neither/high at .45 to .46 with about
17,700 types in 34,233 tokens: a chain trained on types has no word-frequency structure, so the stream has
almost no repeats. The plan's expected result (high) was a specification error of mine, not a pipeline fault.
Output kept in controls_v1.csv. Control (a) passed (Latin .12, English .20, German .22; all low).

Amended (b): the chain is trained on the ZL3b word tokens (each token once, so frequent words weigh more),
words drawn glyph by glyph, 34,233 tokens, 3 texts. Expected high, as T938 reports .59 to .62 for its
Voynich-trained chains. The manuscript scoring rule is unchanged. Labeled post hoc.

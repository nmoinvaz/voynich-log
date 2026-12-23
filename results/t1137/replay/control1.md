## T450 control 1: table reproduction

- literal and Platzek builds agree cell by cell (84 columns): pass
- 84 columns: pass
- 20 distinct cells in every column: pass
- table positions 1680, distinct cell strings 816
- 1680 positions: pass
- BCTB sits in 7 columns (Eco): ['bcd', 'bce', 'bcf', 'bcg', 'bch', 'bci', 'bck']: pass
- bcdt only in column bcd: pass
- TableSeq: 150000 words, 816 distinct cells, equals the table's 816: pass
- TableCol: 150000 words, 816 distinct cells, equals the table's 816: pass
- TableRand: 150000 words, 816 distinct cells, equals the table's 816: pass
- FigRot: 150000 words, 84 distinct cells, equals the table's 84: pass
- FigRand: 150000 words, 84 distinct cells, equals the table's 84: pass

Control 1 passes: True

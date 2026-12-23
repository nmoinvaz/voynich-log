# Pass-1 parse conventions (fixed before any count)

- Page: one `<fNN?>` header of ZL3b-n.txt, in file order; attributes $Q $B $L $H from the header.
- Words of a locus line: every `<...>` group is replaced by a word break; `[a:b]` keeps a; `{x}` keeps x;
  apostrophes dropped; split on `.` and `,`; empty pieces dropped.
- Paragraph: lines whose locus type starts with P. A line flagged `@` or `*` starts a paragraph;
  `+` and `=` continue it.
- Page text size: words in all P lines of the page.
- Eligible sheet: a bifolio ($Q+$B) with four pages, each of at least 30 words, whose inner faces
  (first leaf's verso, second leaf's recto) are not consecutive in the order.
- Foldout: folio id with a digit after r or v.

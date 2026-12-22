# T794 · Paragraph boundaries

Freeze [#397](https://github.com/nmoinvaz/voynich-log/issues/397) at eb45a929.
Use all files in T783's checked IVTFF and earlier ZL manifest. No study scores or ledger edits.

* Match exact folio panel and numeric P locus. Record explicit `<%>`, `<$>` and
  locator `@` separately. A source without a given marker has no coverage for
  that field. A source with neither explicit mark has no role or pair coverage.
* Split at page changes, explicit starts or the previous explicit end. Repeat
  with `@` accepted as an additional start for the T328 family. Use native
  P order. Roles in order of precedence are only, first, last, second, middle.
  Give both roles and raw marks. A two-line paragraph's second line is last.
* For line roles require identical neighborhoods (up to two preceding P loci
  and one following P locus on the page). Treat inserted or absent neighbors
  as coverage loss. For links require the pair to be adjacent in both sources.
  Count gained and lost within-paragraph pairs separately. For membership
  comparisons require all original members and bounding neighbors to be
  contiguous. Do not bridge omissions. Keep T760's explicit heads separate.
* Trace T763 producers through F883. Freeze ZL3b units. Test the role, membership
  or link the study uses. Keep the T707 ordered bins separate. Flag changes
  strictly above 5% of original units. Report missing units separately and
  show comparable-only shares. Label parent samples where fitted filters or
  exact keys are unavailable. This screen says nothing about the resulting scores.
* First validate synthetic split, join, missing, insertion, marker coverage,
  role precedence, locator mode and threshold examples. Require agreement with
  the archived T760 and T328 head counts and pair/position inventories where
  available. Check deliberate failures and reproduce generated tables.

# T652 · Candidate inventory

These are the source and region rules fixed before the power check. No transcription is
redistributed. Transformations include region selection, tokenization, case and mark folding
and exclusion of likely continuations. Use the versions in these links under the cache root
`~/Source/voynich-log/dl`. T641 [credits, hashes and versions](../t641/sources.md) and
[all twelve samples](../t641/plan.md) apply unchanged. These include Latin B3 and French F1
and B2, the three prior witnesses long enough for this study.

## V · Vienna HTR Winter School, late medieval Latin group

Use the [2025 transcription release](https://zenodo.org/records/17911438), CC BY 4.0.
The [inventory, transcribers, manuscript links and review caveat](https://github.com/HTR-School-Vienna/2025--late-medieval-latin/blob/1c77183a7ac1bbc0be6371362ff63ba1b77f658d/README.md)
identify the PAGE XML folders under `t652_vienna25/src`. Use all six available chronicle
samples, excluding marginalia, Dalimil (possible verse) and folders labeled under review.
The inventory inconsistently assigns the unreviewed folios 68v–75v to different shelfmarks.
The [guidelines](https://github.com/HTR-School-Vienna/2025--late-medieval-latin/blob/1c77183a7ac1bbc0be6371362ff63ba1b77f658d/guidelines.md)
mark word splits with ¬. Treat these as explicit, without guessing additional unmarked
splits from vocabulary. The editors omit multi-line decorated initials.

| ID | Shelfmark | Date | Prose |
|---|---|---|---|
| V02 | Praha NKP I C 24 | 1450–1499 | Pulkava chronicle |
| V06 | Praha KNM VIII F 49 | 1400–1449 | Pulkava chronicle |
| V17 | München Clm 476 | c. 1476 | Pulkava chronicle |
| V19 | Praha NKP I D 10 | 1450–1499 | Pulkava chronicle |
| VA | Wien ÖNB 3445 | c. 1485–1496 | Piccolomini history |
| VC | Wien ÖNB 508 | 13th c. | Cosmas chronicle |

The unit is a prose work. Chronicles can include short verse quotations, particularly
[Cosmas](https://is.muni.cz/el/phil/podzim2017/LJMedB25/um/seminar_3/Cosmas_Chronica_Bohemorum_English_legendary.pdf).

## D · German prose, Faithful Transcriptions

Nicole Eichenberger and Hedwig Suwelack, [Faithful Transcriptions 1.0](https://zenodo.org/records/5582483),
CC0. Under `t652_berlin` use the combined ZIP and one `_all_transcriptions.xml` per manuscript
to avoid duplicating page files. Use TEI line and word elements within each surface.
Retain the written abbreviation branch and discard expansions, notes and deletions.
Use the explicit word link to a preceding fragment, including on first lines, or a preceding
hyphen marker. No additional vocabulary guesses. Check all archives' raw physical line counts.
Only four have even 1,000 lines before filtering. Only these enter the prose screen.

| ID | Manuscript | Date | Prose |
|---|---|---|---|
| D1 | Berlin Mgf 1108 | 1472 | History Bible |
| D2 | Berlin Mgf 1413 | mid 15th c. | History Bible |
| D3 | Berlin Mgf 516 | c. 1457–1460 | History Bible |
| D4 | Leipzig UB 688 | 14th c. | German sermons |

The library identifies [the three narrative Bibles](https://blog.sbb.berlin/vom-text-zum-bild-vom-transkribathon-zur-kunst-und-bildgeschichte/)
and [the sermon manuscript](https://lab.sbb.berlin/ubl-ms-688/).

## H · Herne, Middle Dutch prose

Wouter Haverals and Mike Kestemont, [The Middle Dutch Manuscripts Surviving from the Carthusian
Monastery of Herne (14th century): Constructing an Open Dataset of Digital Transcriptions](https://ceur-ws.org/Vol-3558/paper941.pdf),
Computational Humanities Research Conference, Paris, December 2023, table 1.
[CC BY 4.0 release rc0-0](https://zenodo.org/records/10005366).
Use `t652_herne/spreadsheets.zip`, manuscript_data_metadata.xlsx. The original region text
retains newlines. Ignore expanded text, linguistic annotations and code. Use Middle Dutch
paragraphs or unlabeled regions only. Use the following named works within the manuscripts,
excluding adjacent material whose genre or boundaries are less certain. Where authors
also wrote verse, use prose letters or treatises only. Use the full T641 split heuristic.

| ID | Shelfmark | Date | Prose | Region content |
|---|---|---|---|---|
| H1 | Bruxelles KBR 1805–08 | c. 1395 | Gregory, Dialogues | dialogenGreg1_3, dialogenGreg4 |
| H2 | Bruxelles KBR 2485 | c. 1373 | Benedict's Rule | regelBened |
| H3 | Bruxelles KBR 2849–51 | 1375–1400 | Acts | handelingenapostelen |
| H4 | Bruxelles KBR 2877–78 | 1350–1400 | Hadewijch, letters | HadBrief |
| H5 | Bruxelles KBR 2879–80 | 1325–1350 | Hadewijch, letters | HadBrief |
| H6 | Bruxelles KBR 2979 | c. 1350 | Matthew | evangMat |
| H7 | Bruxelles KBR 3091 | 1350–1375 | Ruusbroec, Tabernacle | tabernRuusbr |
| H8 | Gent UB 941 | c. 1350 | Hadewijch, letters | HadBrief |
| H9 | Paris Mazarine 920 | 1325–1400 | Ruusbroec, Seven Enclosures | sevenslotenRuus |
| H10 | Paris Arsenal 8224 | c. 1350 | Seuse, Horologium | horlogium |
| H11 | St Petersburg BAN O 256 | 1325–1350 | Gospels | evangMath, evangLuc, evangMarc, evangJoh |
| H12 | Wien ÖNB SN 12.857 | 1375–1400 | Gospels | evang |
| H13 | Wien ÖNB SN 65 | 1375–1400 | Seuse, Horologium | horlogium |

The other spreadsheet entries are outside this selection of unambiguous prose works.
Gent 1374 and Wien 13.708 include rhyming histories. KBR 2905–09, 3093–95 and Wien 12.905
are compilations excluded for genre uncertainty. Philadelphia Lewis E 199 is missing from
the paper's dated list. Report the inventory counts of these excluded entries separately.
Most Herne transcriptions include automatic readings. This is a convenience sample with
shared scribes and repeated texts.

## P · Paris chapter registers

Julie Claustre, Darwin Smith, Sergio Torres Aguilar and colleagues,
[e-NDP ground truth v1.0](https://zenodo.org/records/7575693), CC BY 4.0. The registers
cover 1326–1504, administrative prose over 98% Latin. In `t652_endp/xml-only.zip` cache
the XML-bearing tail of e-NDP_dataset.zip (bytes 905265614–913791911 inclusive). Read the
PAGE XML only. The only explicit register in the filenames is LL123 (P1). Keep its
main text regions of at least ten alphabetic lines and exclude dummy blocks. Short notes
and numbering lie outside them. Dates and attendance lists embedded in text can survive.
Apply the full T641 split heuristic. The remaining FRAN image series and unnamed pages
lack secure register boundaries. Report their inventory, never pool them as a manuscript.

## Other collections screened

The [HTR-United catalog](https://github.com/HTR-United/htr-united) and
[CATMuS inventory](https://catmus-guidelines.github.io/datasets.html) served as discovery
aids. No automatic aggregate was used as a witness. Collection-level exclusions include
[Vienna 940](https://github.com/HTR-School-Vienna/2024--carolingian-latin/blob/0f8907aa8544ed3f66c38fd6f509035cb5b7e8ed/LICENSE.md)
(ShareAlike despite divergent catalog metadata), [Capitularia](https://capitularia.uni-koeln.de/resources/downloads/)
(ShareAlike in TEI), [Bielefeld Anglicana](https://huggingface.co/datasets/digital-history-bielefeld/image-text_anglicana-legal-texts)
(Open Government Licence), and anonymous or mixed short archival extracts. No measurements
were made on sources with incompatible rights.

## Input checks

[SHA256SUMS](SHA256SUMS) pins the new inputs, including the dated Vienna inventory
and processing guidelines. The Vienna team expands abbreviations and normalizes i/j
and u/v. Lowercase u and uppercase V are distinct in the source. Folding case does
not undo that editorial convention. Region line counts exclude blank placeholders,
which are particularly common in H6, H8, H10 and H11.

Recreate the Paris cache file with the following request from the download root.

```sh
nice -n 10 curl --range 905265614-913791911 -fsSL -o t652_endp/xml-only.zip https://zenodo.org/api/records/7575693/files/e-NDP_dataset.zip/content
```

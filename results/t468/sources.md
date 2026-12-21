# T468 sources

The works are all printed before 1929 (in fact before 1700) and are public domain. The files stay in `dl/`, not in git.

| Text | Edition of the Latin | Transcription | URL |
|---|---|---|---|
| Agrippa, De occulta philosophia libri III | 1533 | Latin Wikisource, Pagina: namespace of the 1533 djvu, proofread level 3 for most pages (CC BY-SA) | https://la.wikisource.org/wiki/De_Occulta_Philosophia_libri_III (MediaWiki API, `prop=revisions`) |
| Heptameron, attributed to Pietro d'Abano | Latin of the 1559 printing | J. H. Peterson's digital edition; the page claims copyright on the edition (all rights reserved). Only the old Latin column is used, locally, for counts | https://www.esotericarchives.com/solomon/heptamer.htm |
| Ars notoria | Latin as printed with Agrippa's Opera, about 1600 | J. H. Peterson, transcription CC BY 4.0; only the old Latin column is used | https://esotericarchives.com/notoria/notoria.htm (copy already in `dl/magic/`) |
| Menghi, Flagellum daemonum (several printings) | 1577-1727 | archive.org OCR | rejected: OCR too poor |
| Locatellus, Exorcismi potentissimi (OCR exorcism manual) | 1680 | archive.org OCR | https://archive.org/details/per_witchcraft-in-europe-and-america_locatellus-petrus_1680_580 |
| Thesaurus exorcismorum | 17th century | archive.org OCR | https://archive.org/details/thesaurus-exorcismorum-atque-conjurationum-terribilium-part-1 (not used) |

## Cleaning
- Wikisource: page headers, margin notes, chapter numbers, tables, Greek and Hebrew dropped; abbreviation templates expanded as
  the site renders them; words split over a page joined; front matter before page 17 dropped.
- Peterson pages: only table cells of the Latin column, from the Latin title on (cells with English function words dropped);
  footnotes, bracketed section and page numbers and editor readings dropped.
- All: `&` read as `et`, ligatures and long s spelled out, nasal strokes as `m`, u for v and i for j, runs holding a non-Latin
  letter dropped.
- OCR: running heads and Google stamps dropped, hyphenated line ends joined.

## sha256 of the files read
```
1d5b920fd63b542c5b4c53dd470acf8f4aa1cc57660c46cc6504facd1d68e716  t468_exorcism/locatellus_djvu.txt
acbc25e6bfb5c9f6902bd7349225fe219b60b86d62dbacd6675692d684bceda4  t468_agrippa/all.wiki
dd07784f9e764c8bcf863ce1b6c6e57b560f9edfb8f568361c829c434d2fa238  t468_agrippa/templates.json
07e47f4f3fbf33bc8c20977b179f7a04ea42ca363297cbbb7dcf4f68fe92e234  t468_heptameron/heptamer.htm
1ec6948658975c11d3610369465ee9ab75f8769b5b6c81e43e96bf6ee1d11c48  t468_notoria/notoria.htm
8009179d145b0c1b1517e667407a931df9e011324a153f1fa191daab75f42dac  t468_menghi/flagellum1608_djvu.txt
961b89005d362c59d9b1fd2ab099cc86eac24e1d2552cc45c8b359f1737668ba  t468_menghi/flagellum1683_djvu.txt
b90b9f8122fc322e8f0004bcf15957e57afdc2d6cd4c5ec76092a9465c31f2e9  t468_menghi/flagellum1727_djvu.txt
660458c1cd551d61f7f15f84ccaddd33362bfc9bd22bfdbb813f517d4d87a6c4  t468_thesaurus/part1_djvu.txt
2ae1ee66b52b44c2f04adf98d58dae0741d34b2e69788f32f57e6f8cd0804d20  t468_thesaurus/part2_djvu.txt
5aba1084ef40f31e25821ba5ada3d93ac12dd7f82942f82a5d14d28cf45fd246  t468_thesaurus/part3_djvu.txt
```

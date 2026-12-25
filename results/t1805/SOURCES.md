# T1805 sources

Downloads are in `dl/t1805_books/`, one folder each, never committed. They were read as text only.

## Used

| book | edition | URL | folder |
|---|---|---|---|
| Antidotarium Nicolai, Latin | W. S. van den Berg (ed.), Eene Middelnederlandsche vertaling van het Antidotarium Nicolai, Leiden 1917, with the Latin of the Venice 1471 first print; DBNL transcription, 19 pages | https://www.dbnl.org/tekst/_ant004wsva01_01/ | dbnl |
| Circa instans, Old French | P. Dorveaux (ed.), Le livre des simples medecines, Paris 1913 (13th century manuscript); Wellcome b31364317 OCR | https://archive.org/download/b31364317/b31364317_djvu.txt | b31364317 |

## Fetched and not used

The Internet Archive scans of van den Berg (eenemiddelnederl00nicouoft, OCR too noisy beside DBNL), a second scan of
Dorveaux (BIUSante_131702B), the Latin Circa instans printed Lyon 1582 (BIUSante_pharma_res011020, chapter headings
badly read), Camus 1886 (loperasalernita00camugoog) and circainstans00plat (unreadable manuscript OCR).

## Reading rules

- Antidotarium: Latin is on the odd printed pages. A recipe opens with a word of two or more capitals; the number and
  rubric before it are left out; "Alia" and "Eodem" continue a recipe; the list ends at the closing treatise ("ET").
- Circa instans: paragraphs are numbered in sequence; a chapter opens under a capital heading or at a paragraph that
  gives a degree; footnotes are left out. The initial is the letter block, taken from the longest alphabetical run of
  first words. 205 chapters were found; the book has more, so some chapters are joined to the one before.

## sha256

DBNL pages may hash differently on a new download if the site's frame changes.

```
d5f1fbb4e19f4ed31c7cd078692118d0af3e6c8da39faf889a002447bd4d67ad  dbnl/p0001.html
8b27f5132e442e65fa65911557bc203d577d6a833cc827d438b1e895c6a87746  dbnl/p0002.html
a6294be6940e466b0fb893f2fa9b167c36ebd5a134596206e2fe8ca5f0a89335  dbnl/p0003.html
796f69f899ceea96bde4c4a1be1010ee58e81aaa1fba3e0745b88680ba181011  dbnl/p0004.html
56852f91816474a7cb34e165a3df07974946c50ff167f802b4c57d8f1324d7d0  dbnl/p0005.html
b485077a5a926e30788a645cbb097979cd01fa15d62a1af58446d0a381cbaa82  dbnl/p0006.html
cdda954b9a3b61cfde50b1fa59f042d07b0d96dbf3e8183684f59eca942ce5aa  dbnl/p0007.html
760dbe91a52fb4dbab47e5665b465b371da4fc94e34778ee798b9bc15d78301e  dbnl/p0008.html
5319fd8a546190ef5102880b5ea52d294480988e19132045fc0b4a8abe1738cb  dbnl/p0009.html
55c3b62c9f1df97c1bae231bb6409fdc4e8dbc5bc3ac2badbf1e93f19704e677  dbnl/p0010.html
456d4e7b4932503798b33cb0096a287798a4505d2df08cf9d3bb8c2a4e7be0e6  dbnl/p0011.html
5e5ee36102d7b0091b165057a1c48f6ca3bd8d42c6a5d76ac0de2ed24817cf07  dbnl/p0012.html
84a559a5bfc0fb5ffc177746cdc752f9d9433cfb72f03c1a3c8f49be6ed11edb  dbnl/p0013.html
d1927a9dae01e67038b18857c1105aaa7a27f45cf98e0b79745834ffcd9f4021  dbnl/p0014.html
878f335a782f096ffc28445c3a2641ac4a2420669ccb4bdc8dbbe5439a7e2858  dbnl/p0015.html
b1bce72c93f55f8dfb8acf1e985b814944c5a7a4256af6c38dd4f24bf1402acf  dbnl/p0016.html
cbaee4654cf0342432a4910857ade2931e0adc2dc8a0bcc491a8aced8989a155  dbnl/p0017.html
242086298304709d177461b4770ee17e2a327484e9ccc19824a8023046409adf  dbnl/p0018.html
aaa134b14a54f329add462ce3d090c88460479ae01f266c0d5fa2382eef0be7c  dbnl/p0019.html
00fe59528356438b6c8a5f3fd73fcb2e05a1a1a92c9d8a09f611f0efd76623cd  b31364317/b31364317_djvu.txt
ab1bdf61fd80644e8c5b9ffbc925fcfca776a9d8d8e6aff9a11661d89afb9bb9  BIUSante_131702B/BIUSante_131702B_djvu.txt
a0900433afe9b2e01896d13e39982d12980c73655fe59bdb56ea1ef491761a41  BIUSante_pharma_res011020/BIUSante_pharma_res011020_djvu.txt
3224e7a55e70065d7f0a3677dfe6acccfe394c3efe5d8cca9bad6be1cf8836cb  circainstans00plat/circainstans00plat_djvu.txt
3dbb8d39201363d46689611ba2d28974cdfb23f50fb4dd3aef8e8d0911d37131  eenemiddelnederl00nicouoft/eenemiddelnederl00nicouoft_djvu.txt
032e9205e7dc16302862b33f84e22c07e52286541b18fa1718b2e1622e11b2a8  loperasalernita00camugoog/loperasalernita00camugoog_djvu.txt
```

# T451 sources

All fetched 2026-12-21 as data only; read with `python3 -I`. Not redistributed.

| File | URL | sha256 | Terms |
|---|---|---|---|
| `dl/t451_plants/macer.json` | https://la.wikisource.org/w/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&titles=De_viribus_herbarum&format=json&formatversion=2 | f6f50cf911530149d38a9b432d1376c1b576248c224763ee8da5c1a7679d0793 | Wikisource text (CC BY-SA); Macer Floridus, 11th c., public domain work (Panckoucke edition) |
| `dl/t451_plants/hortulus.json` | https://la.wikisource.org/w/api.php?action=query&prop=revisions&rvprop=content&rvslots=main&titles=Hortulus&format=json&formatversion=2 | a407caf432a5c435757bb82aec2d72c2ac95427584885199a232705b95e34581 | Wikisource text (CC BY-SA); Walahfrid Strabo, 9th c., public domain work (Migne) |
| `dl/t451_stars/IAU-CSN.txt` | https://www.pas.rochester.edu/~emamajek/WGSN/IAU-CSN.txt | 84fac0c90f1b19abc491c2793469e0caa7b003ad1bc93a790ca41147010d0eb0 | IAU WGSN catalog, CC BY (header of the file), last updated 2022-04-04 |

Existing files checked and not used:

* `dl/dioscorides/dioscorides.xml` is Wellmann's Greek edition (Perseus, CC BY-SA). No chapter headings with plant names; the chapters open with running text. No Latin names.
* `dl/stars/try.out` is a CDS 404 error page, not star data.
* `dl/astrolabe/` (T390's retes) is not in this checkout.

Extraction:

* Plants: headings `==N. Name.==` of both poems (Macer 77, Hortulus 23 less the cultivation chapter and duplicates) give 90 distinct names, 2 of two words (Elleborus albus, Elleborus niger).
* Stars: IAU names whose designation is `HR` and approval date is 2017-09-05 or earlier: 285 names, all one word. These are modern spellings of Arabic, Greek and Latin star names, not the forms engraved on medieval astrolabes.

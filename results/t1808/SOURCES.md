# T1808 sources

All texts are ancient or medieval works out of copyright. The files are local analysis copies under
`~/Source/voynich-log/dl/` and are not committed. Retrieved 2026-12-25 unless the file was already on disk.

| File | Work | Edition and terms | URL | sha256 |
|---|---|---|---|---|
| `pliny/phi0978.phi001.perseus-lat2.xml` | Pliny, Naturalis Historia 28-32 | K. F. T. Mayhoff, Teubner 1906; Perseus, CC BY-SA 4.0 | https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/669d3657637ee44fb0aed2c37dd0f95c2b062193/data/phi0978/phi001/phi0978.phi001.perseus-lat2.xml | `113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37` |
| `t1808_corpus/celsus/phi0836.phi002.perseus-lat6.xml` | Celsus, De medicina | F. Marx, Teubner 1915; Perseus, CC BY-SA 4.0 | https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/2a82ab856b090e632d60112e7b38752af0998a09/data/phi0836/phi002/phi0836.phi002.perseus-lat6.xml | `5a0d5e3f85f635abe2292d7d5c5defb429ee82ff58c7280acf3f8802e750a89a` |
| `apicius/apicius1.shtml` | Apicius, De re coquinaria 1 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/apicius/apicius1.shtml | `d22ef5f8573c68f53d1702a60a6ad9f1f6098b29f316fc855fbd8ba9d43bb567` |
| `apicius/apicius2.shtml` | Apicius, De re coquinaria 2 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/apicius/apicius2.shtml | `23a308a162736b93709995f4fb453ba87ed3319a4fd686245a75a64a7c4bafff` |
| `apicius/apicius3.shtml` | Apicius, De re coquinaria 3 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/apicius/apicius3.shtml | `aa4768f7d0e8561703be2e5fa7250e82402e7430cf59fb2f4e30e73425db1db6` |
| `apicius/apicius4.shtml` | Apicius, De re coquinaria 4 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/apicius/apicius4.shtml | `38db70d89f256dfaea1c7214fc7a2881a364ce5501007efd079bc7d2e7ad6974` |
| `apicius/apicius5.shtml` | Apicius, De re coquinaria 5 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/apicius/apicius5.shtml | `4ce5a7c936376aff5201edeef122103f1624f86e463f1a33bdee9ff47c3646d8` |
| `t1808_corpus/cato/cato.agri.html` | Cato, De agri cultura | edition not stated; The Latin Library | https://www.thelatinlibrary.com/cato/cato.agri.html | `89242461fe7402870a864aa56e5f5a5a98c6b4d10570a1c2dea791a5d4d23f64` |
| `t1808_corpus/columella/columella.rr10.shtml` | Columella, De re rustica 10 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/columella/columella.rr10.shtml | `bf0484c26289772b94fabd3522c8582a064801e5a040846d6840603f65d673d8` |
| `t1808_corpus/columella/columella.rr11.shtml` | Columella, De re rustica 11 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/columella/columella.rr11.shtml | `6df5bdd11e459bb9efa5a8822ba642bbc63bbf31f11156bb5dc1086263e2bc7c` |
| `t1808_corpus/columella/columella.rr12.shtml` | Columella, De re rustica 12 | edition not stated; The Latin Library | https://www.thelatinlibrary.com/columella/columella.rr12.shtml | `d378e32a2bc049a47ae5a967fb4348e5189b8a283a4ecc5171f0d34350e21eb6` |
| `t1808_corpus/walahfrid/hortulus.wiki` | Walahfrid Strabo, Hortulus | Migne PL 114, from Corpus Corporum; la.wikisource revision 239749 | https://la.wikisource.org/w/index.php?title=Hortulus&action=raw | `194dad3dcbfa185a6b6d4e6875f8149c102d048a7538f59672088c939db56c66` |
| `t1808_corpus/macer/macer.wiki` | Macer Floridus, De viribus herbarum (held out only) | the edition the page names, Panckoucke; la.wikisource revision 272959 | https://la.wikisource.org/w/index.php?title=De_viribus_herbarum&action=raw | `41ca63622e4fbcc4f52c40d7c9261541c5b6d24ee59ebb2964ece69cee480e26` |
| `regimen/_P*.HTM` (104 files) | Regimen sanitatis Salernitanum | edition not stated; IntraText, Creative Commons | https://www.intratext.com/ | `50fc1a28aecb2923348240a71af28a4d04f0dc4efc481a0516cbc6893528d740` (of the per-file lines in [corpus.jsonl](corpus.jsonl)) |

## Letters used

| Source | Chapters | Held out | Training letters | Held-out letters | v / (u + v) |
|---|---:|---:|---:|---:|---:|
| pliny28-32 | 65 | 10 | 247,496 | 33,537 | 0.147 |
| celsus | 211 | 32 | 505,510 | 64,546 | 0.006 |
| apicius | 64 | 11 | 38,068 | 5,001 | 0.133 |
| regimen | 104 | 11 | 14,183 | 1,745 | 0.173 |
| cato | 163 | 19 | 74,674 | 8,758 | 0.155 |
| columella10-12 | 65 | 14 | 153,259 | 17,107 | 0.140 |
| walahfrid | 26 | 5 | 14,447 | 2,084 | 0.184 |
| macer | 77 | all | 0 | 82,234 | |

Excluded Pliny books: 1-7 (not the genre), 8-19, 20-27 and 33-37 (T1806 benchmark plaintexts and T580 Pliny B).

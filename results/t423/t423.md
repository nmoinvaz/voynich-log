## T423: blind word halves, Naibbe first, then the Voynich

Solver: T347 (Rust), 8 restarts x 4,000,000 moves, units seen 5+ times.

### Naibbe (positive control, Bible-Latin model)

| Segmenter | Seeds | Accuracy, median (min-max) | Words split as the cipher did | Unit types | Text (seed 0) |
|---|---:|---|---:|---:|---|
| mdl | 3 | 0.792 (0.785-0.796) | 0.931 | 436 | `itomiteraearborestaequemitioribussusisvetuptatemprimeecibisa` |
| closer | 3 | 0.013 (0.007-0.018) | 0.209 | 642 | `semense.etenntederomiuntatinatateseriserecutotuodicisosifusi` |

Selected segmenter: mdl (median 0.792 >= 0.6).

### Controls: letters recovered (layout B units)

| Language | Accuracy |
|---|---:|
| Latin | 96% |
| Italian | 98% |
| German | 97% |
| French | 63% |
| Spanish | 59% |
| Portuguese | 97% |
| Czech | 2% |
| Polish | 10% |
| Hungarian | 96% |
| Croatian | 46% |
| Dutch | 97% |
| Greek | 97% |
| Hebrew | 16% |
| Arabic | 30% |
| Turkish | 95% |
| English | 99% |

### Voynich

| Layout | Language | Gain | Control gain | Share | Text |
|---|---|---:|---:|---:|---|
| A | Dutch | +0.0724 | +0.2352 | 0.31 | `.enu.ngate.iseratenuienenen.renena.natuenenalevandssen.re.eu` |
| B | French | +0.0295 | +0.1236 | 0.24 | `c.pare.e.hsip.d.med.roeuedonmoialenusiesesntunudesmesleselel` |
| B | Portuguese | +0.0299 | +0.1723 | 0.17 | `m.tara.a.onor.d.rac.reeiedencaestaseieononstisitascantaietat` |
| B | Latin | +0.0329 | +0.2377 | 0.14 | `u.osas.s.qdea.i.uso.onepiindonrsimcitaededsipspumtondirdeere` |
| B | Hungarian | +0.0442 | +0.3245 | 0.14 | `n.hele.e.usam.t.lev.leaeaterleintenaseararcieceteslertesatet` |
| B | Greek | +0.0564 | +0.4436 | 0.13 | `ο.αςοι.ν.φμιο.ο.οιω.ουτλτουσονπεαςτιεκτειειλλιλοιαονεονστονο` |
| B | Turkish | +0.0551 | +0.4814 | 0.11 | `u.eyin.n.gblu.i.ini.ınaraineonmiiscaleaililgrlrısdonierdaere` |
| B | Italian | +0.0229 | +0.2818 | 0.08 | `f.tone.o.alot.c.men.roetacoccoiitiiereanonattattirconteratet` |
| A | Italian | +0.0174 | +0.2818 | 0.06 | `.ros.oatin.alnoninosanosono.ononoi.olisronoriniconsico.en.ea` |
| A | Latin | +0.0127 | +0.2377 | 0.05 | `.tis.iepit.sucahidisstitici.utitiu.emisticevitubitnumu.ht.eu` |
| A | French | +0.0063 | +0.1236 | 0.05 | `.tan.escel.sstemedensdedete.aleleq.arenteteboleseunere.ql.en` |
| B | German | +0.0143 | +0.3112 | 0.05 | `b.dade.e.orsh.d.lez.heenudendecrdenriseinincnnndendeiheneded` |
| A | English | +0.0194 | +0.4558 | 0.04 | `.hen.etheh.tihevehetthahehe.eheheu.eyethehayahereapire.ih.tu` |
| A | German | +0.0098 | +0.3112 | 0.03 | `.ter.eutet.nisaledeundedese.eteten.eteuteseletereruuhe.et.nn` |
| B | Dutch | +0.0057 | +0.2352 | 0.02 | `v.meve.e.ocet.l.bed.tinstlaareturennenneeeifsisgeereedeenlel` |
| A | Greek | +0.0099 | +0.4436 | 0.02 | `.νος.ειτον.σιτοβοταεστοτετα.εναναυ.ωτοενεταγηνητεεδετο.φν.αυ` |
| A | Hungarian | +0.0061 | +0.3245 | 0.02 | `.ter.eivet.azmevezeiateteme.atetei.ateitemegitulecrine.ot.aa` |
| A | Turkish | -0.0030 | +0.4814 | -0.01 | `.sec.eccad.rcgevadecrlelege.ıdedeo.elacsegemedizentisı.od.aa` |
| A | Portuguese | -0.0031 | +0.1723 | -0.02 | `.mes.esrad.serarateustarere.adedee.ataumeravadareoiime.ed.ee` |
| B | English | -0.0747 | +0.4558 | -0.16 | `h.here.e.itth.h.mel.heotahedheouhetatadstsuituthesheshettheh` |

- Solvable controls: 10 of 16. Verdict: refuted: no language reaches half its control's gain with a .2 lead

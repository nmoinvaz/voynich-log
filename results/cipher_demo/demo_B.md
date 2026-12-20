## Cipher key from Voynich glyph groups (Currier B), and a test encipherment

The key has 4,757 spellings for 427 plaintext units (single letters and letter pairs). Every spelling is a Voynich word as written in the manuscript, split into a first glyph and the rest. Each first glyph has its own column; a unit's spellings under one glyph are listed by how often the Voynich uses them. Full key: `key_B.csv`.

How to encipher, one unit at a time:
1. Inside a line, look at the last glyph you just wrote and pick a first glyph that usually follows it. At a line start, pick one that differs from the opening above.
2. Open that glyph's column and write a spelling of the next plaintext unit from it.
3. Start a new line when the next word won't fit.

To decipher, look up each word by its first glyph and the rest.

### Single letters: the most common spelling in each of the 10 most common first-glyph columns (EVA)

| Letter | `o` | `q` | `ch` | `sh` | `d` | `a` | `l` | `y` | `k` | `s` | Spellings in all |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a | `okedy` | `qol` | `chcthy` | `shdy` | `dam` | `aiir` | `lol` | `ytedy` | `kchedy` | `sair` | 111 |
| b | `otey` | `qokchy` | `chear` | `sheal` | `daim` | `aky` | `lar` | `yshedy` | `kam` | `solkeedy` | 28 |
| c | `otain` | `qotain` | `cheo` | `shor` | `daldy` | `alol` | `lo` | `ypchedy` | `keeey` | `soin` | 24 |
| d | `otar` | `qokar` | `cheol` | `shckhy` | `dol` | `aiiin` | `lkeedy` | `ykar` | `kal` | `sal` | 81 |
| e | `ol` | `qokeedy` | `chedy` | `shedy` | `daiin` | `aiin` | · | · | `keedy` | · | 29 |
| f | `okam` | `qopchdy` | `chedain` | `shedar` | `dairal` | `alaiin` | `lsheey` | `ypchdy` | `kechedy` | `skaiin` | 15 |
| g | `oky` | `qokol` | `chal` | `shecthy` | `dchdy` | `alkain` | `laiin` | `yty` | `kor` | `salchedy` | 36 |
| h | `otaiin` | `qoky` | `cheedy` | `sheckhy` | `dshedy` | `aly` | `lkain` | `yteey` | `kchdy` | `soiin` | 58 |
| i | `okaiin` | `qokedy` | `cheey` | `sheey` | `dal` | `al` | `lkaiin` | `ykeey` | `kar` | `sain` | 42 |
| l | `oteey` | `qotar` | `chody` | `sheky` | `dary` | `as` | `lky` | `ykain` | `kol` | `soraiin` | 22 |
| m | `oty` | `qokchdy` | `chedar` | `shar` | `daiir` | `aldy` | `lkchedy` | `ytchedy` | `keol` | `sairy` | 35 |
| n | `or` | `qokain` | `chey` | `shey` | `dar` | `ar` | `lchedy` | `ykaiin` | `kaiin` | `saiin` | 23 |
| o | · | `qotal` | `chedaiin` | `sheo` | `daiiin` | `alam` | `lshey` | `ytain` | `keeol` | `sshey` | 26 |
| p | `okchy` | `qotody` | `chotar` | `shty` | `dlchd` | `aify` | `lcheal` | `ykchy` | `kais` | `schckhy` | 16 |
| q | `oeeeky` | `qokchsdy` | `chefar` | · | · | · | · | · | · | · | 3 |
| r | `okeey` | `qokal` | `chol` | `shol` | `dair` | `air` | `lkeey` | `yteedy` | `keey` | `sor` | 79 |
| s | `okain` | `qokaiin` | `chckhy` | `sheol` | `dain` | `am` | `lshedy` | `ytaiin` | `kain` | `sol` | 69 |
| t | `okar` | `qokey` | `cheody` | `shy` | `dchedy` | `ary` | `lor` | `ykedy` | `keody` | `sy` | 65 |
| u | `otedy` | `qokeey` | `chdy` | `sheedy` | `dy` | `ain` | `lchey` | `ykeedy` | `kedy` | `sar` | 66 |
| v | `okeol` | `qolchedy` | `chkal` | `sheed` | `dshor` | `airal` | `lain` | `yteeody` | `kaldy` | `saiisol` | 15 |
| x | `ofaramoty` | `qokeoly` | `cheodalol` | · | · | · | · | · | · | · | 3 |
| y | `ota` | `qocthdy` | `chealror` | `shocfhey` | · | · | `lshar` | `yteol` | · | · | 6 |
| z | `okchedy` | `qokeody` | `chety` | `sheety` | `dalchdy` | `alky` | `ldar` | `ydaiin` | `keeor` | `soiiin` | 18 |

### Test: Genesis 1:1–3 (Luther 1912)

Plaintext as enciphered (spaces dropped, then cut into units):

```
im an fa ng sc hu fg o tt h im me l un d er d e un dd i e er de uu a ru uu st u nd le e r u n d es u ua rf in s te r au f de rt ie fe u n d de r g e i s tg ot te ss c hu u eb t ea uf d e m uu as se ru n d g ot ts pr ac h es uu e r de li ch tu nd e s uu ar dl i ch t
```

Ciphertext in EVA, one manuscript-width line per row:

```
polal.qokeol.okchaiin.shekal.olchy.qockheey.chedos.alam
tchdoltdy.otaiin.olkeeody.saltar.oteey.rsheedy
dol.ky.cheol.keedy.rsheedy.otolches.al.chedy.rchey.qoty
qotchedy.okedy.lchor.olkain.olkedy.otedy.char.chkaiin
ol.okeey.qokeey.dar.aiiin.okey.qokeey.qokeechy.chctchy
ycheedy.qokaiin.dsheey.tal.kalchdy.qopchdy.qoty.qekchdy
olchedy.qod.dy.qokain.cheol.d.polaiin.oky.qokeedy.cheey
ytaiin.oeedaiin.checthey.shal.tchdor.lo.qockheey.qokeey
daildain.chepcham.ockhy.qocthedy.qokar.aiin.shar.shedal
qokor.olaiin.chockhy.or.aiiin.tody.checthey.qokechdy.ted
say.otaiin.kody.qotchedy.daiin.okeey.solshedy.shoikhy
sam.aiichy.shody.chedy.chckhy.chedal.cheodain.olfchey.lkaiin
tam.qokey
```

Deciphered by key lookup:

```
imanfangschufgotthimmelunderdeunddieerdeuuaruuustundleerundesuuarfinsteraufdertiefeunddergeistgottesschuuebteaufdemuuasserundgottsprachesuuerdelichtundesuuardlicht
```

- Round trip: exact (103 units, 103 words, 13 lines of about 43 glyphs).
- The ciphertext reuses Voynich words, so it looks like Voynichese by construction. It does not show that the manuscript was made this way: this key fails vocabulary traits the manuscript has (T335, T336).

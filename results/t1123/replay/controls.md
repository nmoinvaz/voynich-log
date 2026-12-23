## T452 controls

- Latin stream equals T448's Bible stream (vx.bible, normalized): True (60010 vs 60010 tokens)
- verses in stream: 3672; function-word share of Latin tokens: 0.387
- Italian: 3658/3672 verses have vernacular content words
- f=0 Italian: mixed stream identical to plain Latin: True
- f=1 Italian: all 23245 Latin function tokens unchanged: True; content tokens replaced 0.996 (verses with no vernacular content word: 14); every replacement is a content word of its own verse: True; content tokens that differ from Latin 0.984
- f=0.25 Italian: realized share of content tokens replaced 0.248; function tokens unchanged True
- f=0.5 Italian: realized share of content tokens replaced 0.496; function tokens unchanged True
- f=0.75 Italian: realized share of content tokens replaced 0.745; function tokens unchanged True
  - b.GEN.1.1 Latin: in principio creauit deus caelum et terram
  - b.GEN.1.1 Italian f=.5: in principio creauit creo cielo et terra
  - b.GEN.1.2 Latin: terra autem erat inanis et uacua et tenebrae super faciem abyssi et spiritus dei ferebatur super aquas
  - b.GEN.1.2 Italian f=.5: terra autem erat inanis et deserta et tenebre super ricopriuano abisso et spirito dei aleggiaua super aquas
  - b.GEN.1.3 Latin: dixitque deus fiat lux et facta est lux
  - b.GEN.1.3 Italian f=.5: dixitque deus fiat luce et facta est lux
- German: 3672/3672 verses have vernacular content words
- f=0 German: mixed stream identical to plain Latin: True
- f=1 German: all 23245 Latin function tokens unchanged: True; content tokens replaced 1.000 (verses with no vernacular content word: 0); every replacement is a content word of its own verse: True; content tokens that differ from Latin 0.989
- f=0.25 German: realized share of content tokens replaced 0.248; function tokens unchanged True
- f=0.5 German: realized share of content tokens replaced 0.498; function tokens unchanged True
- f=0.75 German: realized share of content tokens replaced 0.748; function tokens unchanged True
  - b.GEN.1.1 Latin: in principio creauit deus caelum et terram
  - b.GEN.1.1 German f=.5: in principio creauit gott himmel et erde
  - b.GEN.1.2 Latin: terra autem erat inanis et uacua et tenebrae super faciem abyssi et spiritus dei ferebatur super aquas
  - b.GEN.1.2 German f=.5: terra autem erat inanis et leer et finster super tiefe tiefe et geist dei schwebte super aquas
  - b.GEN.1.3 Latin: dixitque deus fiat lux et facta est lux
  - b.GEN.1.3 German f=.5: dixitque deus fiat licht et facta est lux

Controls pass: True

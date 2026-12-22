# T463 sources

| Item | Where | Check |
|---|---|---|
| v4j (Zattera) | https://github.com/mzattera/v4j cloned to `dl/t463_v4j/` | tag `Checkpoint2022.11.19` = 04ceb6ed79bd52e225b8deec87529123e0dbf37f (2022-11-15). Note 005 cites tag `v.10.0.0` = f8cdb183bb986a37035a484e383212bf6bc53438. `SlotAlphabet.java` and `Slots.java` have no diff between the two tags. The issue's "v10.0.0-Checkpoint2022.11.19" names both; neither is a single tag. |
| Slot grammar, counting rules | `eclipse/io.github.mzattera.v4j/src/main/java/io/github/mzattera/v4j/text/alphabet/SlotAlphabet.java`; `eclipse/io.github.mzattera.v4j-apps/.../applications/slot/Slots.java`; `docs/005/index.md` | read as data; nothing from the clone was run |
| Zattera's concordance | `eclipse/io.github.mzattera.v4j/src/main/resources/Transcriptions/Interlinear_slot_ivtff_1.5.txt` (sha256 cecdb092...1c59), lines with transcriber `c`; EVA twin `Interlinear_ivtff_1.5.txt` (sha256 345efcc4...419a) | read as text by `scripts/t463_slots.py`; the parse gives 31,317 tokens and 5,105 types, the numbers in his note |
| ZL3b-n.txt | `dl/ivtff/` sha256 bf5b6d4a...afc | |
| GC2a-n.txt (v101) | `dl/ivtff/` sha256 b09570cb...6086 | rendered to EVA with the pooled table of T442b (`results/t442/t442b_tables.json`) |
| IT2a-n.txt | `dl/ivtff/` sha256 7f27a8b0...fb5 | context row only |

Paper: Zattera, CEUR-WS vol. 3313, paper 10 (not fetched; the shares quoted are from note 005 of the v4j project pages, same numbers).

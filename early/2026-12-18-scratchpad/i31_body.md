T388 audits our testing method against the best available practice.

**Part 1, first (post within about 45 minutes):** a map of how each `STRUCTURE.md` item (1–8) was established. One row per item: tasks and findings, script, statistic, null (what is shuffled, and at what level), positive and negative controls, threshold, and whether the IT2a replication passed. This map feeds the calibration panel (#32).

**Part 2:** compare with published, validated methods and known pitfalls:
- Statistics shown to separate language from non-language, with calibration on known corpora. For example Sproat 2014 (writing vs non-linguistic symbol systems), the Rao et al. 2009 Indus entropy claim and its critiques, and Lee, Jonathan & Ziman 2010.
- Voynich studies: Montemurro & Zanette 2013, Amancio et al. 2013, Bowern & Lindemann 2021, Gaskell & Bowern 2022 (hand-made gibberish), Timm & Schinner 2020, Zattera 2022, Greshko 2025 (Naibbe), Davis 2020 (scribes).
- Decipherment and cipher-type identification: Knight and Ravi; Hauer & Kondrak 2016.
- Null models for text statistics: shuffle level, block bootstraps, surrogate data.
- Multiplicity and researcher degrees of freedom in a long exploratory program: FDR, holdout units, preregistration.
- How to treat two transcriptions of one manuscript.

Cite only sources actually read. Say "not read" for anything known only secondhand.

**Output:** `results/t388/methods_review.md`, with:
- the Part 1 map;
- a table of our practice vs best practice;
- gaps ranked by risk, each with a concrete change and its cost;
- a list of reference texts and generators for the panel, saying which already exist under `scripts/` or `dl/` and which would need fetching.

**Checkout:** worktree `/Users/nathan/Source/voynich-log-t388`, branch `exp/t388-methods`. Write only `results/t388/`.

**Budget:** about 3 hours; little compute.

**Push:** commit and push the branch at least every 10 minutes of work. Post progress here at least every 30 minutes. The closing comment summarizes the top gaps and gives the commit hash. Leave the issue open.

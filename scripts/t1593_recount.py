"""Rebuild T450's controls, texts, traits and decision; write recount.json to the given folder. Run from the worktree root."""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1593_harness as H  # noqa: E402
import t1593_lull as L  # noqa: E402

VARIANTS = ["TableSeq", "TableCol", "TableRand", "FigRot", "FigRand"]


def shared_streams(seed=450):
    """One generator runs on through the variants, in this order."""
    cells = [c for column in L.TABLE for c in column]
    rng = random.Random(seed)
    out = {"TableSeq": [cells[i % len(cells)] for i in range(L.WORDS)]}
    by_column = []
    while len(by_column) < L.WORDS:
        by_column += L.TABLE[rng.randrange(84)]
    out["TableCol"] = by_column[:L.WORDS]
    out["TableRand"] = [cells[rng.randrange(len(cells))] for _ in range(L.WORDS)]
    out["FigRot"] = [L.HEADS[i % 84] for i in range(L.WORDS)]
    out["FigRand"] = [L.HEADS[rng.randrange(84)] for _ in range(L.WORDS)]
    return out


def main(folder):
    lull = shared_streams()
    facts = dict(L.table_facts())
    facts["stream_distinct"] = {name: len(set(words)) for name, words in lull.items()}
    facts["stream_sets_match"] = all(
        set(words) == ({c for col in L.TABLE for c in col} if name.startswith("Table")
                       else set(L.HEADS)) for name, words in lull.items())
    texts = {"Bible plain": H.bible(), "Pliny plain": H.pliny(), "Timm": H.timm(), **lull}
    result = {"control1": facts, "stream_words": {k: len(v) for k, v in texts.items()}, "layout": {}}
    with open("results/t448/t448.json") as handle:
        stored = json.load(handle)
    for language in "AB":
        template = H.voynich(language)
        rows = {"Voynich": template}
        for name, stream in texts.items():
            rows[name] = H.layout(stream, language, template)
        values, sizes = {}, {}
        for name, text in rows.items():
            words = H.flat_words(text)
            sizes[name] = {"pages": len(text), "lines": sum(map(len, H.page_lines(text))),
                           "tokens": len(words),
                           "pages80": sum(len(p) >= 80 for p in H.page_words(text))}
            values[name] = H.measures(text)
            print(language, name, "done", file=sys.stderr, flush=True)
        missed = {name: [k for k in H.KEYS if not H.matches(k, v[k], values["Voynich"][k])]
                  for name, v in values.items() if name != "Voynich"}
        gate = []
        for name in ("Voynich", "Bible plain", "Timm"):
            for k in H.KEYS:
                new, old = values[name][k], stored[language][name][k]
                pairs = zip(new, old) if k == "drift" else [(new, old)]
                gap = max(abs(a - b) for a, b in pairs)
                if not gap < 1e-9:
                    gate.append({"text": name, "trait": k, "gap": gap,
                                 "now": new, "stored": old})
        result["layout"][language] = {"sizes": sizes, "values": values, "missed": missed,
                                      "gate2_differences": gate,
                                      "oneedit_all_types": H.one_edit(template, False)}
    miss = {x: {n: len(m) for n, m in result["layout"][x]["missed"].items()} for x in "AB"}
    favored = all(miss[x]["TableSeq"] <= miss[x]["Timm"] for x in "AB")
    refuted = all(miss[x][v] >= miss[x]["Bible plain"] for x in "AB" for v in VARIANTS)
    gates = [d for x in "AB" for d in result["layout"][x]["gate2_differences"]]
    relaxed = all(d["trait"] == "drift" and abs(d["now"][0] - d["stored"][0]) < 1e-3
                  and d["now"][1] == d["stored"][1] for d in gates)
    other = "favored" if favored else "refuted" if refuted else "undecided"
    control1 = (facts["builds_agree"] == 84 and facts["columns"] == 84
                and facts["positions"] == 1680 and facts["distinct"] == 816
                and len(facts["bctb_columns"].split()) == 7 and facts["bcdt_columns"] == 1
                and facts["stream_sets_match"])
    result["decision"] = {
        "control1": control1,
        "control2_as_written": not gates,
        "control2_relaxed": relaxed,
        "call": "control-failed" if gates or not control1 else other,
        "call_relaxed": other if relaxed and control1 else "control-failed"}
    with open(folder + "/recount.json", "w") as handle:
        json.dump(result, handle, indent=1)
    print(json.dumps(result["decision"]))
    print(json.dumps(miss))


if __name__ == "__main__":
    main(sys.argv[1].rstrip("/"))

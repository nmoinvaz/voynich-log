"""T1768 positive control and counts-only power forecast. Scores no unmodified text."""
import json, random, sys
import t1768_lib as T

T.self_test()
control, texts = {}, {}
for name in T.names():
    sents = T.sentences(name)
    words = sum(map(len, sents))
    texts[name] = dict(words=words, sentences=len(sents), pairs=len(T.cells(*T.count(sents))))
    if name in T.CONTROL:
        C = T.cells(*T.count(T.recut(sents, random.Random(T.SEED))))
        control[name] = dict(pairs=len(C), rho=T.rho(C))
    print(name, file=sys.stderr, flush=True)

counted = [n for n, t in texts.items() if n not in T.SEEN and t["pairs"] >= T.MINQ]
left = [n for n, t in texts.items() if t["pairs"] < T.MINQ]
passed = sum(c["rho"] >= T.BAR for c in control.values())
ok_control, ok_power = len(control) == 5 and passed >= 4, len(counted) >= T.MINLANG
T.OUT.mkdir(parents=True, exist_ok=True)
(T.OUT / "gate.json").write_text(json.dumps(dict(control=control, texts=texts, counted=counted, left=left,
                                                 ok=ok_control and ok_power), indent=1, ensure_ascii=False) + "\n")
md = ["# T1768 gates\n", "## Positive control: five languages re-cut at random places\n",
      "| Text | Qualifying pairs | rho | Bar | Result |", "|---|---:|---:|---:|---|"]
md += [f"| {n} | {c['pairs']} | {c['rho']:+.3f} | .40 | {'pass' if c['rho'] >= T.BAR else 'fail'} |" for n, c in control.items()]
md += [f"\n{passed} of 5 reach .40 (needs 4): **{'pass' if ok_control else 'FAIL'}**.\n", "## Power forecast, counts only\n",
       f"{len(texts)} texts selected. Counted: {len(counted)} (needs 60): **{'pass' if ok_power else 'FAIL'}**. "
       f"Left out for fewer than 30 qualifying pairs: {', '.join(left) or 'none'}. Reported, never counted: {', '.join(T.SEEN)}.\n",
       "| Text | Words | Sentences | Qualifying pairs | Counted |", "|---|---:|---:|---:|---|"]
md += [f"| {n} | {t['words']} | {t['sentences']} | {t['pairs']} | {'yes' if n in counted else 'no'} |" for n, t in texts.items()]
(T.OUT / "gate.md").write_text("\n".join(md) + "\n")
print("\n".join(md[:14]))
sys.exit(0 if ok_control and ok_power else 2)

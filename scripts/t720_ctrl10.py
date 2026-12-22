"""T720 exploratory control for item 10's scaled bar: do Bible texts clear a within-word-shuffle bar too?
Usage: t720_ctrl10.py REPO BIBLES SCRIPTS DL OUTDIR -> ctrl10.json (first 40,000 words of 2+ letters per Bible; 20 within-word shuffles; bar = 95th percentile)"""
import json, sys
from pathlib import Path
ARGS = sys.argv[:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t720_lib as T  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t392_cv_language import norm  # noqa: E402
if __name__ == "__main__":
    T.P.setup(ARGS[1], ARGS[2], ARGS[4]); out = {}
    for lang in ("Latin", "Italian", "German", "English", "French", "Spanish"):
        ws = [x for x in (norm(w) for w in bible_u(Path(ARGS[2]).resolve(), lang)) if len(x) >= 2][:40000]
        bases = [T.value10(T.shuffle_words(ws, T.SEED10["base"] + i)) for i in range(T.NRUN)]
        out[lang] = dict(words=len(ws), real=T.value10(ws), bar=T.pct95(bases), base_mean=sum(bases) / len(bases)); print(lang, out[lang], flush=True)
    (Path(ARGS[5]) / "ctrl10.json").write_text(json.dumps(out, indent=1))

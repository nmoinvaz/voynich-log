"""T1789: one model's text at its registered setting and a given generator seed, through t1774_gen.
Usage: t1789_gen.py MODEL SECTION SEED TEXT_OUT CHECK_OUT WORKDIR"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1774_gen as G  # noqa: E402  reads the same six arguments on import


def main():
    G.OUTDIR.mkdir(parents=True, exist_ok=True)
    text, saved, check = getattr(G, G.MODEL.lower())()
    import scorecard as SC
    check["section_words"] = len(SC.words(SC.structure(G.L)))
    check["words"] = sum(len(json.loads(x)) for x in text.splitlines())
    if saved and saved.exists(): check["same_as_saved"] = text == saved.read_text()
    G.TEXT.write_text(text)
    G.CHECK.write_text(json.dumps(check) + "\n")


if __name__ == "__main__":
    main()

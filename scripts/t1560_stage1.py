"""T1560 stage 1: Voynich, Timm and Pliny counts, made before reading any reviewed code."""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from t1560_core import analyze, pliny_stream, pour, timm_stream, voynich  # noqa: E402


def main():
    out = pathlib.Path(sys.argv[1])
    streams = {"timm": timm_stream(), "pliny": pliny_stream()}
    result = {"stream_tokens": {k: len(v) for k, v in streams.items()}}
    for braces in ("keep", "delete"):
        for language in "AB":
            layout = voynich(language, braces)
            result[f"voynich_{language}_{braces}"] = analyze(layout)
            for name, stream in streams.items():
                result[f"{name}_{language}_{braces}"] = analyze(pour(stream, layout))
            print(braces, language, "done", flush=True)
    out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


main()

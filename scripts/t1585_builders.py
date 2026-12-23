"""T1585 checks run after the recount was pushed: T813's builder against mine, T816's stream digests,
and the seed 790 null arrays through my sampling call.
Usage: t1585_builders.py DL_DIR WORK_DIR OUT_DIR"""
import hashlib, json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import t790_phrase as t790
import t813_variants as t813
from t1585_recount import VARIANTS, build, inputs, write_csv

dl, work, out = map(Path, sys.argv[1:4])
frozen = {tuple(c[:3]): c[4] for c in json.loads((ROOT / "results/t816/frozen.json").read_text())["cells"]}
rows = []
for v in VARIANTS:
    want = inputs(v)
    for rd in t790.READINGS:
        name = t790.FILE[rd]; source = (dl / "ivtff" / name).read_bytes()
        second = rd == "ZL3b" and v in ("V1", "V4")
        barrier = {"V2": "question", "V3": "all", "V4": "question"}.get(v)
        pages = {}
        for who, data in (("t813", t813.transform(source, second, barrier)[0]), ("mine", build(source, v, rd)[0])):
            (work / who / v).mkdir(parents=True, exist_ok=True)
            (work / who / v / name).write_bytes(data)
            pages[who] = t790.load(work / who / v / name)
            if who == "t813": digest = hashlib.sha256(data).hexdigest() == want[name]["input_sha256"]
        for c in t790.CELLS:
            streams = [t790.stream(p[2]) for p in t790.cell(pages["mine"], c)]
            key = hashlib.sha256(json.dumps(streams, separators=(",", ":")).encode()).hexdigest()
            seed790 = ""
            if v == "V0":
                saved = json.loads((ROOT / f"results/t790/gate_{rd}_{c}.json").read_text())["neg"]
                seed790 = int(t790.bases(streams, random.Random(790))[0] == saved)
            rows.append(dict(variant=v, reading=rd, cell=c, t813_file_digest=int(digest),
                             pages_equal=int(pages["mine"] == pages["t813"]), t816_stream_digest=int(key == frozen[v, rd, c]),
                             seed790_null=seed790))
write_csv(out / "builders.csv", rows)
for field in ("t813_file_digest", "pages_equal", "t816_stream_digest", "seed790_null"):
    used = [r[field] for r in rows if r[field] != ""]
    print(field, sum(used), "of", len(used))

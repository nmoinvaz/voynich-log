"""Check positive interlinear marks against their recorded original locations."""
import csv
import gzip
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1] / "results/t748"


def verify(dl, mutate):
    with (ROOT / "loci.csv").open() as f:
        trace = {(r["witness"], r["ZL3b"]): r["source_at_start"] for r in csv.DictReader(f)
                 if r["status"] == "unique"}
    with (ROOT / "marks.csv").open() as f:
        sites = list(csv.DictReader(f))
    if len(sites) != 379 or sum(int(r["shared"]) for r in sites) != 261:
        raise ValueError("site inventory")
    print("# T748 · Pre-Claston positive locations\n")
    print("| ZL3b | Native offset | Shared | Witness | Source locus |")
    print("|---|---:|---|---|---|")
    for tag in ("E3", "E4", "E5", "E6"):
        path, = (dl / "t748_zl").glob("*16e"+tag[-1]+"*.evt.gz")
        with gzip.open(path, "rt", encoding="latin1") as f:
            lines = {raw[1:raw.index(">")]: raw.split(">", 1)[1] for raw in f if raw.startswith("<f")}
        for site in sites:
            codes = [k for k, value in site.items() if k.startswith(tag+"-") and value == "C"]
            if bool(codes) != (site[tag] == "C"):
                raise ValueError("edition union")
            for code in codes:
                line = site["ZL3b"]
                source, start = trace[code, line].split("@")
                if source.split(".")[0] != line.split(".")[0]:
                    raise ValueError("different folio")
                content = lines[source+";"+code[-1]]
                plain = re.sub(r"\{.*?\}|[!\s]", "", content)
                offset = int(site["native_offset"])
                if mutate:
                    plain = plain.replace(",", ".")
                positions = [len(plain[:m.start()].replace(".", "").replace(",", ""))
                             for m in re.finditer(",", plain)]
                if int(start)+offset not in positions:
                    raise ValueError("source comma")
                print(f"| {line} | {offset} | {site['shared']} | {code} | {source} |")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), "--mutate=comma" in sys.argv)

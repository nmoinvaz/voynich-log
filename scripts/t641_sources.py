"""T641. Pin and verify the ALTO sources, excluding duplicate normalized copies."""
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1] / "results/t641"
LAT = "CREMMA-Medieval-LAT"
FRA = "CREMMA-Medieval"
SOURCES = {
    LAT: ["BIS-193", "CLM13027", "H318", "Latin16195", "Mazarine915", "PalLat373", "UBL758"],
    FRA: ["bnf_fr_1728", "bnf_fr_412-wauchier"],
    "Liber": ["BnF_Naf_27401", "BnF_fr_263", "Lisboa_bibl_nac_134", "Lisboa_bibl_nac_135"],
}


def files(dl):
    for collection, folders in SOURCES.items():
        src = dl / ("t641_" + collection) / "src"
        for folder in folders:
            for path in sorted((src / "data" / folder).glob("*.xml")):
                if not path.name.endswith(".chocomufin.xml"):
                    yield collection, folder, path


def manifest(dl):
    paths = [path for _, _, path in files(dl)]
    for name in SOURCES:
        base = dl / ("t641_" + name) / "src"
        paths.extend([base / "README.md", base / "htr-united.yml"])
    paths.append(dl / ("t641_" + LAT) / "src/data-registry.csv")
    return "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(dl)}\n" for p in sorted(paths))


if __name__ == "__main__":
    print(manifest(Path(sys.argv[1])), end="")

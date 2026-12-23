"""Rerun T734's row 7b tables and print each paired distance in full. Diagnosis only.

Usage, from the tree copy's root: t1212_distance.py REPO BIBLES scripts DL"""
import argparse, sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "scripts"))
import t734_joined as joined

real = joined.paired


def paired(a, b):
    d, se, z = real(a, b)
    print(f"difference={d!r} paired_se={se!r} distance={z!r}", file=sys.stderr)
    return d, se, z


joined.paired = paired
joined.main(argparse.Namespace(control=False, mutate=None))

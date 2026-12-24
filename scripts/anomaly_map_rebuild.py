"""Rebuild artifact/data.json with each Currier language scored by its own tables (T1618's binding).

Usage: python3 -B scripts/anomaly_map_rebuild.py <repo> <dl> <out.json> [--as-is]
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1618_bind as bind

repo, dl, out = sys.argv[1:4]
folios, edges, place = bind.build(repo, dl, fixed="--as-is" not in sys.argv)
json.dump({"folios": folios, "edges": edges, "place": place}, open(out, "w"), separators=(",", ":"))

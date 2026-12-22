"""T692 shared loader: per-hand line lists for items 6 and 10, T668's hand rule.
Hand = the page's $H header in the file read; f115r ($H=@) and pages without a hand are left out (T668)."""
import collections, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t389_panel as P  # noqa: E402  (item functions, called unchanged)
import t328_gap_junction as J  # noqa: E402
import t358_vertical_echo as VE  # noqa: E402
import t402_end_lock as EL  # noqa: E402
from t459_hands import page_info  # noqa: E402

READINGS = {"ZL3b": "voynich_20261028/data/ZL3b-n.txt", "IT2a": "voynich_20261028/data/IT2a-n.txt"}
GROUPS = ("1", "2", "3", "4", "5", "A-1")


def hand_of(info, page):
    h = info.get(page, {}).get("hand")
    return None if h in (None, "@") else h


def rows(repo, reading):
    return J.lines(Path(repo) / READINGS[reading])


def by_hand(repo, reading, hands_from="ZL3b"):
    """{group: [line tuples]} plus 'all' (every P line, T389's pooled input). A-1 = $L=A pages with a hand other than 1."""
    info = page_info(Path(repo) / READINGS[hands_from])
    L = rows(repo, reading); out = collections.defaultdict(list); out["all"] = L
    for l in L:
        h = hand_of(info, l[1])
        if h is None: continue
        out[h].append(l)
        if l[0] == "A" and h != "1": out["A-1"].append(l)
    return out


def words(L):
    return [tuple(w) for l in L for w in l[2]]

"""Reproduce T1786's German H on Currier B; see results/t1791/plan.md."""
import t1791_lib as X
from t1791_lib import L, T


def main():
    solver, p, old = X.setup()
    model = L.Model("German", solver.tmp.name)
    got = X.report(L.Text(solver, model, T.voynich("B"), p))
    want = old["languages"]["German"]["B"]["texts"]["V"]
    diff = abs(got["H"] - want["H"])
    ok = diff < 1e-9
    md = ["# T1791 reproduction of V, German, Currier B", "", "| value | T1786 | this run |", "|---|---:|---:|",
          f"| H | {want['H']:.12f} | {got['H']:.12f} |", f"| spread | {want['spread']:.12f} | {got['spread']:.12f} |", "",
          f"|difference in H| = {diff:.1e}, bar 1e-9: {'pass' if ok else 'fail'}."]
    X.write("repro", {"want": want["H"], "got": got, "diff": diff, "pass": ok}, md)
    print("H", got["H"], "want", want["H"], "pass", ok, flush=True)
    assert ok, "V's German H is not reproduced: stop"


if __name__ == "__main__":
    main()

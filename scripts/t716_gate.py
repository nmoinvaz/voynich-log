"""Power gate: plant a room-driven last word on real lines and count how often it is seen.

argv: REPO BIBLES SCRIPTS DL. Reads no real pairing of final word and line.
"""
from pathlib import Path
from random import Random
from statistics import fmean
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t716_room as R

OUT = Path(__file__).resolve().parents[1] / "results/t716"


class Plant:
    def __init__(self, text):
        rows = text["rows"]
        self.pages = [r["page"] for r in rows]
        self.sd = text["sd"]
        self.rest = np.array([fmean(r["sizes"][:-1]) for r in rows])
        self.without = np.array([r["count"] - r["sizes"][-1] for r in rows])
        self.width = np.array([r["width"] for r in rows])
        self.lengths = np.arange(1, max(max(v) for v in text["pool"].values()) + 1)
        self.counts = np.array([[text["pool"][p].count(n) for n in self.lengths] for p in self.pages], float)
        bottom, top = R.terciles(1 - (self.without - 1) / self.width)
        self.side = top.astype(float) - bottom

    def draws(self, theta, uniforms):
        """(d, room) arrays, one row per draw."""
        tilt = self.counts * np.exp(theta * self.side[:, None] * (self.lengths - self.lengths.mean()) / self.sd)
        edges = np.cumsum(tilt, axis=1)
        picked = self.lengths[(uniforms[:, :, None] * edges[:, -1:] >= edges).sum(axis=2)]
        return (picked - self.rest) / self.sd, 1 - (self.without + picked) / self.width

    def mean(self, theta, uniforms):
        d, room = self.draws(theta, uniforms)
        return fmean(R.contrast(a, b) for a, b in zip(d, room))


def uniforms(seed, draws, n):
    rng = Random(seed)
    return np.array([[rng.random() for _ in range(n)] for _ in range(draws)])


def trials(plant, theta, sample):
    out = []
    for d, room in zip(*plant.draws(theta, sample)):
        low, high, _ = R.interval(plant.pages, d, room)
        out.append((float(R.contrast(d, room)), float(low), float(high)))
    return dict(mean=fmean(t for t, _, _ in out), half_width=fmean((h - l) / 2 for _, l, h in out),
                detected=sum(l > 0 for _, l, _ in out), trials=out)


def gate(text):
    plant = Plant(text)
    n = len(plant.pages)
    calibration, sample = uniforms(1716, 200, n), uniforms(2716, 20, n)
    target = R.T667[text["key"]] / 2
    null = plant.mean(0, calibration)
    low, high = 0., 1.
    while plant.mean(high, calibration) < target:
        low, high = high, high * 2
        assert high <= 64, "target out of reach"
    for _ in range(30):
        mid = (low + high) / 2
        low, high = (mid, high) if plant.mean(mid, calibration) < target else (low, mid)
    planted, idle = trials(plant, high, sample), trials(plant, 0, sample)
    return dict(key=text["key"], final=text["final"], left=text["left"], lines=n, pages=len(set(plant.pages)),
                sd=text["sd"], target=target, theta=high, calibrated=plant.mean(high, calibration),
                null=null, planted=planted, idle=idle, testable=planted["detected"] >= 16)


def check(text):
    """A strong plant must raise the contrast, and the draw must reproduce the page pool."""
    plant = Plant(text)
    sample = uniforms(3, 50, len(plant.pages))
    assert plant.mean(3, sample) > plant.mean(0, sample) + .5 > plant.mean(-3, sample) + 1
    d, _ = plant.draws(0, sample)
    expected = (plant.counts @ plant.lengths / plant.counts.sum(axis=1) - plant.rest).mean() / plant.sd
    assert abs(d.mean() - expected) < .05


def main(repo, dl):
    R.fixture()
    results = []
    for text in R.voynich(repo, dl):
        check(text)
        results.append(gate(text))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gate.json").write_text(json.dumps(results, indent=1) + "\n")
    md = ["# T716 gate", "",
          "Final lines and paragraph-final D match T667's. Fixtures and plant checks pass.", "",
          "| Text | T667 final lines | Left out | Used | Pages | Target T | θ | Planted mean T | Mean half-width | "
          "Detected | Testable | θ=0 mean T | θ=0 detected |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|"]
    for r in results:
        md.append(f"| {r['key']} | {r['final']} | {r['left']} | {r['lines']} | {r['pages']} | {r['target']:+.3f} | "
                  f"{r['theta']:.3f} | {r['planted']['mean']:+.3f} | {r['planted']['half_width']:.3f} | "
                  f"{r['planted']['detected']} of 20 | {'yes' if r['testable'] else 'no'} | {r['null']:+.3f} | "
                  f"{r['idle']['detected']} of 20 |")
    (OUT / "gate.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]))

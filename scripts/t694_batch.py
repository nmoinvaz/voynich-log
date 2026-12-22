"""Share the seeded permutations across controls with identical geometry."""
import ctypes as ct
import statistics

import numpy as np


def measure(strata, rng, columns, library):
    fn = ct.CDLL(library).counts
    fn.argtypes = [ct.c_void_p] * 4 + [ct.c_int, ct.c_void_p, ct.c_int, ct.c_int, ct.c_void_p]
    fn.restype = ct.c_int
    codes = {c: i for i, c in enumerate(sorted(set(columns[0])))}
    if len(codes) > 256 or len(columns) != 40:
        raise ValueError("unexpected alphabet or column count")
    labels = np.array([[codes[c] for c in col] for col in columns], dtype=np.uint8).T.copy()
    pending = np.empty(0, np.uint32)
    ratios = [{} for _ in columns]
    for d, groups in strata.items():
        bounds = np.cumsum([0] + [len(g) for g in groups.values()], dtype=np.int32)
        pairs = [p for g in groups.values() for p in g]
        upper, lower = np.array(pairs, np.int32).T.copy()
        if min(upper.min(), lower.min()) < 0 or max(upper.max(), lower.max()) >= len(labels):
            raise ValueError("bad word index")
        matches = (labels[upper] == labels[lower]).sum(axis=0)
        draws = np.empty((1000, 40), np.int32)
        for i in range(0, len(draws), 20):
            # getrandbits returns successive full 32-bit draws, least significant first.
            target = 32 * len(pairs)
            while True:
                count = max(0, target - len(pending))
                data = rng.getrandbits(32 * count).to_bytes(4 * count, "little")
                pending = np.concatenate((pending, np.frombuffer(data, "<u4")))
                used = fn(labels.ctypes.data, upper.ctypes.data, lower.ctypes.data,
                          bounds.ctypes.data, len(groups), pending.ctypes.data,
                          len(pending), 20, draws[i:].ctypes.data)
                if used >= 0:
                    pending = pending[used:]
                    break
                target *= 2
        if d == 0:
            n = len(pairs)
            zs = []
        for j, sample in enumerate(draws.T.tolist()):
            m = statistics.mean(sample)
            ratios[j][d] = int(matches[j]) / max(m, 1e-9)
            if d == 0:
                zs.append((int(matches[j]) - m) / (statistics.pstdev(sample) or 1e-9))
    for oe, z in zip(ratios, zs):
        peak = oe[0] - (oe[-2] + oe[2]) / 2
        yield dict(res=dict(n=n, oe=oe, z0=z, peak=peak), positive=peak >= .05 and z >= 4, score=peak)

"""T926 control: a set-order sampler must change draws across hash seeds, a sorted one must not.
Run: PYTHONHASHSEED=N python3 -B t926_control.py
"""
import hashlib
import random

WORDS = ["ch", "sh", "ok", "ol", "qo", "da", "ai", "ar", "ee", "he", "ke", "te", "sa", "yk", "or", "al"]


def digest(pool):
    rng = random.Random(926)
    draws = [rng.choice(pool) for _ in range(200)]
    rng.shuffle(pool)
    return hashlib.sha256(repr((draws, pool)).encode()).hexdigest()[:16]


if __name__ == "__main__":
    print("set-order", digest(list(set(WORDS))))
    print("sorted", digest(sorted(set(WORDS))))
    print("first-occurrence", digest(list(dict.fromkeys(WORDS))))

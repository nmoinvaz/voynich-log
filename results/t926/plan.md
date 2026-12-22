# T926 plan (written before reading T917 README/inventory or any sampler source)

Hypothesis: none of the 14 primary samplers T917 lists for T660-T712 feeds positional draws
from an unsorted set or set-derived mapping.

Mechanism framing: a sampler is a seeded RNG indexed by position (random.choice/sample/shuffle,
rng.randrange over a list). If the list is built from a set or from dict keys of a set-derived
mapping, string hashing (PYTHONHASHSEED) changes the position-to-item map, so draws are not
reproducible across processes. A scribe-process null is only a fixed null if the pool order is fixed.

Favors hypothesis: each unit's pool is sorted(), first-occurrence (list/dict built in text order),
or another deterministic ordered input; and where run, draws are byte-identical under two
PYTHONHASHSEED values.

Strongest alternative: some unit iterates a set/frozenset/set-keyed dict (or list(set(...)),
sorted by hash-dependent key tie-breaks) before seeded positional draws.

Refutes: any unit whose order reaching the seeded sampler is set order, with file:line, confirmed
by a draw difference under PYTHONHASHSEED=1 vs 2 where runnable, or by clear reading.

Undecided: a unit that cannot be resolved by reading, and cannot be run in budget.

Rule (fixed): supported if every unit's ordering argument holds; refuted if any unit receives set
order (file:line); undecided if a unit cannot be resolved.
Note: str-hash randomization affects str/bytes sets only; int/tuple-of-int sets are stable. Tuples
of str are still hash-randomized. Sorted() on a key with ties preserves input order (set order).

Method: read each unit's source and helpers, classify, then run the producer's sampling step (own
harness under scripts/t926_*.py) under PYTHONHASHSEED 1 and 2 where in doubt. Unstated parse steps
get taken from the reviewed code and listed. Caps: 4 processes, nice 10, 20 min each.
Controls: a known set-order sampler must differ across seeds; a sorted one must not.

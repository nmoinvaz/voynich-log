# T863 · Is o concentrated on word one within multiword labels?

Registered for #466 after F200, T409 and T840. The known overall o share does not specify position.
Use all sections, ZL3b-n and IT2a-n separately. Use T840's reconstruction of T409's L inventory,
including its locator exclusions and its split at commas. Require a unique page and locus number and
at least two original nonempty pieces. Every piece must be readable [a-z]+ and have at least two
T409 glyphs. Drop the entire locus if any piece fails. Never advance a later word to the first slot.

For each locus freeze only n words and k starting with o. Under independent uniform word permutations
within each locus the first word starts with o with probability k/n. Convolve integer weights n-k and k
for the inclusive upper tail of X, the number of loci starting with o. Report X, expectation, first and
later word shares. Show each file's comma-free subset and shared eligible keys with identical ordered word
sequences separately. Only the two full samples decide. A reading is positive at p <= .05.
Both positive means supported, neither means refuted at gated strength, a split means undecided.
The readings share material. This is a position test with no interpretation of what labels mean.

## Gate

Commit this plan first. Reproduce both ordered T409 label inventories against the unedited original.
Exhaust a toy with constant and mixed labels. Check that a mutation promoting a word after a bad first
word fails. Stop on a fixture failure. Draw from the frozen unordered counts with Random(863), ZL then
IT, sorted keys. Randomly permute the binary flags in the negative arm. In plants choose o first with
probability 4k/(n+3k) and uniformly permute the remaining flags. Use the same inclusive test for each.

| Arm | Trials per reading | Required calls per reading |
|---|---:|---:|
| Uniform | 200 | <=16 |
| Fourfold first-slot odds | 200 | >=160 |

Either reading failing either bound makes the task untestable. Commit the gates before measuring any
observed first-slot count. Verify the margins on replay. Stop before scoring if the gate fails.

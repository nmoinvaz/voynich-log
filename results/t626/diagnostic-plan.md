# T626 · Post-failure diagnostic

The unchanged IT2a pooled control accepted 188 of 200 shuffled layouts. The rule
requires at least 190. The manuscript comparison remains stopped. Diagnose the
calibration alone, conditioning on the null mean and SD already obtained. No new
seeds, retries for a successful outcome or manuscript opening statistics.

For a line with k initial-y tokens among n words, a shuffle puts one first with
probability k/n. Sum independent Bernoulli trials by convolution across lines.
Compare the resulting mean and variance to the sums of the individual means and
variances to 1e−8. Validate the convolution on a fair pair and a deterministic pair
before the calibration. A flipped coefficient must fail. Require the rounded mean
and SD from the original run to imply unambiguous integer limits even at the two
rounding extremes. Assuming independent draws, compute the binomial probability
of fewer than 190 accepted layouts in 200 and of 188 or fewer. The probabilities
condition on that run's reference interval. They cannot overturn the control.

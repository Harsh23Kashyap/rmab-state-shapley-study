# Claims

Every sentence and number planned for the site or the email. Machine-readable copy: claims.json.

## C1

On the Subset reward, state-conditioned minus pessimistic Shapley-Whittle over 18 seeds: mean +0.0097 normalized reward, 95% interval [+0.0034, +0.0160], half-width 0.0063, 18 of 18 seeds nonzero.

- Label: clean rerun
- Evidence: results/primary-analysis.json#/subset/state_shapley_whittle-shapley_whittle, results/primary-validation.json#/recomputed, results/rerun.json#/matched
- Display values: 18, +0.0097, +0.0034, +0.0160, 0.0063, 18 of 18

## C2

The half-width is above the pre-registered precision floor of 0.005, so the sealed rule returns inconclusive.

- Label: clean rerun
- Evidence: results/primary-analysis.json#/subset/state_shapley_whittle-shapley_whittle/verdict, PROTOCOL.md
- Display values: 0.005

## C3

The first mechanism check replayed replicate 0 only and flagged Max (4 of 6 never-diverged cells with a nonzero difference) and Probability (11 of 14); a recheck over all 4 replicates found that every one of those 15 cells diverges on a later replicate.

- Label: actual local execution
- Evidence: results/primary-analysis.json#/max/mechanism, results/primary-analysis.json#/probability/mechanism, results/amendment-1/summary.json#/rewards/max/of_those_diverged_on_a_later_replicate, results/amendment-1/summary.json#/rewards/probability/of_those_diverged_on_a_later_replicate, AMENDMENT-1.md
- Display values: 4 of 6, 11 of 14, 4, 15

## C4

Negative control: on the Linear reward the difference is 0.0000 on 18 of 18 seeds and 0 of 90 cells diverged.

- Label: clean rerun
- Evidence: results/primary-analysis.json#/linear/state_shapley_whittle-shapley_whittle, results/primary-analysis.json#/linear/mechanism
- Display values: 0.0000, 18 of 18, 0 of 90

## C5

Shapley-Whittle minus Linear-Whittle: Subset +0.0471 [+0.0268, +0.0675], Max +0.0254 [+0.0165, +0.0342], Probability +0.0121 [+0.0067, +0.0176]; all above 0, each inconclusive by half-width.

- Label: clean rerun
- Evidence: results/primary-analysis.json#/subset/shapley_whittle-linear_whittle, results/primary-analysis.json#/max/shapley_whittle-linear_whittle, results/primary-analysis.json#/probability/shapley_whittle-linear_whittle
- Display values: +0.0471, +0.0268, +0.0675, +0.0254, +0.0165, +0.0342, +0.0121, +0.0067, +0.0176

## C6

Probability, state-conditioned minus pessimistic: -0.0070 [-0.0108, -0.0031]; Max: -0.0113 [-0.0171, -0.0055].

- Label: clean rerun
- Evidence: results/primary-analysis.json#/probability/state_shapley_whittle-shapley_whittle, results/primary-analysis.json#/max/state_shapley_whittle-shapley_whittle
- Display values: -0.0070, -0.0108, -0.0031, -0.0113, -0.0171, -0.0055

## C7

Subset means: pessimistic Shapley-Whittle 1.4082, state-conditioned 1.4179, Linear-Whittle 1.3611, Random 1.0.

- Label: clean rerun
- Evidence: results/primary-analysis.json#/subset/means
- Display values: 1.4082, 1.4179, 1.3611, 1.0

## C8

A separately written validator passed 53 of 53 checks and rejected 9 of 9 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/primary-validation.json#/checks, results/primary-validation.json#/corruption_tests
- Display values: 53 of 53, 9 of 9

## C9

A clean rerun reproduced 4320 of 4320 values with a maximum relative difference of 0.0.

- Label: clean rerun
- Evidence: results/rerun.json#/values_compared, results/rerun.json#/max_rel_diff
- Display values: 4320 of 4320, 0.0

## C10

Setting: N = 10 arms, K = 5, gamma 0.9, T = 50, q = 0.25, 18 seeds by 5 initial states, 90 cells per reward.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 10, 5, 0.9, 50, 0.25, 18, 5, 90

## C11

Over all 4 replicates, 0 never-diverged cells have a nonzero difference on Linear (90 cells), Max (2) and Probability (3), so the mechanism check passes and the sealed verdicts stand.

- Label: actual local execution
- Evidence: results/amendment-1/summary.json#/rewards/linear, results/amendment-1/summary.json#/rewards/max, results/amendment-1/summary.json#/rewards/probability, AMENDMENT-1.md
- Display values: 4, 0, 90, 2, 3

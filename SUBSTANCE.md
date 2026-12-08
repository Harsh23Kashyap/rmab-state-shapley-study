# Substance

## What an expert learns

Swapping the pessimistic Equation 2 Shapley value for one computed at the current joint state moved Subset reward by +0.0097 (95% interval [+0.0034, +0.0160], 18 seeds), too imprecise to call by the sealed floor of 0.005, and lowered Probability reward by -0.0070 [-0.0108, -0.0031]. The divergence check passes once all 4 replicates are replayed (AMENDMENT-1), so these are policy differences, not replay artefacts.

## Strongest objection

The extension effect is small and its sign depends on the reward (+0.0097 on Subset, -0.0070 on Probability, -0.0113 on Max), at one size (N = 10, K = 5) on synthetic instances, and the Subset interval misses the precision floor (half-width 0.0063 against 0.005). The mechanism check is untested on Subset, where 0 of 90 cells never diverge.

## Auditor verdict

Accept (auditor recheck, 2026-12-05). The first audit parked this as thin because the mechanism check failed on Max (4 of 6) and Probability (11 of 14). The AMENDMENT-1 recheck resolves that: all 15 flagged cells diverge on replicate 1, 2 or 3, the 2 Max and 3 Probability cells that never diverge on any replicate have 0 nonzero differences, and the replay reproduces the stored means on 360 of 360 cells, so the differences are policy effects. 11 of 11 claims trace to their evidence. The primary Subset result stays inconclusive by its sealed rule (half-width 0.0063 against 0.005) and the mechanism check is untested on Subset; both are stated on the site, in FINDINGS.md and in the email.

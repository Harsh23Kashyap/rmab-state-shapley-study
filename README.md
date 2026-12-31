# State-conditioned Shapley values in Shapley-Whittle

[Open the interactive study](https://harsh23kashyap.github.io/rmab-state-shapley-study/)

A small, pre-registered study of one design choice in "Global Rewards in Restless Multi-Armed Bandits" (Raman, Shi and Fang, NeurIPS 2024, arXiv 2406.00738), with a numpy reimplementation, a separately written validator, a clean rerun and a static website.

## Question

Shapley-Whittle turns a global reward into a per-arm signal through a budget-limited Shapley value, which Equation 2 of the paper takes at the pessimistic setting of the other arms. Does computing that Shapley value at the current joint state instead change the reward the policy collects?

## Finding

- Subset reward, state-conditioned minus pessimistic Shapley-Whittle, 18 seeds by 5 initial states (90 cells): +0.0097 normalized reward, 95% interval [+0.0034, +0.0160], half-width 0.0063, 18 of 18 seeds nonzero.
- The half-width is above the pre-registered floor of 0.005, so the sealed rule returns inconclusive.
- The pre-registered mechanism check failed on Max (4 of 6 never-diverged cells with a nonzero difference) and Probability (11 of 14), because its divergence field replays replicate 0 only. The AMENDMENT-1 recheck over all 4 replicates found that all 15 of those cells diverge on a later replicate and that 0 never-diverged cells differ, so the sealed verdicts stand (results/amendment-1/summary.json).
- Control: on the Linear reward the two indices are identical by construction; the difference is 0.0000 on 18 of 18 seeds and 0 of 90 cells diverged.
- For scale, Shapley-Whittle minus Linear-Whittle on Subset is +0.0471 [+0.0268, +0.0675]. Subset means: pessimistic Shapley-Whittle 1.4082, state-conditioned 1.4179, Linear-Whittle 1.3611, Random 1.0.

Full numbers: FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced (reimplemented, not the authors' code): Vanilla Whittle, Linear-Whittle and Shapley-Whittle on the paper's synthetic setting, N = 10 arms, K = 5, gamma 0.9, T = 50, q = 0.25. Shapley-Whittle is above Linear-Whittle on Subset, Max and Probability, the paper's direction; each gap is inconclusive by half-width.
- Extended and measured: the state-conditioned Shapley-Whittle index, against the pessimistic one, on all four rewards.
- Application: website/ shows the 18 by 5 grid of cells per reward, the six policy scores (Random, Vanilla Whittle, Greedy, Linear-Whittle and both Shapley-Whittle variants) and first divergence of any cell, a two-policy comparison, and an exportable case card with its own checker.

## Install and run

Python 3.12, numpy 2.1.3 and pytest 8.3.4, locked in environment/uv.lock. No GPU, no credentials.

```
uv sync --project environment
uv run --project environment pytest -q tests
python3 -B validate/validate_primary.py results/primary results/primary-analysis.json "$(mktemp -d)/primary-validation.json"
python3 -B validate/compare_rerun.py results/primary results/rerun-1 "$(mktemp -d)/rerun.json" check
```

Primary run (about 12 minutes on a laptop CPU; refuses to overwrite and checks results/freeze.json first):

```
uv run --project environment python -B scripts/run_primary.py "$(mktemp -d)/rerun"
uv run --project environment python scripts/analyze.py results/primary
```

Website:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

## Evidence labels

- clean rerun: the primary numbers (results/rerun.json, 4320 of 4320 values equal, maximum relative difference 0.0)
- separately implemented local validation: results/primary-validation.json (53 of 53 checks, 9 of 9 planted corruptions rejected)
- locally frozen: PROTOCOL.md and code, sealed in results/freeze.json
- locally QA checked: the website (qa/qa-report.json, 40 of 40 checks)
- actual local execution: the amendment-1 mechanism recheck over all 4 replicates (results/amendment-1/)
- awaiting deployment: the hosted site

## Limits

- One design choice, index policies only, at N = 10, K = 5, q = 0.25, on synthetic instances. Nothing about the Iterative or MCTS variants, other sizes, or the food rescue data.
- q = 0.25 is the released code's default; the paper's Figure 1 value was not confirmed.
- The Equation 2 normaliser was read as a typo and the Shapley weights renormalised to sum to 1.
- The precision floor came from a 3-seed development slice; the observed seed SD on the endpoint (0.0127) was above the 0.01 assumed.

## Licenses and credits

Our code is MIT (LICENSE). Dependencies and data: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The authors' released code has no license, so none of it is included here; the method was reimplemented from the paper.

Written by Harsh Kashyap with AI assistance. Not affiliated with, reviewed or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.

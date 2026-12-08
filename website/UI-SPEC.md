# UI spec: global rewards in restless bandits

## Audience and job

A researcher who knows restless bandits, or a reader who has just opened the paper. In under a minute they should learn the question (does computing the Shapley value at the current joint state, instead of the pessimistic Equation 2 setting, change the reward Shapley-Whittle collects), the measured answer with its denominator, the control, and that the mechanism check first failed and was explained by a recheck. Then they can open any one of the 360 saved cells, read its six policy scores, compare two policies and export a case card that a bundled checker accepts.

## Direction

- Product: a one-off study page for one design choice in a NeurIPS 2024 bandit paper, plus a cell inspector.
- Character: exact, unhurried, a little warm.
- World: a food rescue dispatch desk. The paper's motivating case is volunteers picking up surplus food, so the page borrows kraft paper, stencilled crate labels and produce green.
- Moment: the crate grid, 18 seeds by 5 initial states, one crate per cell, shaded by the state-conditioned minus pessimistic difference. It is the only rich element.
- Signature: a stencil notch on the top edge of every crate and on the selected case card, the way rescue crates are marked.

## Type pairing

Iowan Old Style headings at weight 500 (fallback Georgia), Avenir Next text at 400 and 500 (fallback system sans), Menlo for every figure with tabular numerals. Scale: 14, 16, 20, 25, 31 px at a 1.25 ratio; body 16 px, line height 1.55.

## Palette with contrast

Light: page #f6f1e7 kraft, raised #fffdf8, text #2a2620 (13.4:1 on page), muted #5e574b (6.3:1), accent #456b23 produce green (5.5:1 on page), clay #a3402a for negative differences (6.2:1 on raised), hairline #cfc3ad. Dark: page #1b1a16, raised #25231e, text #eee8dc, muted #b5ad9e, accent #9cc46a, clay #e48a6e. Every pair is in palette.json and checked by the QA runner. The accent appears on the primary action, the selected crate outline and positive crate fills only.

## Spacing

4 px base: 4, 8, 12, 16, 24, 32, 48. Cards pad 20, page edges 24 on phones and 32 above 768 px. Space inside a group is smaller than between groups.

## Layout archetype

Dispatch ledger: a two-column first screen (question and verdict on the left, a saved case card on the right) that stacks below 900 px, then one inspector band with the crate grid and the evidence panel side by side, then disclosures for the paper, the reproduction, the extension, methods and limits, evidence and sources. Label and value facts use `.pair-list`; the grid sits in a named scroll region so it never widens the page at 250% text.

## Signature visualisation

The crate grid. Rows are seeds 1000 upward, columns are the 5 initial states. Fill is a diverging ramp: produce green above 0, clay below 0, paper at 0. A cell where the two Shapley policies never chose different arm sets carries a diagonal stencil stroke, so the mechanism-check failure on Max and Probability is visible (struck crates that are still shaded). Each crate is a real button with an accessible name giving seed, initial state and the difference.

## Control states

Reward tabs (Subset, Max, Probability, Linear) as a radio group of buttons with `aria-pressed`. Crates: rest, hover (raised surface step), focus (2 px accent outline plus offset), selected (3 px text-color outline plus notch). Compare selects: two native selects. Buttons are at least 44 px tall. Loading: status line with `aria-busy`; error: plain sentence and a Retry button.

## Motion

One user-started playback, "Walk the seeds", steps the highlight through the 18 seed rows at 600 ms per row and stops at the last row. It pauses on a hidden tab and has a Pause button. Under reduced motion the Play button is hidden and the full grid is shown statically. No other animation; hover changes colour only.

## Copy tone

Plain and specific. Every number on the page is a claim from claims.json rendered verbatim, or a per-cell value read from the validated cell files through the checked projection. Headings name their own setting (reward, seed count, check). No exclamation marks, no hype, sentence case labels. There is no model-generated or scraped text in this study, so no redaction applies; the page says so in the evidence section.

## References used

1. The paper's Figure 1 (arXiv 2406.00738v2): grouped bars per reward. Decision: group everything by reward, and use the same four reward names in the same order.
2. Food rescue crate stencils (the paper's motivating application): decision for the notch signature and the kraft neutral ramp.
3. Unslop by Damir Sokolovsky, signs list: decision to keep one accent, no gradients or glow, sentence-case labels and one chart only.
4. Tufte-style small multiples: decision to show 90 cells at once rather than a summary bar, so a reader sees that 18 of 18 seeds moved and where the struck crates sit.

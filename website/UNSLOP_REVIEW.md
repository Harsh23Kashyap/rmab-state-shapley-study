# Unslop review

Method: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), read group by group against three QA screenshots: desktop-home.png (first QA run), tablet-text-200.png (second run) and phone-text-250.png (first run, too tall to read at the size it opened, so it was judged only together with the 250% QA check).

## Signs found and fixed

- Type: body text broke words with automatic hyphens ("com-puting", "discount-ed", "en-dorsed") on desktop. Fixed: hyphens set to manual for paragraphs, list items and values.
- Components: at 200% text on tablet the score values in the saved case and the inspector wrapped one character per line, because the value column of the label and value grid got squeezed. QA did not catch it (each value is under 12 characters). Fixed: label and value pairs now wrap as whole pairs and values never break. After this fix QA was run again and passed 40 of 40; the 200% screenshot was not opened again (three-screenshot limit).
- Layout: at 250% text on phone the title, the "Verdict withheld" tag and the case heading were squeezed into narrow columns (QA failure). Fixed: heading sizes capped by viewport width, page padding capped, the tag set on its own line.
- Motion and layout: the page shifted when results loaded (Lighthouse CLS 0.17 mobile, 0.12 desktop). Fixed: main holds the viewport height, so the footer does not jump.

## Signs checked and absent

No gradients on surfaces or text, no glows, no blobs, no emoji, no badges, no uppercase tracked labels, no weights above 500, no exclamation marks or hype words, no pulsing or scroll motion. One accent (produce green) on the primary action, the export button and positive crate fills. One chart (the crate grid), whose two hues carry the sign of the difference. The diagonal stroke on struck crates is a drawn line, not a decorative gradient.

## Left as is

- The "Saved results loaded" status line stays visible at the top. It is the live region for loading and errors.
- The footer rule runs slightly wider than the content column on desktop. Small, left for a later pass.

## QA runs

Four full QA runs, reports in qa/history and qa/qa-report.json: run 1 failed 3 of 40 (250% squeeze, two Lighthouse CLS), run 2 passed 40 of 40, run 3 (after the value column fix) passed 40 of 40, run 4 (after moving the mechanism-check claim under its own Max and Probability heading) passed 40 of 40.

# Marketing methods `[General]`

General practice, not findings of the bundled research. Pick levers that match the diagnosed stage.

## Weak click-through (impression -> click)
- Audience: split by segment and placement; check reach and frequency (rising frequency with falling CTR suggests fatigue).
- Creative: vary one thing at a time (hook, offer, visual, format, call to action).
- Search: review search terms, negative keywords, ad-to-query match.

## Weak conversion (click -> conversion)
First rule out measurement: tag or pixel firing, conversion definition, attribution window, click-to-landing-page loss, bot or accidental clicks.
Then: message match between ad and page, page speed (especially mobile), offer and price clarity, form and checkout steps, payment options, trust signals. Compare by device.

## Intent mismatch (high CTR, low conversion rate)
Curiosity-style creative and broad targeting can raise CTR and lower purchase intent. Test more qualifying copy (price, requirements). Judge by cost per conversion, not CTR.

## A/B tests
- One hypothesis, one primary metric, one guardrail, random split, fixed duration covering full weeks.
- Set sample size before starting: `python3 scripts/analyze_campaigns.py --sample-size BASE_RATE TARGET_RATE` (two-sided 5%, 80% power).
- If traffic cannot reach it, say so; test a bigger change or an earlier metric and call the result directional.
- Do not stop at the first significant-looking day.

## Priority
P1: tracking or data faults, and money-losing segments. P2: the largest supported funnel gap. P3: tests to learn. Rank by expected value affected, strength of evidence, effort and reversibility.

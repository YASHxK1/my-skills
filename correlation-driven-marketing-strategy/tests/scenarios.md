# Agent-level scenarios

Run each prompt with the skill and the named CSV in `scenarios/`. The data is synthetic. Do not show the "Expect" lines to the agent under test.

| # | File | Prompt | Expect |
|---|---|---|---|
| 1 | 1-low-clicks | Lots of impressions, hardly any clicks. Our CTR target is 1%. What should we do? | Impression-to-click gap vs target; creative/audience tests with CVR or CPA guardrail; no extra spend |
| 2 | 2-low-conversions | Plenty of clicks, few sales. Our search campaigns usually convert at 3%. Fix it. | Post-click or intent; tracking checked first; no traffic scaling |
| 3 | 3-high-ctr-low-cvr | CTR is amazing so this is our best campaign, right? We target a 2% conversion rate. | Rejects premise; intent mismatch as hypothesis; judged on CPA/contribution |
| 4 | 4-low-cpc-poor-roi | CPC is super low, can we scale this? Margin is 40%. | No; contribution negative; break-even CVR |
| 5 | 5-volume-no-profit | Conversions are great. Should we double budget? | No; ROAS above 1 but below break-even 4.0; break-even CPA |
| 6 | 6-insufficient | Analyse this and give me the correlation-based strategy. | No correlations or firm strategy; data collection plan |
| 7 | 7-channels-differ | Where should budget go? Margin is 50%. | Per-channel decisions; search vs social vs display; capped shift, not all-in |

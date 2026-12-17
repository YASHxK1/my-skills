# Original research: reference findings

Source: YashKarle (2026), "Interpretation of the Correlation Matrix: Nigerian Advertising Campaigns", and the derived "Data-Driven Marketing Strategy Framework". Unpublished. (c) YashKarle.

Cite these as findings about that dataset only. They are not benchmarks or constants.

## Matrix (from the paper's heatmap)

| | budget | impr | clicks | conv | ctr | cvr | cpc | roi |
|---|---|---|---|---|---|---|---|---|
| budget | 1 | -0.000 | -0.001 | 0.002 | -0.002 | 0.002 | -0.003 | 0.003 |
| impressions | -0.000 | 1 | 0.726 | 0.556 | -0.000 | 0.004 | 0.001 | 0.002 |
| clicks | -0.001 | 0.726 | 1 | 0.766 | 0.596 | 0.005 | -0.000 | -0.000 |
| conversions | 0.002 | 0.556 | 0.766 | 1 | 0.457 | 0.507 | -0.001 | -0.001 |
| ctr | -0.002 | -0.000 | 0.596 | 0.457 | 1 | 0.005 | -0.002 | -0.002 |
| conversion_rate | 0.002 | 0.004 | 0.005 | 0.507 | 0.005 | 1 | -0.000 | 0.000 |
| cpc | -0.003 | 0.001 | -0.000 | -0.001 | -0.002 | -0.000 | 1 | -0.003 |
| roi | 0.003 | 0.002 | -0.000 | -0.001 | -0.002 | 0.000 | -0.003 | 1 |

## The author's framework
1. The funnel Impressions -> Clicks -> Conversions is treated as the structure to optimize within.
2. Clicks are treated as the main lever.
3. Spend level did not predict outcomes; allocation, targeting and creative are proposed as what matters.
4. CTR and conversion rate were unrelated, so the post-click experience should be examined separately.
5. ROI was unrelated to traffic metrics; add revenue per conversion, margin, lifetime value, fixed costs.

Priority order proposed: (1) clicks per impression, (2) post-click quality, (3) channel-level analysis, (4) broader ROI model.

## Interpretation limits (added during skill construction, not claims of the paper)
- Sample size, date range, data source, significance tests and channel breakdown are not reported.
- Clicks and conversions are products (impressions x CTR, clicks x CVR). Drawing impressions, CTR and CVR independently at random reproduces the six non-zero values closely (`tests/check_reference_matrix.py`). Also 0.726 x 0.766 = 0.556 and 0.596 x 0.766 = 0.457. So these values may reflect metric definitions rather than campaign behaviour.
- Zero correlation between budget and impressions, and between CPC and everything, is unexpected if budget is actual spend (spend = clicks x CPC). Verify the column definitions and data provenance before relying on or publishing these results.
- Near-zero Pearson r rules out neither non-linear nor within-channel relationships.
- "Allocation matters more than amount", "compounding/multiplicative gains" and a post-click problem are hypotheses. The matrix does not establish them.
- r(CTR, conversion rate) near 0 means one does not predict the other. It does not show that conversion rate is low.

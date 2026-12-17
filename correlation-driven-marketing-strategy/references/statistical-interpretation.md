# Interpreting correlations

## Strength of |r| (bands from the research framework; "negligible" made explicit)
| abs(r) | Label |
|---|---|
| 0.70 and above | strong |
| 0.40 to 0.69 | moderate |
| 0.10 to 0.39 | weak |
| below 0.10 | negligible |
Sign gives direction. r squared is the share of variance a straight line accounts for (0.3 -> 9%).

## Reliability (rules of thumb, not laws)
- n < 10 rows: report no correlations.
- n 10 to 29: exploratory only.
- n >= 30: interpretable, still check the interval.
- An interval spanning 0 means direction is uncertain.
- Fewer than about 30 conversions in a group: treat its conversion rate and CPA as noisy.

## Checks before interpreting
- **Outliers:** compare Pearson with Spearman, and r with the most influential row removed. A large change means one row drives the result. Investigate it; do not silently delete it.
- **Non-linearity:** look at a scatter plot. Saturation and thresholds can hide behind low r.
- **Aggregation:** pooled r can differ from, or reverse, within-channel r (Simpson's paradox). Prefer within-channel results for channel decisions.
- **Scale confounding:** large campaigns have more of everything, so raw counts correlate. Look at rates too.
- **Time series:** daily rows are autocorrelated and share trends and seasonality, so p-values and intervals are optimistic.
- **Multiple tests:** 8 metrics give 28 pairs; some will look significant by chance.
- **Constant or missing columns:** r is undefined. Say so.

## Arithmetic (definitional) pairs
CTR = clicks/impressions; CVR = conversions/clicks; CPC = spend/clicks; CPA = spend/conversions; ROI = (value - cost)/cost. Pairs sharing a component are linked by construction. The useful questions are about rates and money: does CTR fall as impressions rise, does CVR fall as clicks rise, does spend track conversions.

## A supplied matrix without raw data
Check that it is symmetric, has a unit diagonal and values within [-1, 1]. Without n there is no significance or interval. Without rows there are no outlier or channel checks. State these limits.

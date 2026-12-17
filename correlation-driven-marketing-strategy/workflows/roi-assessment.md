# ROI and profitability

Assess money separately from traffic.

## Inputs, best first
1. Spend, revenue per conversion, contribution margin (after product, delivery, fees, refunds), fixed campaign costs, lifetime value by channel.
2. Spend and revenue only: ROAS. Not profit.
3. A supplied `roi` column: ask how it is defined and in what units. Do not average it unweighted into a headline.
4. None: profitability unknown. List the fields to collect.

## Calculations
- ROAS = revenue / spend
- CPA = spend / conversions
- Contribution after ads = revenue x margin - spend - fixed costs
- Ad ROI = contribution after ads / (spend + fixed costs)
- Break-even CPA = revenue per conversion x margin
- Break-even ROAS = 1 / margin
- Break-even CVR = CPC / (revenue per conversion x margin)

## Judgement
- Many conversions with CPA above break-even loses money faster with volume. Do not scale it.
- Low CPC with CVR below break-even CVR is unprofitable traffic.
- Use lifetime value only if measured. Show first-order and lifetime views separately, with the period and retention assumption.
- Margin means contribution margin, not gross margin. Ask which it is.
- Missing margin: show break-even margin (spend / revenue) and ask. If it exceeds 100% (ROAS below 1), say it loses money at any margin.
- Identical revenue per conversion on every row may be a placeholder. Say so.

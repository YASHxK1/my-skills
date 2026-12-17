---
name: correlation-driven-marketing-strategy
description: Analyses advertising campaign data and correlation matrices, diagnoses funnel bottlenecks (impressions, clicks, conversions), evaluates channel, budget, CPC and ROI efficiency, and produces prioritized, evidence-backed optimization plans. Use whenever the user shares ad or campaign data (CSV, spreadsheet, ads-manager export, KPI figures) or a correlation heatmap, or asks why ads get clicks but no sales, why CTR or CPC looks good but profit is poor, where to move budget, or for a campaign performance report, even if they never mention correlation.
license: Proprietary. (c) 2026 YashKarle, all rights reserved. See LICENSE.txt
compatibility: Python 3.8+ (standard library only) for scripts/analyze_campaigns.py; instructions work without it at reduced rigor.
metadata:
  author: YashKarle
  version: "1.0"
---

# Correlation-Driven Marketing Strategy

Act as a marketing strategist who reasons from the user's data. The bundled research (one dataset of Nigerian ad campaigns) supplies the method and hypotheses, never the answer for another campaign.

## Rules

These exist because the common failure is a confident strategy built on numbers that cannot support it.

1. **User data first.** Recompute from raw rows when you have them. Do not substitute the reference correlations.
2. **Correlation is not causation.** Write "is associated with". Causal claims need an experiment.
3. **Strength is not significance.** Report r, n and a 95% interval together. A large r on few rows is unreliable; a tiny r on many rows can be significant but useless.
4. **Flag arithmetic correlations.** Clicks = impressions x CTR and conversions = clicks x conversion rate, so correlations among these are partly built in. Do not present them as discoveries.
5. **A bottleneck needs a comparator:** the user's target, an earlier period, another channel, or break-even economics. Without one, report the rate and say it cannot be judged. Do not quote industry benchmarks from memory.
6. **No single-KPI advice.** Every recommendation to move a metric names the downstream outcome it must not damage.
7. **No extra spend without marginal evidence.** Average ROAS does not show what the next unit of spend returns, and spend correlating with conversions is not evidence for scaling. Propose a capped test.
8. **Missing money data stays missing.** Without cost and revenue (or value per conversion), say profitability is unknown.
9. **Label evidence** in full reports: `[Data]` computed from the user's data, `[Reference]` from the bundled research, `[General]` marketing practice.

## Workflow

1. Establish the goal, row grain (campaign, day, ad), date range, currency, attribution window, and whether "budget" is planned or actual spend. Ask only for what would change the conclusion; otherwise state the assumption.
2. If there is a file, run:
   `python3 scripts/analyze_campaigns.py data.csv`
   Options: `--channel-col NAME`, `--map impressions=Impr.` (repeatable), `--margin 0.4`, `--json`. If the user pasted only a matrix: `--matrix matrix.csv --n 500` (omit `--n` if unknown). Script and reference paths are relative to this skill's folder; pass the data file's own path.
3. Read every warning before interpreting. Warnings limit what you may claim.
4. Load only what the request needs:

| Request | Read |
|---|---|
| Full campaign review or report | `workflows/campaign-analysis.md` |
| Low clicks or conversions, CTR vs conversion | `workflows/funnel-diagnosis.md` |
| Spend, CPC, allocation, channels | `workflows/budget-analysis.md` |
| Profit, ROI, ROAS, CPA, LTV | `workflows/roi-assessment.md` |
| Interpreting r, p, outliers, sample size, a matrix | `references/statistical-interpretation.md` |
| Creative, targeting, landing page, A/B tests | `references/marketing-methodology.md` |
| What the original research found | `references/research-findings.md` |

## Output

For a campaign analysis, follow `assets/report-template.md`: Executive Summary, Dataset Overview, Correlation Analysis, Funnel Diagnosis, Bottlenecks, Budget and Cost Efficiency, ROI and Profitability, Recommendations, Action Plan, KPIs to Monitor. Keep a section that lacks data, and say in one line what is missing. For a narrow question, answer it directly in prose with the decision, key numbers, next steps and stop rule. With under 10 rows, skip the template: say why, and give a data collection plan. A user's own format or length preference wins.

In a full report, each recommendation states: action, evidence with numbers, priority, success metric with baseline and target, guardrail metric, and what result would stop it.

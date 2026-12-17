# Funnel diagnosis

Use pooled rates (total clicks / total impressions), not the average of row rates.

1. Compute CTR and CVR overall and by channel; add device, audience, creative if present.
2. Choose a comparator: target, prior period, other channel, or break-even CVR = CPC / contribution per conversion. No comparator: report only.
3. Locate the gap:

| Pattern | Likely area | Check before acting |
|---|---|---|
| High impressions, CTR below comparator | Ad or audience | Placement mix, frequency, creative age |
| CTR at or above comparator, CVR below | After the click, or intent mismatch | Tracking, landing page, offer, traffic quality |
| Both fine, conversions low | Volume | Marginal cost of more reach |
| CTR below comparator but profitable | Upside, not an emergency | Test without risking the profit; do not pause |
| Both fine, profit negative | Economics | `roi-assessment.md` |

4. "Likely area" is a hypothesis. Name the test or log check that would confirm it.
5. Check definitions first: link clicks or all clicks, and whether the comparator uses the same one. A large sizing figure (several times current volume) is a ceiling, not a forecast.
   Size the gap: extra conversions = clicks x (comparator CVR - current CVR), or impressions x (comparator CTR - current CTR) x current CVR. State the assumption that added traffic converts like current traffic.
6. Guardrails: CTR work watches CVR and CPA; CVR work watches lead or order quality, refunds and order value.

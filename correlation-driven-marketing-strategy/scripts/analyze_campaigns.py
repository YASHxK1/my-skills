#!/usr/bin/env python3
"""Campaign KPI, funnel and correlation analysis. Standard library only."""
import argparse, csv, json, math, sys

ALIASES = {
    "channel": ["channel", "platform", "source", "media"],
    "budget": ["budget", "budget_ngn"],
    "spend": ["spend", "cost", "amount_spent", "spend_ngn"],
    "impressions": ["impressions", "impr", "impr."],
    "clicks": ["clicks", "link_clicks"],
    "conversions": ["conversions", "conv", "purchases", "leads"],
    "revenue": ["revenue", "conversion_value", "revenue_ngn", "sales_value"],
    "margin_rate": ["margin_rate", "contribution_margin_rate"],
    "ctr": ["ctr"],
    "conversion_rate": ["conversion_rate", "cvr"],
    "cpc": ["cpc", "cost_per_click", "cost_per_click_ngn"],
    "roi": ["roi"],
}
METRICS = ["budget", "spend", "impressions", "clicks", "conversions", "revenue",
           "ctr", "conversion_rate", "cpc", "roi"]
ARITHMETIC = [set(p) for p in (
    ("impressions", "clicks"), ("impressions", "conversions"), ("clicks", "conversions"),
    ("clicks", "ctr"), ("impressions", "ctr"), ("conversions", "ctr"),
    ("conversions", "conversion_rate"), ("clicks", "conversion_rate"),
    ("spend", "cpc"), ("clicks", "cpc"), ("spend", "roi"), ("revenue", "roi"),
    ("revenue", "conversions"), ("revenue", "impressions"), ("revenue", "clicks"),
    ("revenue", "ctr"), ("revenue", "conversion_rate"),
    # spend buys volume by construction of CPC/CPM billing
    ("spend", "impressions"), ("spend", "clicks"), ("spend", "conversions"), ("spend", "revenue"))]

def strength(r):
    a = abs(r)
    return "strong" if a >= .7 else "moderate" if a >= .4 else "weak" if a >= .1 else "negligible"

def pearson(x, y):
    n = len(x)
    if n < 3:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sx = sum((a - mx) ** 2 for a in x)
    sy = sum((b - my) ** 2 for b in y)
    if sx <= 0 or sy <= 0:
        return None
    r = sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sx * sy)
    return max(-1.0, min(1.0, r))

def ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    out, i = [0.0] * len(v), 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out

def interval(r, n):
    """Fisher z 95% interval and two-sided p (normal approximation)."""
    if n < 4:
        return None, None
    if abs(r) >= 1:
        return [r, r], 0.0
    z, se = math.atanh(r), 1 / math.sqrt(n - 3)
    return ([round(math.tanh(z - 1.96 * se), 3), round(math.tanh(z + 1.96 * se), 3)],
            math.erfc(abs(z) / se / math.sqrt(2)))

def most_influential(x, y, r):
    """Return (row index, r without it) for the row whose removal moves r most."""
    n = len(x)
    if n < 5:
        return None
    mx, my = sum(x) / n, sum(y) / n
    dx, dy = [a - mx for a in x], [b - my for b in y]
    sxx, syy = sum(a * a for a in dx), sum(b * b for b in dy)
    sxy = sum(a * b for a, b in zip(dx, dy))
    best = None
    for i in range(n):
        f = n / (n - 1)
        a, b = sxx - f * dx[i] ** 2, syy - f * dy[i] ** 2
        if a <= sxx * 1e-12 or b <= syy * 1e-12:
            continue
        r2 = (sxy - f * dx[i] * dy[i]) / math.sqrt(a * b)
        if best is None or abs(r2 - r) > abs(best[1] - r):
            best = (i, r2)
    return best

def number(s):
    s = (s or "").strip().replace(",", "").replace("₦", "").replace("$", "").replace("₹", "")
    if not s:
        return None
    pct = s.endswith("%")
    try:
        v = float(s.rstrip("%"))
    except ValueError:
        return None
    if not math.isfinite(v):
        return None
    return v / 100 if pct else v

def load(path, mapping, channel_col):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        headers = reader.fieldnames or []
        raw = list(reader)
    if not raw:
        sys.exit("error: no data rows in " + path)
    lower = {h.strip().lower(): h for h in headers}
    cols = {}
    for key, names in ALIASES.items():
        for name in names:
            if name in lower:
                cols[key] = lower[name]
                break
    for key, col in mapping.items():
        if key not in ALIASES or col not in headers:
            sys.exit("error: bad --map %s=%s; columns: %s" % (key, col, ", ".join(headers)))
        cols[key] = col
    if channel_col:
        if channel_col not in headers:
            sys.exit("error: no column named " + channel_col)
        cols["channel"] = channel_col
    rows, bad = [], 0
    for line in raw:
        row = {}
        for key, col in cols.items():
            if key == "channel":
                row[key] = (line[col] or "").strip() or "(blank)"
                continue
            v = number(line[col])
            if v is None and (line[col] or "").strip():
                bad += 1
            row[key] = v
        rows.append(row)
    return rows, cols, bad

def ratio(a, b):
    return None if a is None or not b else a / b

def totals(rows, margin):
    def add(key, need=()):
        """Sum key over rows that also have every field in need."""
        v = [r[key] for r in rows if all(r.get(k) is not None for k in (key,) + tuple(need))]
        return sum(v) if v else None
    out = {"rows": len(rows)}
    for k in ("impressions", "clicks", "conversions", "spend", "budget", "revenue"):
        out[k] = add(k)
    out["ctr"] = ratio(add("clicks", ["impressions"]), add("impressions", ["clicks"]))
    out["cvr"] = ratio(add("conversions", ["clicks"]), add("clicks", ["conversions"]))
    cost = "spend" if out["spend"] is not None else "budget"
    out["cost_basis"] = cost if out[cost] is not None else None
    if out["cost_basis"] is None and any(r.get("cpc") is not None and r.get("clicks") is not None for r in rows):
        out["cost_basis"] = "cpc_x_clicks"
        for r in rows:
            if r.get("cpc") is not None and r.get("clicks") is not None:
                r["_cost"] = r["cpc"] * r["clicks"]
        cost = "_cost"
    out["cost"] = add(cost)
    out["cpc"] = ratio(add(cost, ["clicks"]), add("clicks", [cost]))
    out["cpa"] = ratio(add(cost, ["conversions"]), add("conversions", [cost]))
    rev, c = add("revenue", [cost]), add(cost, ["revenue"])
    out["roas"] = ratio(rev, c)
    contribution = None
    paired = [r for r in rows if r.get("revenue") is not None and r.get(cost) is not None]
    rates = [r.get("margin_rate") if r.get("margin_rate") is not None else margin for r in paired]
    if paired and all(m is not None for m in rates):
        contribution = sum(r["revenue"] * (m / 100 if m > 1 else m) - r[cost] for r, m in zip(paired, rates))
    out["contribution_after_ads"] = contribution
    out["ad_roi"] = ratio(contribution, c)
    conv = add("conversions", ["revenue"])
    value = ratio(add("revenue", ["conversions"]), conv)
    m = None
    if contribution is not None and add("revenue", [cost]):
        m = (contribution + c) / rev
    elif margin is not None:
        m = margin / 100 if margin > 1 else margin
    be = None
    if value:
        # without a margin, 100% is the most favourable case possible
        keep = value * (m if m else 1)
        be = {"margin_used": m if m else 1.0, "margin_is_known": bool(m), "cpa": keep,
              "roas": 1 / (m if m else 1), "cvr": ratio(out["cpc"], keep), "cpc": None if out["cvr"] is None else out["cvr"] * keep}
    out["revenue_per_conversion"] = value
    out["break_even"] = be
    return out

def correlations(rows, detail=True):
    present = [m for m in METRICS if any(r.get(m) is not None for r in rows)]
    out = []
    for i, a in enumerate(present):
        for b in present[i + 1:]:
            idx = [k for k, r in enumerate(rows) if r.get(a) is not None and r.get(b) is not None]
            x, y = [rows[k][a] for k in idx], [rows[k][b] for k in idx]
            r = pearson(x, y)
            if r is None or len(x) < 10:
                continue
            ci, p = interval(r, len(x))
            item = {"a": a, "b": b, "n": len(x), "r": round(r, 3), "strength": strength(r),
                    "ci95": ci, "p": float("%.3g" % p), "arithmetic": {a, b} in ARITHMETIC}
            if detail:
                rs = pearson(ranks(x), ranks(y))
                item["spearman"] = None if rs is None else round(rs, 3)
                inf = most_influential(x, y, r)
                if inf and abs(inf[1] - r) >= .15:
                    item["influential_csv_line"] = idx[inf[0]] + 2
                    item["r_without_it"] = round(inf[1], 3)
            out.append(item)
    return out

def analyze(path, mapping=None, channel_col=None, margin=None):
    rows, cols, bad = load(path, mapping or {}, channel_col)
    warn = []
    n = len(rows)
    if bad:
        warn.append("%d non-numeric cells treated as missing." % bad)
    if n < 10:
        warn.append("INSUFFICIENT DATA: %d rows. No correlations computed; treat comparisons as provisional." % n)
    elif n < 30:
        warn.append("EXPLORATORY: only %d rows; correlations are unstable." % n)
    for k in ("impressions", "clicks", "conversions"):
        if k not in cols:
            warn.append("Missing column: %s." % k)
    if "revenue" not in cols:
        warn.append("No revenue: profitability cannot be verified from this file.")
    if "spend" not in cols:
        warn.append("No actual spend column; cost figures are budget-based or estimated, or unavailable.")
    for k in METRICS:
        miss = sum(1 for r in rows if k in cols and r.get(k) is None)
        if miss:
            warn.append("%s missing in %d rows." % (k, miss))
        if k != "roi" and any((r.get(k) or 0) < 0 for r in rows):
            warn.append("Negative values in %s." % k)
    for big, small in (("impressions", "clicks"), ("clicks", "conversions")):
        c = sum(1 for r in rows if r.get(big) is not None and r.get(small) is not None and r[small] > r[big])
        if c:
            warn.append("%d rows have %s above %s: check tracking or definitions." % (c, small, big))
    for rate, num, den in (("ctr", "clicks", "impressions"), ("conversion_rate", "conversions", "clicks")):
        mism = 0
        for r in rows:
            if r.get(num) is None or not r.get(den):
                continue
            true = r[num] / r[den]
            given = r.get(rate)
            if given is not None and true and min(abs(given - true), abs(given / 100 - true)) > .05 * true:
                mism += 1
            r[rate] = true
        if mism:
            warn.append("Reported %s disagrees with counts in %d rows; recomputed values used." % (rate, mism))
    overall = totals(rows, margin)
    if overall["conversions"] is not None and overall["conversions"] < 30:
        warn.append("Conversions in total: %g. CVR and CPA are very noisy." % overall["conversions"])
    per = [r["revenue"] / r["conversions"] for r in rows if r.get("revenue") is not None and r.get("conversions")]
    if len(per) >= 3 and max(per) - min(per) <= .001 * max(per):
        warn.append("Revenue per conversion is identical in every row (%g): it may be a placeholder value, so verify it." % per[0])
    result = {"rows": n, "columns_used": cols, "warnings": warn, "overall": overall,
              "correlations": correlations(rows), "channels": {}}
    if "channel" in cols:
        groups = {}
        for r in rows:
            groups.setdefault(r["channel"], []).append(r)
        pooled = {(c["a"], c["b"]): c["r"] for c in result["correlations"]}
        reversals, within = {}, {}
        for name, g in sorted(groups.items()):
            t = totals(g, margin)
            cs = correlations(g, detail=False)
            result["channels"][name] = {"totals": t, "correlations": cs}
            if t["conversions"] is not None and t["conversions"] < 30:
                warn.append("Channel %s conversions: %g. Too few for firm decisions." % (name, t["conversions"]))
            for c in cs:
                p = pooled.get((c["a"], c["b"]))
                if p is not None:
                    within.setdefault((c["a"], c["b"], p, c["arithmetic"]), []).append(c["r"])
                if p is not None and p * c["r"] < 0 and abs(p) >= .2 and abs(c["r"]) >= .2:
                    reversals.setdefault((c["a"], c["b"], p), []).append("%s %.2f" % (name, c["r"]))
        for (x, y, p), found in reversals.items():
            warn.append("Sign reversal for %s/%s: pooled %.2f, but %s." % (x, y, p, ", ".join(found)))
        for (x, y, p, built_in), rs in within.items():
            if (len(rs) == len(groups) > 1 and not built_in and (x, y, p) not in reversals
                    and abs(p) - max(map(abs, rs)) >= .3):
                warn.append("Pooled %s/%s r=%.2f is much stronger than within any channel (max %.2f): channel mix drives it."
                            % (x, y, p, max(rs, key=abs)))
    def r_of(a, b):
        for c in result["correlations"]:
            if {c["a"], c["b"]} == {a, b}:
                return c["r"]
    checks = [r_of("impressions", "ctr"), r_of("clicks", "conversion_rate"),
              r_of("impressions", "budget" if "budget" in cols else "spend")]
    if n >= 1000 and all(v is not None and abs(v) < max(.03, 3 / math.sqrt(n)) for v in checks):
        warn.append("Inputs look mutually independent (spend unrelated to impressions, rates unrelated to volume). "
                    "This is unusual for real campaigns: verify data provenance and column definitions.")
    return result

def check_matrix(path, n):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        t = [r for r in csv.reader(fh) if r]
    names = [s.strip() for s in t[0][1:]]
    m = [[number(v) for v in r[1:]] for r in t[1:]]
    k = len(names)
    if len(m) != k or any(len(r) != k or None in r for r in m) or [r[0].strip() for r in t[1:]] != names:
        sys.exit("error: matrix must be square, numeric, with matching row and column labels")
    warn, pairs = [], []
    if any(abs(m[i][i] - 1) > .001 for i in range(k)):
        warn.append("Diagonal is not 1.")
    if any(abs(m[i][j] - m[j][i]) > .002 for i in range(k) for j in range(k)):
        warn.append("Matrix is not symmetric.")
    if any(abs(v) > 1 for r in m for v in r):
        sys.exit("error: values outside [-1, 1]")
    low = [[0.0] * k for _ in range(k)]
    for i in range(k):
        for j in range(i + 1):
            s = m[i][j] - sum(low[i][x] * low[j][x] for x in range(j))
            if i == j:
                if s < -.01:
                    warn.append("Not a valid correlation matrix (not positive semidefinite): check for typos.")
                low[i][i] = math.sqrt(max(s, 1e-12))
            else:
                low[i][j] = s / low[j][j]
        if warn and "semidefinite" in warn[-1]:
            break
    if n is None:
        warn.append("Sample size unknown: no significance or intervals can be given.")
    warn.append("No raw rows: outliers, non-linearity and channel differences cannot be checked.")
    for i in range(k):
        for j in range(i + 1, k):
            p = {"a": names[i], "b": names[j], "r": m[i][j], "strength": strength(m[i][j])}
            if n:
                p["ci95"], p["p"] = interval(m[i][j], n)
            pairs.append(p)
    pairs.sort(key=lambda p: -abs(p["r"]))
    return {"warnings": warn, "n": n, "pairs": pairs}

def sample_size(p1, p2):
    if not (0 < p1 < 1 and 0 < p2 < 1 and p1 != p2):
        sys.exit("error: rates must be different fractions between 0 and 1")
    pb = (p1 + p2) / 2
    top = 1.959964 * math.sqrt(2 * pb * (1 - pb)) + .841621 * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return math.ceil((top / (p2 - p1)) ** 2)

def fmt(v, pct=False):
    if v is None:
        return "n/a"
    return "%.2f%%" % (v * 100) if pct else "{:,.2f}".format(v)

def report(res):
    out = ["WARNINGS"] + ["- " + w for w in res["warnings"] or ["none"]]
    if "pairs" in res:
        out.append("\nPAIRS")
        out += ["- %s / %s: r=%.3f %s%s" % (p["a"], p["b"], p["r"], p["strength"],
                " CI %s" % p["ci95"] if p.get("ci95") else "") for p in res["pairs"]]
        return "\n".join(out)
    out.append("\nTOTALS (rows=%d, cost basis: %s)" % (res["rows"], res["overall"]["cost_basis"]))
    groups = [("ALL", res["overall"])] + [(k, v["totals"]) for k, v in res["channels"].items()]
    for name, t in groups:
        out.append("- %s: impr %s | clicks %s | conv %s | CTR %s | CVR %s | cost %s | CPC %s | CPA %s | "
                   "ROAS %s | contribution %s | ad ROI %s" % (
                       name, fmt(t["impressions"]), fmt(t["clicks"]), fmt(t["conversions"]),
                       fmt(t["ctr"], True), fmt(t["cvr"], True), fmt(t["cost"]), fmt(t["cpc"]), fmt(t["cpa"]),
                       fmt(t["roas"]), fmt(t["contribution_after_ads"]), fmt(t["ad_roi"], True)))
    out.append("\nMONEY (revenue per conversion and break-even)")
    for name, t in groups:
        b = t["break_even"]
        if not b:
            out.append("- %s: revenue or conversions missing; break-even unknown" % name)
            continue
        basis = "margin %.0f%%" % (b["margin_used"] * 100) if b["margin_is_known"] else "NO MARGIN, best case 100%"
        out.append("- %s: revenue %s | per conversion %s | %s | break-even CPA %s, ROAS %s, CVR %s, CPC %s" % (
            name, fmt(t["revenue"]), fmt(t["revenue_per_conversion"]), basis, fmt(b["cpa"]), fmt(b["roas"]),
            fmt(b["cvr"], True), "{:.3f}".format(b["cpc"]) if b["cpc"] is not None else "n/a"))
    def lines(cs):
        for c in cs:
            extra = ""
            if c.get("spearman") is not None:
                extra += " spearman=%.3f" % c["spearman"]
            if c["arithmetic"]:
                extra += " [built-in link]"
            if "r_without_it" in c:
                extra += " [outlier: CSV line %d, r=%.3f without it]" % (c["influential_csv_line"], c["r_without_it"])
            yield "- %s / %s: r=%.3f %s CI %s n=%d p=%.3g%s" % (
                c["a"], c["b"], c["r"], c["strength"], c["ci95"], c["n"], c["p"], extra)
    out.append("\nCORRELATIONS (pooled)")
    out += list(lines(res["correlations"])) or ["- not computed"]
    for name, g in (res["channels"].items() if len(res["channels"]) > 1 else []):
        keep = [c for c in g["correlations"] if not c["arithmetic"] and c["strength"] != "negligible"]
        if keep:
            out.append("\nCORRELATIONS within %s (non-arithmetic, non-negligible)" % name)
            out += list(lines(keep))
    return "\n".join(out)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", nargs="?")
    ap.add_argument("--map", action="append", default=[], metavar="FIELD=COLUMN")
    ap.add_argument("--channel-col")
    ap.add_argument("--margin", type=float, help="contribution margin, 0.4 or 40")
    ap.add_argument("--matrix", help="CSV correlation matrix with labels")
    ap.add_argument("--n", type=int, help="sample size behind --matrix")
    ap.add_argument("--sample-size", nargs=2, type=float, metavar=("BASE", "TARGET"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.sample_size:
        print("%d per variant: impressions for CTR, clicks for conversion rate (two-sided alpha 0.05, power 0.80)" % sample_size(*a.sample_size))
        return
    try:
        if a.matrix:
            res = check_matrix(a.matrix, a.n)
        elif a.csv:
            if any("=" not in m for m in a.map):
                ap.error("--map needs FIELD=COLUMN")
            res = analyze(a.csv, dict(m.split("=", 1) for m in a.map), a.channel_col, a.margin)
        else:
            ap.error("give a CSV file, --matrix or --sample-size")
    except OSError as e:
        sys.exit("error: %s" % e)
    print(json.dumps(res, indent=2) if a.json else report(res))

if __name__ == "__main__":
    main()

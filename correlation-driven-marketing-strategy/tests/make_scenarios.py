"""Regenerate the synthetic scenario CSVs (test fixtures, not evidence)."""
import csv, os, random
OUT = os.path.join(os.path.dirname(__file__), "scenarios")
HEAD = ["channel", "spend", "impressions", "clicks", "conversions", "revenue"]

def rows(g, channel, n, imp, ctr, cvr, cpc, value):
    out = []
    for _ in range(n):
        i = int(imp * g.uniform(.6, 1.4))
        c = int(i * ctr * g.uniform(.85, 1.15))
        v = int(c * cvr * g.uniform(.8, 1.2))
        out.append([channel, round(c * cpc * g.uniform(.9, 1.1), 2), i, c, v, round(v * value, 2)])
    return out

def write(name, data, head=HEAD):
    with open(os.path.join(OUT, name + ".csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(data)

def main():
    g = random.Random(7)
    write("1-low-clicks", rows(g, "meta", 40, 100000, .002, .05, .5, 40))
    write("2-low-conversions", rows(g, "search", 40, 30000, .04, .004, .6, 80))
    write("3-high-ctr-low-cvr", rows(g, "social", 40, 20000, .08, .005, .3, 50))
    write("4-low-cpc-poor-roi", rows(g, "display", 40, 80000, .01, .01, .08, 5))
    write("5-volume-no-profit", [r + [.25] for r in rows(g, "search", 40, 50000, .04, .08, 1.0, 30)],
          HEAD + ["margin_rate"])
    write("6-insufficient", rows(g, "meta", 4, 900, .02, .05, .5, 40))
    write("7-channels-differ", rows(g, "search", 30, 20000, .05, .08, 1.0, 60)
          + rows(g, "social", 30, 90000, .02, .008, .4, 60) + rows(g, "display", 30, 200000, .003, .02, .3, 60))

if __name__ == "__main__":
    main()

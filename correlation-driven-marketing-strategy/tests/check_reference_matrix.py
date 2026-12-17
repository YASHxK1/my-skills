"""Do independent random inputs reproduce the paper's non-zero correlations?"""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from analyze_campaigns import pearson

def simulate(n=200000, seed=0):
    g = random.Random(seed)
    imp = [g.uniform(1000, 100000) for _ in range(n)]
    ctr = [g.uniform(.01, .10) for _ in range(n)]
    cvr = [g.uniform(.01, .20) for _ in range(n)]
    clk = [a * b for a, b in zip(imp, ctr)]
    conv = [a * b for a, b in zip(clk, cvr)]
    return [("impressions/clicks", pearson(imp, clk), .726), ("clicks/conversions", pearson(clk, conv), .766),
            ("clicks/ctr", pearson(clk, ctr), .596), ("impressions/conversions", pearson(imp, conv), .556),
            ("conversions/cvr", pearson(conv, cvr), .507), ("conversions/ctr", pearson(conv, ctr), .457)]

if __name__ == "__main__":
    for name, sim, paper in simulate():
        print("%-25s simulated %.3f  paper %.3f" % (name, sim, paper))

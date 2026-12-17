import os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "scripts")]
import analyze_campaigns as a
from check_reference_matrix import simulate

def run(name, **kw):
    return a.analyze(os.path.join(HERE, "scenarios", name + ".csv"), **kw)

def tmp(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False)
    f.write(text); f.close()
    return f.name

class Scenarios(unittest.TestCase):
    def test_low_clicks(self):
        self.assertLess(run("1-low-clicks")["overall"]["ctr"], .003)
    def test_low_conversions(self):
        t = run("2-low-conversions")["overall"]
        self.assertGreater(t["ctr"], .03); self.assertLess(t["cvr"], .006)
    def test_high_ctr_low_cvr(self):
        t = run("3-high-ctr-low-cvr")["overall"]
        self.assertGreater(t["ctr"], .06); self.assertLess(t["cvr"], .007)
    def test_break_even_and_placeholder_value(self):
        r = run("5-volume-no-profit")
        self.assertAlmostEqual(r["overall"]["break_even"]["cpa"], 7.5, places=2)
        self.assertAlmostEqual(r["overall"]["break_even"]["roas"], 4.0, places=2)
        self.assertTrue(any("placeholder" in w for w in r["warnings"]))
    def test_break_even_without_margin(self):
        self.assertFalse(run("2-low-conversions")["overall"]["break_even"]["margin_is_known"])
    def test_cheap_clicks_lose_money(self):
        t = run("4-low-cpc-poor-roi", margin=.4)["overall"]
        self.assertLess(t["cpc"], .1); self.assertLess(t["contribution_after_ads"], 0)
    def test_volume_without_profit(self):
        t = run("5-volume-no-profit")["overall"]
        self.assertGreater(t["roas"], 1); self.assertLess(t["ad_roi"], 0)
    def test_insufficient(self):
        r = run("6-insufficient")
        self.assertEqual(r["correlations"], [])
        self.assertTrue(any("INSUFFICIENT" in w for w in r["warnings"]))
    def test_channels(self):
        c = run("7-channels-differ", margin=.5)["channels"]
        self.assertGreater(c["search"]["totals"]["contribution_after_ads"], 0)
        self.assertLess(c["social"]["totals"]["contribution_after_ads"], 0)

class Maths(unittest.TestCase):
    def test_pearson(self):
        self.assertAlmostEqual(a.pearson([1, 2, 3], [2, 4, 6]), 1)
        self.assertIsNone(a.pearson([1, 1, 1], [1, 2, 3]))
    def test_outlier_flagged(self):
        p = tmp("impressions,clicks\n" + "".join("%d,%d\n" % (100 + i, 10 + i % 3) for i in range(20)) + "100000,9000\n")
        c = a.analyze(p)["correlations"][0]
        self.assertEqual(c["influential_csv_line"], 22)
    def test_sign_reversal(self):
        body = "".join("%s,%d,%d\n" % (ch, base + i, base - i) for ch, base in (("x", 100), ("y", 500)) for i in range(20))
        w = a.analyze(tmp("channel,impressions,clicks\n" + body))["warnings"]
        self.assertTrue(any("Sign reversal" in s for s in w))
    def test_invalid_matrix(self):
        p = tmp(",a,b,c\na,1,.9,.9\nb,.9,1,-.9\nc,.9,-.9,1\n")
        self.assertTrue(any("semidefinite" in w for w in a.check_matrix(p, None)["warnings"]))
    def test_independence_pattern_warned(self):
        import random
        g = random.Random(1); body = ""
        for _ in range(3000):
            i = g.randint(1000, 100000); c = int(i * g.uniform(.01, .1)); v = int(c * g.uniform(.01, .2))
            body += "%d,%d,%d,%d\n" % (g.randint(100, 9000), i, c, v)
        w = a.analyze(tmp("spend,impressions,clicks,conversions\n" + body))["warnings"]
        self.assertTrue(any("provenance" in s for s in w))
    def test_sample_size(self):
        self.assertTrue(13500 < a.sample_size(.02, .025) < 14100)
    def test_reference_reproduced_by_arithmetic(self):
        for name, sim, paper in simulate():
            self.assertAlmostEqual(sim, paper, delta=.015, msg=name)

if __name__ == "__main__":
    unittest.main()

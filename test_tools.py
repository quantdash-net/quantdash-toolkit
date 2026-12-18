import tempfile, unittest
from toolkit import *


class Tests(unittest.TestCase):
    def test_all(self):
        d = pd.read_csv("samples/daily.csv")
        with tempfile.TemporaryDirectory() as f:
            r = {k: analysis(d, k, Path(f)) for k in TOOLS}
            self.assertEqual(len(r["report"]), 5)
            self.assertTrue((r["compare"].iloc[0] == 1).all())
            self.assertTrue((r["overview"].sum(axis=1) == 5).all())
            self.assertTrue((r["backtest"].iloc[0] == 1).all())
            self.assertTrue((Path(f) / "heatmap.png").is_file())
            self.assertEqual(len(r["etf"]), 5)
            self.assertEqual(r["quality"].to_numpy().sum(), 0)

    def test_hub(self):
        d = pd.DataFrame(dict(symbol=["000001.SZ", "AAPL.US"], close=[1, 2],
                              volume=1, period="1d", adjust="forward",
                              timestamp=1796918400000))
        r = analysis(d, "report", None).set_index("symbol")
        self.assertEqual(r.trade_date.to_dict(), {"000001.SZ": "2026-12-11", "AAPL.US": "2026-12-10"})
        for bad in [d.assign(period="5m"), d.assign(adjust=["none", "forward"])]:
            with self.assertRaises(ValueError):
                analysis(bad, "report", None)

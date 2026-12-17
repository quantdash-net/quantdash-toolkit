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

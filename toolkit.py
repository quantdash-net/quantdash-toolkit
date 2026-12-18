import argparse
from pathlib import Path
import pandas as pd
import numpy as np
from quantdash import QuantDash

TOOLS = {
    "overview": "市场统计",
    "compare": "标的比较",
    "etf": "ETF 动量排名",
    "indicators": "技术指标",
    "volume": "量能异常",
    "heatmap": "涨跌热力图",
    "report": "自选股报告",
    "quality": "数据质量",
    "backtest": "均线教学回测",
}


def analysis(df, tool, out):
    d = df.copy()
    if "trade_date" not in d and {"period", "timestamp", "adjust"} <= set(d):
        if not d.period.eq("1d").all() or d.adjust.nunique(dropna=False) != 1:
            raise ValueError("DataHub CSV requires daily bars with one adjustment")
        stamps = pd.to_datetime(d.timestamp, unit="ms", utc=True)
        us = d.symbol.str.endswith(".US", na=False)
        for mask, zone in [(us, "America/New_York"), (~us, "Asia/Shanghai")]:
            d.loc[mask, "trade_date"] = stamps[mask].dt.tz_convert(zone).dt.strftime("%Y-%m-%d")
    d = d.sort_values(["symbol", "trade_date"])
    for k in ["close", "volume"]:
        d[k] = pd.to_numeric(d[k], errors="coerce")
    if tool == "quality":
        return (
            d.assign(
                duplicate=d.duplicated(["symbol", "trade_date"], keep=False),
                bad=~d.close.gt(0) | ~d.volume.ge(0) | d.trade_date.isna(),
            )
            .groupby("symbol")[["duplicate", "bad"]]
            .sum()
        )
    if (
        d.duplicated(["symbol", "trade_date"]).any()
        or d[["symbol", "close", "trade_date", "volume"]].isna().any().any()
        or (d.close <= 0).any()
        or (d.volume < 0).any()
    ):
        raise ValueError("run quality first")
    close = d.pivot(index="trade_date", columns="symbol", values="close")
    returns = close.pct_change(fill_method=None)
    if tool == "heatmap":
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(10, 4))
        data = returns.tail(10).T * 100
        image = ax.imshow(data, aspect="auto", cmap="RdYlGn_r", vmin=-5, vmax=5)
        ax.set_xticks(range(len(data.columns)), data.columns, rotation=35)
        ax.set_yticks(range(len(data.index)), data.index)
        fig.colorbar(image, label="Change %")
        fig.tight_layout()
        fig.savefig(out / "heatmap.png")
        plt.close(fig)
        return data
    if tool == "overview":
        return pd.DataFrame(
            {
                "up": (returns > 0).sum(axis=1),
                "down": (returns < 0).sum(axis=1),
                "flat": (returns == 0).sum(axis=1),
                "unknown": returns.isna().sum(axis=1),
            }
        )
    if tool == "backtest":
        held = (close > close.rolling(10).mean()).shift(1, fill_value=False)
        return (1 + returns.where(held, 0)).cumprod()
    if tool == "compare":
        common = close.dropna()
        if len(common) < 2:
            raise ValueError("need two common dates")
        return common / common.iloc[0]
    if tool == "etf":
        if len(close) < 21:
            raise ValueError("need 21 rows")
        return (
            ((close.iloc[-1] / close.iloc[-21] - 1) * 100)
            .where(close.tail(21).notna().all())
            .sort_values(ascending=False)
            .to_frame("return_20_pct")
        )
    g = d.groupby("symbol")
    d["ma5"] = g.close.transform(lambda v: v.rolling(5).mean())
    d["ma20"] = g.close.transform(lambda v: v.rolling(20).mean())
    d["change_pct"] = g.close.pct_change(fill_method=None) * 100
    d["volume_ratio"] = d.volume / g.volume.transform(
        lambda v: v.shift().rolling(5).mean()
    ).replace(0, np.nan)
    if tool == "volume":
        return d[d.volume_ratio >= 1.5]
    if tool == "report":
        return d.groupby("symbol").tail(1)
    return d


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tool", choices=TOOLS)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--csv")
    g.add_argument("--symbols", nargs="+")
    a = p.parse_args()
    out = Path("outputs") / ("live" if a.symbols else "local" if a.csv else "demo")
    out.mkdir(parents=True, exist_ok=True)
    if a.symbols:
        if len(a.symbols) > 20:
            p.error("limit 20")
        with QuantDash() as q:
            tables = [
                q.klines.get(
                    s, period="1d", count=100, adjust="forward", to_dataframe=True
                ).assign(symbol=s)
                for s in a.symbols
            ]
        if any(t.empty for t in tables):
            raise ValueError("missing history")
        df = pd.concat(tables, ignore_index=True)
    else:
        df = pd.read_csv(
            a.csv or Path(__file__).parent / "samples/daily.csv", dtype={"symbol": str}
        )
    result = analysis(df, a.tool, out)
    result.to_csv(out / (a.tool + ".csv"))
    print(out)
    print(result.tail(10).to_string())


if __name__ == "__main__":
    main()

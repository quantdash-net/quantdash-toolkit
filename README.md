# QuantDash Toolkit · 十个研究工具

<!-- profile-summary: 支持 DataHub 日线报告、盘前筛选、热力图和均线回测 -->
<!-- 项目功能变更时，同步核对并更新上方的主页简介。 -->

Python 3.11+。在仓库根目录运行，无 Key 先使用五个虚构标的和 21 行/标的模拟日线。模拟数据仅用于验证运算，交易日和收益没有市场含义。

```sh
python -m pip install -r requirements.txt
python toolkit.py report
python toolkit.py heatmap
python premarket/scripts/screen_premarket.py --quotes-csv samples/quotes.csv --klines-csv samples/daily.csv
python -m unittest
```

| 命令参数 | 输出 |
|---|---|
| overview | 当前样本逐日涨跌家数与缺口 |
| compare | 共同日期起点归一化 |
| etf | 自备 ETF 池，20 个区间变化率排名 |
| indicators | 5/20 日均线、涨跌幅及量比 |
| volume | 超过或等于此前 5 根均量 1.5 倍的记录 |
| heatmap | 最近十行日变化率 PNG，色标 ±5% |
| report | 自选最新记录与指标 |
| quality | 重复键与价格、量、日期错误计数 |
| backtest | 上一根收盘高于 MA10 时持有下一段的教学净值 |
| [盘前筛选](premarket/SKILL.md) | 快照预筛与日线综合评分，支持 CSV 输入 |

前九项支持 --csv 文件路径（symbol,trade_date,close,volume）或 --symbols 510300.SH 510500.SH，后者用自己的 QUANTDASH_API_KEY 逐只读取最近 100 根前复权日线，最多 20 只。结果写入 outputs/demo、local 或 live，同名覆盖。检查未收盘记录、同币种与交易日缺口；回测忽略执行价差、费用和可成交性，仅教学。盘前在线模式需要按池和批量日线权限，见 [定价](https://quantdash.net/pricing/)。

[申请 Key](https://quantdash.net/auth/register/?utm_source=github&utm_campaign=toolkit) · [下载与数据库](https://github.com/quantdash-net/quantdash-datahub) · [行情提醒](https://github.com/quantdash-net/quantdash-alerts) · [AI Skills](https://github.com/quantdash-net/quantdash-skills)

[浏览 QuantDash 全部项目](PROJECTS.md)

## 从 DataHub 生成报告

把路径替换为 DataHub 导出的单一复权口径日线文件。工具按交易所时区转换毫秒时间戳。请分开导出分钟线和不同复权口径。

```sh
python toolkit.py quality --csv ../quantdash-datahub/outputs/live/bars.csv
python toolkit.py report --csv ../quantdash-datahub/outputs/live/bars.csv
```

查看 `outputs/local/report.csv`。5 个交易日可算 MA5，量比需要前 5 日另加当天，MA20 至少需要 20 日。历史不足时相应列留空。

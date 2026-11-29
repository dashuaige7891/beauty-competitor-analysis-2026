# 2026 美国美妆电商竞品定价与选品分析

抓取 10 个美国美妆品牌的 Shopify 公开商品目录，分析**价格定位、黑五促销、2026 上新节奏、品类结构、套装溢价、售罄率**。

> 数据快照：2026-11-27（黑五）｜2,217 个商品｜4,613 个变体｜1,982 个美妆有效商品
> 数据范围：公开商品目录，不含订单、客户、支付信息
> 价格单位：美元

## 项目亮点

- **数据是今年的**：2026-11-27 实时快照，不是历史公开数据集。
- **合规抓取**：只读 Shopify 公开 `/products.json`，先检查 `robots.txt`，限速 1.2 秒/请求，带缓存和重试。
- **两层数据模型**：商品表 + 变体表，支持价格带、色号宽度、套装/单品拆分。
- **14 条 SQL**：窗口函数、CTE、条件聚合、`HAVING`、`NULLIF`，覆盖品牌总览到新品价格变化。
- **9 张图表**：价格定位、价格带、促销强度、上新节奏、品类结构、价格热力图、售罄率、套装溢价、新品价格变化。
- **Excel 汇总表**：11 个 sheet，覆盖核心指标、品牌总览、价格带、促销、上新、套装、售罄、尾数、新品价格、色号宽度，可直接用于汇报。
- **结论可落地**：给出价格带选择、促销节奏、套装设计、色号宽度建议。

## 核心结果

| 指标 | 结果 |
|---|---|
| 品牌数 | 10 个 |
| 商品数 / 变体数 | 2,217 / 4,613 |
| 美妆有效商品 | 1,982 个（非套装单品 1,452 个） |
| 2026 新品 | 660 个，占 33.3% |
| 套装/礼盒 | 530 个，占 26.7% |
| 价格中位价范围 | ColourPop \$10 → Pat McGrath Labs \$39 |
| 最拥挤价格带 | \$20–30（Glossier、Summer Fridays、Kosas、Tower 28） |
| 黑五划线价覆盖 | Rare Beauty 100%、Kylie 78.2%、Kosas 0% |
| 套装溢价最高 | Kylie +282%、ColourPop +185% |
| 售罄率最高 | Pat McGrath 32.5%、Rare Beauty 29.4% |
| 2026 上新峰值 | 9 月 107 个、11 月 91 个、1 月 92 个 |

### 1. 价格定位

![品牌价格定位](docs/images/01_品牌价格定位.png)

非套装单品中位价：Pat McGrath \$39、Ilia \$37.5、Saie \$29、Glossier/Summer Fridays \$26、Kosas \$25.5、Tower 28 \$20、Kylie \$17.5、Rare Beauty \$16.8、ColourPop \$10。

### 2. 黑五促销

![黑五促销强度](docs/images/03_黑五促销强度.png)

Rare Beauty 全部单品挂划线价（平均深度 22%），Kylie 78.2%（统一 30%）；Kosas 0%、Summer Fridays 1.0%、ColourPop 1.3%。两种流派：统一折扣冲量 vs 不打折保护价格锚。

### 3. 2026 上新节奏

![2026 上新节奏](docs/images/04_2026上新节奏.png)

9 月 107 个、11 月 91 个、1 月 92 个；2 月只有 11 个。Holiday 前铺货特征明显。

### 4. 套装溢价

![套装溢价](docs/images/08_套装溢价.png)

Kylie 套装中位价 \$87 vs 单品 \$23（+282%）；ColourPop \$37 vs \$13（+185%）。套装是拉高客单的核心工具。

> 完整结论、业务建议、局限见 [`report/analysis_report.md`](report/analysis_report.md)。

## 数据来源与合规

数据来自 10 个品牌 Shopify 店铺公开的 `/products.json`：

- ColourPop、Kylie Cosmetics、Glossier、Rare Beauty、Tower 28
- Saie、Summer Fridays、Kosas、Ilia、Pat McGrath Labs

字段包括：商品标题、类型、标签、上架时间、变体价格、划线价、库存状态。

**不抓取**：订单、客户、手机号、地址、支付信息。

脚本会先检查 `robots.txt`，如果明确禁止 `/products.json` 就跳过；请求间隔 1.2 秒，失败指数退避；原始 JSON 和数据库只放本地，不提交 GitHub。

> 划线价是商品页价格呈现，可能是 MSRP 锚点或临时折扣，不等于真实成交价；售罄率不等于销量。

## 快速开始

```bash
pip install -r requirements.txt

# 1. 抓取公开商品目录（10 个品牌，带缓存）
python scripts/01_scrape_catalog.py

# 2. 清洗并建 SQLite
python scripts/02_build_db.py

# 3. 生成 9 张图表
python scripts/03_charts.py

# 4. 执行 14 条 SQL，导出 Markdown
python scripts/04_run_sql.py

# 5. 导出 Excel 汇总表（11 个 sheet）
python scripts/05_export_excel.py
```

产物：

- `data/catalog.db`：SQLite 分析库（不提交）
- `data/processed/products.csv`、`variants.csv`、`brand_summary.csv`
- `docs/images/*.png`
- `report/analysis_summary.xlsx`：11 个 sheet 的 Excel 汇总表
- `report/sql_results.md`
- `report/analysis_report.md`

## 目录结构

```
beauty-competitor-2026/
├── scripts/
│   ├── brands.py              # 品牌配置
│   ├── 01_scrape_catalog.py   # 抓取 Shopify 公开目录
│   ├── 02_build_db.py         # 清洗、分类、建库
│   ├── 03_charts.py           # 9 张图表
│   ├── 04_run_sql.py          # 执行 SQL 并导出 Markdown
│   └── 05_export_excel.py     # 导出 Excel 汇总表
├── sql/
│   └── analysis.sql           # 14 条分析 SQL
├── data/
│   ├── raw/                   # 原始 JSON（不提交）
│   ├── processed/             # 清洗后 CSV（提交）
│   └── catalog.db             # SQLite（不提交）
├── docs/images/               # 图表
├── report/
│   ├── analysis_report.md     # 完整报告
│   ├── analysis_summary.xlsx  # Excel 汇总表
│   └── sql_results.md         # SQL 结果
├── requirements.txt
└── README.md
```

## 分析口径

- **美妆有效商品**：`is_beauty = 1 AND is_gift = 0 AND price_median > 0`，排除礼品卡、小样、GWP、周边、运费保护、测试商品。
- **商品价格**：有效变体价格的中位数。
- **价格定位/价格带/尾数/新品对比**：只看非套装单品 `is_set = 0`。
- **划线价**：`compare_at_price > price` 才算；折扣深度 = `1 - price / compare_at_price`。
- **售罄率**：变体维度 `available = false` 的占比。
- **2026 新品**：`published_year = 2026`；`published_at` 可能因重新上架而更新。
- **品类**：标题、商品类型、标签规则映射；套装/礼盒优先识别。

## 局限

1. 没有成交数据，售罄率/划线价/上新节奏都是供给端信号，不能直接等于销量或 GMV。
2. 2026-11-27 是黑五，促销覆盖率和套装占比会高于全年平均。
3. 划线价可能是 MSRP 锚点，也可能是临时折扣；没有历史价格，无法区分。
4. `published_at` 可能因重新上架而更新；1 月上新可能包含批量导入。
5. 品类是规则映射，存在误分类；结论看趋势，不要抠单个商品。
6. 10 个品牌是手动选择，不是随机抽样，不能代表整个美国美妆市场。
7. ColourPop 每个色号是独立商品（1 variant/product），与 Rare/Kylie 的多变体结构不同，色号宽度不可直接比较。

## 简历写法

> **2026 美国美妆电商竞品定价与选品分析**｜Python / SQLite / SQL / Matplotlib
>
> - 抓取 10 个美妆品牌 Shopify 公开商品目录（2,217 个商品、4,613 个变体），用 `country=US` 统一美元口径，按商品/变体两层建模。
> - 用 SQL 窗口函数、CTE、条件聚合完成品牌价格定位、价格带、折扣深度、上新节奏、套装溢价、售罄率等 14 项分析。
> - 发现 \$20–30 为最拥挤价格带；黑五 Rare Beauty 100%、Kylie 78.2% 挂划线价，而 Kosas 0%、ColourPop 1.3%；套装溢价 Kylie +282%、ColourPop +185%。
> - 输出 9 张图表、Excel 汇总表和竞品定价报告，给出价格带选择、促销节奏、套装设计、色号宽度建议。

面试时主动说明：数据是公开商品目录，不含订单和用户；售罄率不等于销量，划线价不等于成交价。这句话能挡住大部分“数据哪来的”追问。

#!/usr/bin/env python3
"""生成 2026 美妆竞品分析图表（9 张）。"""
from pathlib import Path
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd
import seaborn as sns

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "data" / "catalog.db"
OUT = BASE / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)

if not DB.exists():
    raise SystemExit(
        "未找到 data/catalog.db，请先运行 scripts/02_build_db.py 生成分析库。"
    )

# 中文字体：优先 Windows 黑体，其次 Noto Sans CJK
for font_path in [
    "/mnt/c/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/simhei.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]:
    if Path(font_path).exists():
        font_manager.fontManager.addfont(font_path)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=font_path).get_name()
        break
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 160
plt.rcParams["savefig.bbox"] = "tight"

PALETTE = ["#2E86AB", "#6FB3B8", "#F6C85F", "#F29E4C", "#D1495B", "#7B2D26"]
GREY = "#5C5C5C"


def load(sql: str) -> pd.DataFrame:
    with sqlite3.connect(DB) as conn:
        return pd.read_sql_query(sql, conn)


def style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", alpha=0.2, linestyle="--")
    ax.set_axisbelow(True)


def save(fig, name):
    path = OUT / name
    fig.savefig(path)
    plt.close(fig)
    print("saved", path)


def chart_price_position():
    df = load("""
        SELECT brand_name, median_price, p25_price, p75_price, single_products
        FROM brand_summary ORDER BY median_price
    """)
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = plt.cm.viridis(np.linspace(0.15, 0.85, len(df)))
    xerr = np.vstack([df.median_price - df.p25_price, df.p75_price - df.median_price])
    ax.barh(df.brand_name, df.median_price, xerr=xerr, color=colors, alpha=0.9,
            error_kw={"ecolor": "#444", "capsize": 3, "lw": 1})
    for i, row in enumerate(df.itertuples()):
        ax.text(row.p75_price + 1.5, i, f"\\${row.median_price:.0f}  (n={row.single_products})",
                va="center", fontsize=9, color="#222")
    ax.set_xlim(0, 78)
    ax.set_xlabel("非套装单品中位价（美元）")
    style(ax)
    fig.text(0.01, 0.98, "品牌价格定位：中位价与 P25–P75 区间", fontsize=15, weight="bold", va="top")
    fig.text(0.01, 0.93, "2026-11-27 快照；误差线为四分位区间；n 为单品数", fontsize=9, color=GREY, va="top")
    save(fig, "01_品牌价格定位.png")


def chart_price_bands():
    df = load("""
        SELECT b.brand_name, p.price_band, p.products
        FROM price_bands p JOIN brand_summary b ON b.brand_key = p.brand_key
    """)
    order = load("SELECT brand_name FROM brand_summary ORDER BY median_price")["brand_name"].tolist()
    bands = ["<$10", "$10-20", "$20-30", "$30-50", "$50-100", "$100+"]
    pivot = df.pivot_table(index="brand_name", columns="price_band", values="products", aggfunc="sum").fillna(0)
    pivot = pivot.reindex(index=order, columns=bands).fillna(0)
    pct = pivot.div(pivot.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(10, 6))
    left = np.zeros(len(pct))
    for band, color in zip(bands, PALETTE):
        ax.barh(pct.index, pct[band], left=left, color=color, label=band, height=0.65)
        left += pct[band].values
    under20 = pct[["<$10", "$10-20"]].sum(axis=1)
    for i, (brand, val) in enumerate(under20.items()):
        ax.text(101, i, f"{val:.0f}% <$20", va="center", fontsize=8.5, color="#333")
    ax.set_xlim(0, 118)
    ax.set_xlabel("单品数量占比（%）")
    ax.set_title("价格带结构：$20 以下单品占比", loc="left", fontsize=15, weight="bold")
    ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(0.45, -0.22), frameon=False, fontsize=9)
    style(ax)
    save(fig, "02_价格带结构.png")


def chart_promo():
    df = load("""
        SELECT brand_name,
               COUNT(*) AS single_products,
               SUM(has_discount) * 100.0 / COUNT(*) AS compare_at_pct,
               AVG(CASE WHEN has_discount = 1 THEN max_discount_pct END) * 100 AS avg_depth_pct
        FROM products
        WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
        GROUP BY brand_name
        ORDER BY compare_at_pct
    """).fillna(0)
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axes[0]
    colors = ["#D1495B" if x >= 80 else "#2E86AB" for x in df.compare_at_pct]
    ax.barh(df.brand_name, df.compare_at_pct, color=colors, alpha=0.9)
    for i, row in enumerate(df.itertuples()):
        ax.text(row.compare_at_pct + 1.5, i, f"{row.compare_at_pct:.0f}%", va="center", fontsize=9)
    ax.set_xlim(0, 112)
    ax.set_xlabel("有划线价的单品占比（%）")
    ax.set_title("划线价覆盖率", loc="left", fontsize=12, weight="bold")
    style(ax)

    ax = axes[1]
    d = df[df.avg_depth_pct > 0].sort_values("avg_depth_pct")
    ax.barh(d.brand_name, d.avg_depth_pct, color="#F29E4C", alpha=0.9)
    for i, row in enumerate(d.itertuples()):
        ax.text(row.avg_depth_pct + 0.6, i, f"{row.avg_depth_pct:.0f}%", va="center", fontsize=9)
    ax.set_xlim(0, 46)
    ax.set_xlabel("有划线价商品的平均折扣深度（%）")
    ax.set_title("折扣深度", loc="left", fontsize=12, weight="bold")
    style(ax)

    fig.suptitle("黑五周划线价：覆盖率与折扣深度", x=0.01, ha="left", fontsize=15, weight="bold")
    fig.text(0.01, 0.92, "仅统计非套装单品；划线价是商品页价格呈现，不等同于真实成交折扣",
             fontsize=9, color=GREY)
    fig.subplots_adjust(top=0.80)
    save(fig, "03_黑五促销强度.png")


def chart_launch():
    df = load("""
        SELECT m.published_month, b.brand_name, m.new_products
        FROM brand_month m JOIN brand_summary b ON b.brand_key = m.brand_key
    """)
    pivot = df.pivot_table(index="published_month", columns="brand_name",
                           values="new_products", aggfunc="sum").fillna(0)
    months = [f"2026-{m:02d}" for m in range(1, 12)]
    pivot = pivot.reindex(months).fillna(0)
    top = pivot.sum().sort_values(ascending=False).head(6).index.tolist()
    plot = pivot[top].copy()
    plot["其他品牌"] = pivot.drop(columns=top).sum(axis=1)

    fig, ax = plt.subplots(figsize=(11, 5.8))
    bottom = np.zeros(len(plot))
    colors = PALETTE + ["#B0B0B0"]
    for col, color in zip(plot.columns, colors):
        ax.bar(plot.index, plot[col], bottom=bottom, label=col, color=color, width=0.7)
        bottom += plot[col].values
    for i, total in enumerate(bottom):
        ax.text(i, total + 2, f"{int(total)}", ha="center", fontsize=9, color="#222")
    ax.set_ylabel("2026 年上新商品数")
    ax.set_title("2026 年月度上新节奏", loc="left", fontsize=15, weight="bold")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False, fontsize=9)
    ax.set_ylim(0, max(bottom) * 1.18)
    ax.grid(axis="y", alpha=0.2, linestyle="--")
    ax.set_axisbelow(True)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    save(fig, "04_2026上新节奏.png")


def chart_category_mix():
    df = load("""
        SELECT brand_name, category, COUNT(*) AS products
        FROM products
        WHERE is_beauty=1 AND is_gift=0 AND price_median>0
        GROUP BY brand_name, category
    """)
    cat_cn = {
        "Lips": "唇部", "Cheeks": "颊彩", "Eyes": "眼部", "Face": "底妆",
        "Skincare": "护肤", "Fragrance": "香氛", "Sets & Kits": "套装/礼盒",
    }
    keep = list(cat_cn.keys())
    df["cat"] = df.category.where(df.category.isin(keep), "其他")
    pivot = df.pivot_table(index="brand_name", columns="cat", values="products", aggfunc="sum").fillna(0)
    order = load("SELECT brand_name FROM brand_summary ORDER BY median_price")["brand_name"].tolist()
    cols = [cat_cn[c] for c in keep] + ["其他"]
    pivot = pivot.rename(columns=cat_cn).reindex(index=order, columns=cols).fillna(0)
    pct = pivot.div(pivot.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(10.5, 6))
    left = np.zeros(len(pct))
    colors = PALETTE + ["#8C8C8C", "#C9C9C9"]
    for col, color in zip(cols, colors):
        ax.barh(pct.index, pct[col], left=left, color=color, label=col, height=0.65)
        left += pct[col].values
    set_pct = pct["套装/礼盒"]
    for i, (brand, val) in enumerate(set_pct.items()):
        ax.text(101, i, f"套装/礼盒 {val:.0f}%", va="center", fontsize=8.5, color="#333")
    ax.set_xlim(0, 120)
    ax.set_xlabel("商品数量占比（%）")
    ax.set_title("品类结构：套装/礼盒占比", loc="left", fontsize=15, weight="bold")
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.45, -0.24), frameon=False, fontsize=9)
    style(ax)
    save(fig, "05_品类结构.png")


def chart_price_heatmap():
    df = load("""
        SELECT brand_name, category, price_median
        FROM products
        WHERE is_beauty=1 AND is_gift=0 AND price_median>0 AND is_set=0
    """)
    cat_cn = {"Lips": "唇部", "Cheeks": "颊彩", "Eyes": "眼部",
              "Face": "底妆", "Skincare": "护肤", "Fragrance": "香氛"}
    cats = list(cat_cn.keys())
    pivot = df[df.category.isin(cats)].pivot_table(
        index="brand_name", columns="category", values="price_median", aggfunc="median"
    )
    order = load("SELECT brand_name FROM brand_summary ORDER BY median_price DESC")["brand_name"].tolist()
    pivot = pivot.reindex(index=order, columns=cats).rename(columns=cat_cn)

    fig, ax = plt.subplots(figsize=(9.5, 6))
    sns.heatmap(pivot, annot=True, fmt=".0f", cmap="YlOrRd", mask=pivot.isna(),
                linewidths=0.6, linecolor="white", cbar_kws={"label": "中位价（美元）"},
                annot_kws={"fontsize": 9}, ax=ax)
    ax.set_xlabel("")
    ax.set_ylabel("")
    fig.text(0.01, 0.98, "同品类价格热力图：品牌间价差", fontsize=15, weight="bold", va="top")
    fig.text(0.01, 0.93, "非套装单品中位价；空白表示该品牌该品类样本不足",
             fontsize=9, color=GREY, va="top")
    fig.subplots_adjust(top=0.84)
    save(fig, "06_品类价格热力图.png")


def chart_soldout():
    df = load("""
        SELECT brand_name,
               SUM(sold_out_variants) * 100.0 / SUM(variant_count) AS overall,
               SUM(CASE WHEN is_new_2026=1 THEN sold_out_variants ELSE 0 END) * 100.0 /
                   NULLIF(SUM(CASE WHEN is_new_2026=1 THEN variant_count ELSE 0 END), 0) AS new_rate,
               SUM(CASE WHEN is_new_2026=0 THEN sold_out_variants ELSE 0 END) * 100.0 /
                   NULLIF(SUM(CASE WHEN is_new_2026=0 THEN variant_count ELSE 0 END), 0) AS old_rate
        FROM products
        WHERE is_beauty=1 AND is_gift=0 AND price_median>0
        GROUP BY brand_name ORDER BY overall
    """).fillna(0)
    fig, ax = plt.subplots(figsize=(10, 6))
    y = np.arange(len(df))
    h = 0.26
    ax.barh(y + h, df.overall, height=h, color="#8A8A8A", label="全部")
    ax.barh(y, df.new_rate, height=h, color="#D1495B", label="2026 新品")
    ax.barh(y - h, df.old_rate, height=h, color="#2E86AB", label="老品")
    ax.set_yticks(y)
    ax.set_yticklabels(df.brand_name)
    ax.set_xlabel("售罄变体占比（%）")
    ax.set_title("售罄率：新品 vs 老品", loc="left", fontsize=15, weight="bold")
    ax.legend(ncol=3, loc="lower right", frameon=False)
    style(ax)
    save(fig, "07_售罄率.png")


def chart_set_premium():
    df = load("""
        SELECT brand_name,
               AVG(CASE WHEN is_set=1 THEN price_median END) AS set_median,
               AVG(CASE WHEN is_set=0 THEN price_median END) AS single_median,
               SUM(is_set) AS sets
        FROM products
        WHERE is_beauty=1 AND is_gift=0 AND price_median>0
        GROUP BY brand_name
        HAVING set_median IS NOT NULL AND single_median IS NOT NULL
        ORDER BY (set_median / single_median - 1)
    """)
    df["premium"] = (df.set_median / df.single_median - 1) * 100
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(df.brand_name, df.premium, color="#6FB3B8", alpha=0.95)
    for i, row in enumerate(df.itertuples()):
        ax.text(row.premium + 4, i, f"+{row.premium:.0f}%   \\${row.set_median:.0f} vs \\${row.single_median:.0f}",
                va="center", fontsize=8.8, color="#222")
    ax.set_xlim(0, 360)
    ax.set_xlabel("套装中位价相对单品的溢价（%）")
    fig.text(0.01, 0.98, "套装溢价：用组合装拉高客单", fontsize=15, weight="bold", va="top")
    fig.text(0.01, 0.93, "套装通常含多件商品，溢价不等于同款加价率；标注为套装 vs 单品中位价",
             fontsize=9, color=GREY, va="top")
    fig.subplots_adjust(top=0.84)
    style(ax)
    save(fig, "08_套装溢价.png")


def chart_new_vs_old():
    df = load("""
        SELECT brand_name,
               AVG(CASE WHEN is_new_2026=1 THEN price_median END) AS new_median,
               AVG(CASE WHEN is_new_2026=0 THEN price_median END) AS old_median,
               SUM(CASE WHEN is_new_2026=1 THEN 1 ELSE 0 END) AS new_n,
               SUM(CASE WHEN is_new_2026=0 THEN 1 ELSE 0 END) AS old_n
        FROM products
        WHERE is_beauty=1 AND is_gift=0 AND price_median>0 AND is_set=0
        GROUP BY brand_name
        HAVING new_n >= 3 AND old_n >= 3
        ORDER BY (new_median / old_median - 1)
    """)
    df["change"] = (df.new_median / df.old_median - 1) * 100
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for i, row in enumerate(df.itertuples()):
        color = "#2E86AB" if row.change >= 0 else "#D1495B"
        ax.plot([row.old_median, row.new_median], [i, i], color=color, lw=2, alpha=0.6)
        ax.scatter(row.old_median, i, color="#8A8A8A", s=55, zorder=3)
        ax.scatter(row.new_median, i, color=color, s=65, zorder=4)
        ax.text(max(row.old_median, row.new_median) + 1.8, i, f"{row.change:+.0f}%  (n={row.new_n})",
                va="center", fontsize=9, color=color)
    ax.set_yticks(range(len(df)))
    ax.set_yticklabels(df.brand_name)
    ax.set_xlabel("非套装单品中位价（美元）")
    ax.set_title("2026 新品 vs 老品：中位价变化", loc="left", fontsize=15, weight="bold")
    ax.scatter([], [], color="#8A8A8A", s=55, label="老品")
    ax.scatter([], [], color="#2E86AB", s=65, label="新品（涨价）")
    ax.scatter([], [], color="#D1495B", s=65, label="新品（降价）")
    ax.legend(loc="upper right", frameon=False)
    style(ax)
    save(fig, "09_新品价格变化.png")


def main():
    chart_price_position()
    chart_price_bands()
    chart_promo()
    chart_launch()
    chart_category_mix()
    chart_price_heatmap()
    chart_soldout()
    chart_set_premium()
    chart_new_vs_old()
    print(f"\n全部图表已生成到 {OUT}")


if __name__ == "__main__":
    main()

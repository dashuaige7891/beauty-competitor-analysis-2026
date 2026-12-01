"""Export the 2026 beauty competitor analysis to a formatted Excel workbook."""

from pathlib import Path
import sqlite3

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parent.parent
DB = BASE / "data" / "catalog.db"
OUT = BASE / "report" / "analysis_summary.xlsx"

FONT = "微软雅黑"
NAVY = "1F3864"
LIGHT = "EAF1F8"
GREY = "666666"

TITLE_FONT = Font(name=FONT, size=15, bold=True, color=NAVY)
SUB_FONT = Font(name=FONT, size=9, color=GREY)
HEADER_FONT = Font(name=FONT, size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name=FONT, size=10, color="222222")
BOLD_FONT = Font(name=FONT, size=10, bold=True, color=NAVY)
HEADER_FILL = PatternFill("solid", fgColor=NAVY)
ALT_FILL = PatternFill("solid", fgColor=LIGHT)
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

BAND_ORDER = ["<$10", "$10-20", "$20-30", "$30-50", "$50-100", "$100+"]


def query(sql: str) -> pd.DataFrame:
    with sqlite3.connect(DB) as conn:
        return pd.read_sql_query(sql, conn)


def style_sheet(ws, ncols: int, title: str, subtitle: str):
    ws.sheet_view.showGridLines = False
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    cell = ws.cell(1, 1, title)
    cell.font = TITLE_FONT
    cell.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 26
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    cell = ws.cell(2, 1, subtitle)
    cell.font = SUB_FONT
    cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[2].height = 28
    ws.freeze_panes = "A4"


def write_table(ws, df: pd.DataFrame, formats=None, widths=None, start_row=3):
    formats = formats or {}
    for j, col in enumerate(df.columns, 1):
        c = ws.cell(start_row, j, str(col))
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[start_row].height = 24
    for i, row in enumerate(df.itertuples(index=False), start_row + 1):
        for j, value in enumerate(row, 1):
            if pd.isna(value):
                value = None
            c = ws.cell(i, j, value)
            c.font = BODY_FONT
            c.border = BORDER
            c.alignment = Alignment(vertical="center", wrap_text=(j == 1 and isinstance(value, str) and len(value) > 24))
            if (i - start_row) % 2 == 0:
                c.fill = ALT_FILL
            if j - 1 in formats:
                c.number_format = formats[j - 1]
    ws.auto_filter.ref = f"A{start_row}:{get_column_letter(len(df.columns))}{start_row + len(df)}"
    for j, col in enumerate(df.columns, 1):
        if widths and j - 1 < len(widths):
            width = widths[j - 1]
        else:
            sample = [len(str(col))] + [len(str(v)) for v in df.iloc[:, j - 1].head(50) if not pd.isna(v)]
            width = min(max(sample) * 1.6 + 3, 42)
        ws.column_dimensions[get_column_letter(j)].width = width


def add_table_sheet(wb, name, title, subtitle, df, formats=None, widths=None):
    ws = wb.create_sheet(name)
    style_sheet(ws, len(df.columns), title, subtitle)
    write_table(ws, df, formats, widths)
    return ws


def add_kpi_sheet(wb, rows):
    ws = wb.create_sheet("核心指标")
    style_sheet(ws, 3, "2026 美国美妆竞品核心指标",
                "数据快照 2026-11-27（黑五）；仅公开商品目录，不含订单/客户/支付信息。")
    for j, h in enumerate(["指标", "数值", "说明"], 1):
        c = ws.cell(3, j, h)
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER
    ws.row_dimensions[3].height = 24
    for i, (label, value, fmt, note) in enumerate(rows, 4):
        ws.cell(i, 1, label).font = BOLD_FONT
        c = ws.cell(i, 2, value)
        c.font = BODY_FONT
        c.alignment = Alignment(horizontal="right", vertical="center")
        if fmt:
            c.number_format = fmt
        ws.cell(i, 3, note).font = BODY_FONT
        for j in range(1, 4):
            ws.cell(i, j).border = BORDER
            if (i - 4) % 2 == 0:
                ws.cell(i, j).fill = ALT_FILL
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 22
    ws.column_dimensions["C"].width = 66
    for i in range(4, 4 + len(rows)):
        ws.cell(i, 3).alignment = Alignment(vertical="center", wrap_text=True)


def main():
    if not DB.exists():
        raise SystemExit(
            "未找到 data/catalog.db，请先运行 scripts/02_build_db.py 生成分析库。"
        )
    summary = query("SELECT * FROM brand_summary ORDER BY median_price")
    products = query("""
        SELECT * FROM products
        WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
    """)
    counts = {
        "products": int(query("SELECT COUNT(*) AS n FROM products").iloc[0].n),
        "variants": int(query("SELECT COUNT(*) AS n FROM variants").iloc[0].n),
        "beauty": len(products),
        "single": int(len(products[products["is_set"] == 0])),
        "sets": int(len(products[products["is_set"] == 1])),
        "new": int(len(products[products["is_new_2026"] == 1])),
    }
    ending_dot = int(query("SELECT products FROM price_endings WHERE price_ending = '.00'").iloc[0, 0])
    ending_total = int(query("SELECT SUM(products) AS n FROM price_endings").iloc[0].n)
    min_brand = summary.iloc[0].brand_name
    max_brand = summary.iloc[-1].brand_name

    wb = Workbook()
    wb.remove(wb.active)
    add_kpi_sheet(wb, [
        ("品牌数", int(len(summary)), '#,##0', "10 个美国美妆品牌"),
        ("商品数", counts["products"], '#,##0', "原始商品目录商品数"),
        ("变体数", counts["variants"], '#,##0', "商品下的色号/规格数"),
        ("美妆有效商品", counts["beauty"], '#,##0', "排除礼品卡、小样、GWP、周边、服务"),
        ("非套装单品", counts["single"], '#,##0', "价格定位/价格带/新品对比口径"),
        ("套装/礼盒", counts["sets"], '#,##0', "组合装、礼盒、kit"),
        ("套装占比", counts["sets"] / counts["beauty"] * 100, '0.0"%"', "套装 / 美妆有效商品"),
        ("2026 新品", counts["new"], '#,##0', "published_year = 2026"),
        ("2026 新品占比", counts["new"] / counts["beauty"] * 100, '0.0"%"', "2026 新品 / 美妆有效商品"),
        ("价格中位价最低", float(summary.median_price.min()), '$#,##0.00', min_brand),
        ("价格中位价最高", float(summary.median_price.max()), '$#,##0.00', max_brand),
        ("价格尾数 .00 占比", ending_dot / ending_total * 100, '0.0"%"', "非套装单品；整数定价为主"),
        ("数据快照", "2026-11-27", None, "黑五当天，促销覆盖高于全年平均"),
        ("价格口径", "美元", None, "抓取时强制 country=US"),
        ("售罄率口径", "变体 available=false", None, "不是销量，不能直接推断需求"),
        ("划线价口径", "compare_at_price > price", None, "商品页价格呈现，不等于真实成交价"),
    ])

    overview = summary[[
        "brand_name", "products", "single_products", "variants", "median_price",
        "p25_price", "p75_price", "discount_product_share", "sold_out_variant_share",
        "new_2026_share", "set_share", "avg_variants",
    ]].copy()
    for col in ["discount_product_share", "sold_out_variant_share", "new_2026_share", "set_share"]:
        overview[col] = (overview[col] * 100).round(1)
    overview.columns = [
        "品牌", "商品数", "非套装单品", "变体数", "中位价", "P25", "P75",
        "有划线价占比", "售罄率", "2026 新品占比", "套装占比", "平均变体数",
    ]
    add_table_sheet(
        wb, "品牌总览", "品牌价格定位与结构",
        "按非套装单品中位价升序；价格单位为美元。",
        overview,
        {1: '#,##0', 2: '#,##0', 3: '#,##0', 4: '$#,##0.00', 5: '$#,##0.00', 6: '$#,##0.00',
         7: '0.0"%"', 8: '0.0"%"', 9: '0.0"%"', 10: '0.0"%"', 11: '0.00'},
        [18, 8, 10, 8, 10, 10, 10, 12, 10, 13, 10, 10],
    )

    bands = query("""
        SELECT b.brand_name, p.price_band, p.products
        FROM price_bands p JOIN brand_summary b ON b.brand_key = p.brand_key
    """)
    band_pivot = bands.pivot_table(index="brand_name", columns="price_band", values="products", aggfunc="sum").fillna(0)
    band_pivot = band_pivot.reindex(index=summary.brand_name.tolist(), columns=BAND_ORDER).fillna(0).astype(int)
    band_pivot["合计"] = band_pivot.sum(axis=1)
    band_pivot["<$20 占比"] = ((band_pivot["<$10"] + band_pivot["$10-20"]) / band_pivot["合计"] * 100).round(1)
    band_pivot = band_pivot.reset_index().rename(columns={"brand_name": "品牌"})
    add_table_sheet(
        wb, "价格带", "价格带结构（非套装单品）",
        "单元格为商品数；<$20 占比用于识别低价带覆盖。",
        band_pivot, {i: '#,##0' for i in range(1, 8)} | {8: '0.0"%"'},
        [18, 8, 9, 9, 9, 9, 9, 8, 10],
    )

    promo = query("""
        SELECT brand_name,
               COUNT(*) AS single_products,
               SUM(has_discount) AS with_compare_at,
               ROUND(SUM(has_discount) * 100.0 / COUNT(*), 1) AS compare_at_pct,
               ROUND(AVG(CASE WHEN has_discount = 1 THEN max_discount_pct END) * 100, 1) AS avg_depth_pct,
               ROUND(MAX(CASE WHEN has_discount = 1 THEN max_discount_pct END) * 100, 1) AS max_depth_pct
        FROM products
        WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
        GROUP BY brand_name ORDER BY compare_at_pct DESC
    """)
    promo.columns = ["品牌", "非套装单品", "有划线价", "划线价覆盖率", "平均折扣深度", "最大折扣深度"]
    add_table_sheet(
        wb, "黑五促销", "黑五划线价覆盖率与折扣深度",
        "仅统计非套装单品；划线价可能是 MSRP 锚点或临时折扣，不等于真实成交价。",
        promo, {1: '#,##0', 2: '#,##0', 3: '0.0"%"', 4: '0.0"%"', 5: '0.0"%"'},
        [18, 10, 10, 13, 13, 13],
    )

    months = [f"2026-{m:02d}" for m in range(1, 12)]
    launch = query("""
        SELECT m.published_month, b.brand_name, m.new_products
        FROM brand_month m JOIN brand_summary b ON b.brand_key = m.brand_key
    """)
    launch_pivot = launch.pivot_table(index="published_month", columns="brand_name",
                                      values="new_products", aggfunc="sum").fillna(0)
    launch_pivot = launch_pivot.reindex(months).fillna(0).astype(int)
    launch_pivot["合计"] = launch_pivot.sum(axis=1)
    launch_pivot = launch_pivot.reset_index().rename(columns={"published_month": "月份"})
    add_table_sheet(
        wb, "月度上新", "2026 年月度上新节奏",
        "published_year = 2026；published_at 可能因重新上架而更新。",
        launch_pivot, {i: '#,##0' for i in range(1, len(launch_pivot.columns))},
        [10] + [8] * (len(launch_pivot.columns) - 1),
    )

    category = query("SELECT * FROM category_summary ORDER BY products DESC")
    for col in ["discount_share", "new_2026_share", "sold_out_rate"]:
        category[col] = (category[col] * 100).round(1)
    category.columns = ["品类", "商品数", "中位价", "有划线价占比", "2026 新品占比", "售罄率"]
    add_table_sheet(
        wb, "品类结构", "品类结构与价格",
        "品类由标题、商品类型、标签规则映射；套装/礼盒优先识别。",
        category, {1: '#,##0', 2: '$#,##0.00', 3: '0.0"%"', 4: '0.0"%"', 5: '0.0"%"'},
        [18, 10, 10, 13, 13, 10],
    )

    sets = query("""
        SELECT brand_name,
               SUM(CASE WHEN is_set = 1 THEN 1 ELSE 0 END) AS sets,
               SUM(CASE WHEN is_set = 0 THEN 1 ELSE 0 END) AS singles,
               ROUND(AVG(CASE WHEN is_set = 1 THEN price_median END), 2) AS set_median,
               ROUND(AVG(CASE WHEN is_set = 0 THEN price_median END), 2) AS single_median
        FROM products
        WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
        GROUP BY brand_name
        HAVING set_median IS NOT NULL AND single_median IS NOT NULL
        ORDER BY (set_median / single_median - 1) DESC
    """)
    sets["premium_pct"] = ((sets.set_median / sets.single_median - 1) * 100).round(1)
    sets.columns = ["品牌", "套装数", "单品数", "套装中位价", "单品中位价", "套装溢价"]
    add_table_sheet(
        wb, "套装溢价", "套装/礼盒溢价",
        "套装通常含多件商品，溢价不等于同款加价率；用于观察组合装对客单的拉动。",
        sets, {1: '#,##0', 2: '#,##0', 3: '$#,##0.00', 4: '$#,##0.00', 5: '0.0"%"'},
        [18, 10, 10, 12, 12, 12],
    )

    soldout = query("""
        SELECT brand_name,
               ROUND(SUM(sold_out_variants) * 100.0 / SUM(variant_count), 1) AS overall,
               ROUND(SUM(CASE WHEN is_new_2026 = 1 THEN sold_out_variants ELSE 0 END) * 100.0 /
                     NULLIF(SUM(CASE WHEN is_new_2026 = 1 THEN variant_count ELSE 0 END), 0), 1) AS new_rate,
               ROUND(SUM(CASE WHEN is_new_2026 = 0 THEN sold_out_variants ELSE 0 END) * 100.0 /
                     NULLIF(SUM(CASE WHEN is_new_2026 = 0 THEN variant_count ELSE 0 END), 0), 1) AS old_rate
        FROM products
        WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
        GROUP BY brand_name ORDER BY overall DESC
    """)
    soldout.columns = ["品牌", "整体售罄率", "2026 新品售罄率", "老品售罄率"]
    add_table_sheet(
        wb, "售罄率", "售罄率：新品 vs 老品",
        "变体维度 available=false 占比；不是销量，不能直接推断需求。",
        soldout, {1: '0.0"%"', 2: '0.0"%"', 3: '0.0"%"'}, [18, 12, 15, 12],
    )

    endings = query("SELECT price_ending, products FROM price_endings ORDER BY products DESC")
    endings["pct"] = (endings.products / endings.products.sum() * 100).round(1)
    endings.columns = ["价格尾数", "商品数", "占比"]
    add_table_sheet(
        wb, "价格尾数", "价格尾数分布（非套装单品）",
        "美妆品牌明显偏好整数定价，而不是 $19.99。",
        endings, {1: '#,##0', 2: '0.0"%"'}, [12, 10, 10],
    )

    new_old = query("""
        SELECT brand_name,
               SUM(CASE WHEN is_new_2026 = 1 THEN 1 ELSE 0 END) AS new_n,
               SUM(CASE WHEN is_new_2026 = 0 THEN 1 ELSE 0 END) AS old_n,
               ROUND(AVG(CASE WHEN is_new_2026 = 1 THEN price_median END), 2) AS new_median,
               ROUND(AVG(CASE WHEN is_new_2026 = 0 THEN price_median END), 2) AS old_median
        FROM products
        WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
        GROUP BY brand_name
        HAVING new_n >= 3 AND old_n >= 3
        ORDER BY (new_median / old_median - 1) DESC
    """)
    new_old["change_pct"] = ((new_old.new_median / new_old.old_median - 1) * 100).round(1)
    new_old = new_old[["brand_name", "new_n", "new_median", "old_n", "old_median", "change_pct"]]
    new_old.columns = ["品牌", "2026 新品数", "新品中位价", "老品数", "老品中位价", "价格变化"]
    add_table_sheet(
        wb, "新品价格", "2026 新品 vs 老品价格",
        "非套装单品中位价；是新品组合的价格变化，不是同款涨价。",
        new_old, {1: '#,##0', 2: '$#,##0.00', 3: '#,##0', 4: '$#,##0.00', 5: '+0.0"%";-0.0"%"'},
        [18, 11, 12, 9, 12, 11],
    )

    width = query("""
        SELECT brand_name, title, category, variant_count, price_median AS price
        FROM products
        WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
        ORDER BY variant_count DESC LIMIT 15
    """)
    width.columns = ["品牌", "商品", "品类", "变体数", "价格"]
    add_table_sheet(
        wb, "色号宽度", "变体宽度 Top 15",
        "底妆是色号竞争主战场；ColourPop 每个色号是独立商品，结构与其他品牌不同。",
        width, {3: '#,##0', 4: '$#,##0.00'}, [16, 50, 14, 9, 10],
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)
    print("written:", OUT)
    print("sheets:", wb.sheetnames)


if __name__ == "__main__":
    main()

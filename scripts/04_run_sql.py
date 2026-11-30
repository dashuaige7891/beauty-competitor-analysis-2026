#!/usr/bin/env python3
"""执行 sql/analysis.sql 中的查询，导出 Markdown 结果。"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
SQL_PATH = BASE / "sql" / "analysis.sql"
DB_PATH = BASE / "data" / "catalog.db"
OUT_PATH = BASE / "report" / "sql_results.md"
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

PATTERN = re.compile(r"^-- === (\d{2} .+?) ===$", re.M)


def main():
    if not DB_PATH.exists():
        raise SystemExit(
            "未找到 data/catalog.db，请先运行 scripts/02_build_db.py 生成分析库。"
        )
    text = SQL_PATH.read_text(encoding="utf-8")
    matches = list(PATTERN.finditer(text))
    if not matches:
        raise SystemExit("没有找到 -- === 查询标题 === 标记")

    conn = sqlite3.connect(DB_PATH)
    sections = [
        "# SQL 执行结果",
        "",
        "> 数据：10 个美国美妆品牌 Shopify 公开商品目录快照（2026-11-27）。",
        "> 价格单位：美元；价格定位与新品对比默认只统计非套装单品。",
        "",
    ]

    for i, match in enumerate(matches):
        title = match.group(1)
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        query = text[start:end].strip()
        df = pd.read_sql_query(query, conn)
        sections.append(f"## {title}")
        sections.append("")
        sections.append(f"返回 {len(df)} 行。")
        sections.append("")
        sections.append(df.to_markdown(index=False, floatfmt=".2f"))
        sections.append("")
        print(f"[{title}] {len(df)} 行")

    conn.close()
    OUT_PATH.write_text("\n".join(sections), encoding="utf-8")
    print(f"\n已写入 {OUT_PATH}")


if __name__ == "__main__":
    main()

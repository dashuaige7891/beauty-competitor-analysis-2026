#!/usr/bin/env python3
"""把抓取到的 Shopify 商品 JSON 清洗成 SQLite 分析库。

口径：
- 价格统一为美元（抓取时 country=US）
- 商品级价格取有效变体价格的中位数
- 排除赠品/小样/礼品卡；美妆分析排除 merch
- 套装单独标记，价格定位用非套装单品做同口径比较
"""
import json
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from brands import BRANDS

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
DB_PATH = BASE / "data" / "catalog.db"
PROCESSED.mkdir(parents=True, exist_ok=True)

BRAND_META = {b["key"]: b for b in BRANDS}

SET_RE = re.compile(r"\b(set|sets|kit|kits|bundle|bundles|duo|duos|trio|trios|vault|coffret|advent|mystery\s*box)\b", re.I)
SET_FALSE_RE = re.compile(r"set\s*it\s*up", re.I)
GIFT_RE = re.compile(r"(gwp|free\s*sample|sample|tester|gift\s*with\s*purchase)", re.I)
SERVICE_RE = re.compile(r"(gift\s*card|e-?gift|engraving|gift\s*wrap|shipping\s*protection|donation|gift\s*for\s*good|test\s*product|do\s*not\s*buy)", re.I)
MERCH_RE = re.compile(r"\b(merch|tote|bag|pouch|apparel|tee|t-shirt|shirt|hat|cap|keychain|sticker|mirror|hoodie|sweatpants|sweatshirt|crewneck|socks|claw\s*clip|necklace|headband|glasses|candle|travel\s*case|tin)\b", re.I)

CATEGORY_RULES = [
    ("Cheeks", r"(cheek|blush|bronz|highlight|luminiz|contour)"),
    ("Lips", r"(lip|lippie|lipstick|lipgloss|lip\s*gloss|lip\s*oil|lip\s*balm|plumper|balm)"),
    ("Face", r"(face|facial|foundation|concealer|powder|primer|setting\s*spray|skin\s*tint|tinted|bb\s*cream|cc\s*cream|multistick|wet\s*stick|complexion)"),
    ("Eyes", r"(eye|mascara|shadow|brow|eyeliner|liner|lash|kohl|palette)"),
    ("Skincare", r"(skincare|skin|serum|moistur|cleans|toner|mask|exfoliat|sunscreen|spf|retinol|cream|essence|peel|acne|hydrat|treatment)"),
    ("Fragrance", r"(fragrance|perfume|parfum|eau\s*de|cologne|mist)"),
    ("Body", r"(body|lotion|hand|wash|scrub|butter)"),
    ("Hair", r"(hair|shampoo|conditioner)"),
    ("Nails", r"(nail|polish)"),
    ("Tools & Brushes", r"(brush|brushes|tool|sponge|applicator|curler|comb|sharpener)"),
]


def classify(title: str, product_type: str, tags: str):
    head = f"{title} {product_type}".lower()
    tail = (tags or "").lower()
    if SERVICE_RE.search(head):
        return "Service", 0
    if GIFT_RE.search(head):
        return "Gift/Sample", 0
    if MERCH_RE.search(head):
        return "Merch", 0
    if SET_RE.search(head) and not SET_FALSE_RE.search(title):
        return "Sets & Kits", 1
    # 先用标题/商品类型判断，避免标签里的 collection/category 干扰
    for name, pattern in CATEGORY_RULES:
        if re.search(pattern, head, re.I):
            return name, 1
    # 标题和类型都没有线索时，再用标签兜底
    for name, pattern in CATEGORY_RULES:
        if re.search(pattern, tail, re.I):
            return name, 1
    return "Other", 1


def price_band(price: float) -> str:
    if pd.isna(price):
        return "Unknown"
    if price < 10:
        return "<$10"
    if price < 20:
        return "$10-20"
    if price < 30:
        return "$20-30"
    if price < 50:
        return "$30-50"
    if price < 100:
        return "$50-100"
    return "$100+"


def price_ending(price: float) -> str:
    if pd.isna(price):
        return "Unknown"
    cents = int(round(price * 100)) % 100
    mapping = {0: ".00", 99: ".99", 95: ".95", 90: ".90", 50: ".50"}
    return mapping.get(cents, "Other")


def main():
    files = [f for f in sorted(RAW.glob("*.json")) if f.name != "scrape_log.json"]
    if not files:
        raise SystemExit(
            f"未找到原始 JSON：{RAW}\n"
            "请先运行 scripts/01_scrape_catalog.py 抓取数据，"
            "或从完整数据目录复制 data/raw/*.json 后再运行本脚本。"
        )
    if DB_PATH.exists():
        DB_PATH.unlink()

    product_rows, variant_rows = [], []
    for file in files:
        data = json.loads(file.read_text(encoding="utf-8"))
        brand_key = data["brand_key"]
        brand_name = data["brand"]

        for p in data["products"]:
            tags = p.get("tags") or []
            if isinstance(tags, str):
                tags = [t.strip() for t in tags.split(",") if t.strip()]
            tag_text = ", ".join(tags)
            title = (p.get("title") or "").strip()
            ptype = (p.get("product_type") or "").strip()
            category, is_beauty = classify(title, ptype, tag_text)

            variants = p.get("variants") or []
            prices, comps = [], []
            sold_out = 0
            max_discount = 0.0
            has_discount = 0
            for v in variants:
                try:
                    price = float(v.get("price"))
                except (TypeError, ValueError):
                    price = np.nan
                try:
                    comp = float(v.get("compare_at_price"))
                except (TypeError, ValueError):
                    comp = np.nan
                available = bool(v.get("available"))
                if not available:
                    sold_out += 1

                discount = np.nan
                if pd.notna(price) and price > 0 and pd.notna(comp) and comp > price:
                    discount = 1 - price / comp
                    max_discount = max(max_discount, discount)
                    has_discount = 1
                if pd.notna(price) and price > 0:
                    prices.append(price)
                if pd.notna(comp) and comp > 0:
                    comps.append(comp)

                variant_rows.append({
                    "variant_id": str(v.get("id")),
                    "product_id": str(p.get("id")),
                    "product_key": f"{brand_key}-{p.get('id')}",
                    "brand_key": brand_key,
                    "brand_name": brand_name,
                    "product_title": title,
                    "variant_title": v.get("title") or "",
                    "sku": v.get("sku") or "",
                    "price": price,
                    "compare_at_price": comp,
                    "discount_pct": discount,
                    "has_discount": 1 if pd.notna(discount) else 0,
                    "available": 1 if available else 0,
                    "option1": v.get("option1") or "",
                    "option2": v.get("option2") or "",
                    "option3": v.get("option3") or "",
                    "category": category,
                    "is_set": 1 if category == "Sets & Kits" else 0,
                    "price_band": price_band(price),
                    "price_ending": price_ending(price),
                })

            price_median = float(np.median(prices)) if prices else np.nan
            is_gift = 1 if category in ("Gift/Sample", "Service") else 0
            if prices and max(prices) <= 0:
                is_gift = 1
            published = pd.to_datetime(p.get("published_at"), utc=True, errors="coerce")
            product_rows.append({
                "product_key": f"{brand_key}-{p.get('id')}",
                "product_id": str(p.get("id")),
                "brand_key": brand_key,
                "brand_name": brand_name,
                "title": title,
                "handle": p.get("handle") or "",
                "product_type": ptype,
                "tags": tag_text,
                "vendor": p.get("vendor") or "",
                "category": category,
                "is_beauty": is_beauty,
                "is_gift": is_gift,
                "is_set": 1 if category == "Sets & Kits" else 0,
                "published_at": published,
                "published_date": published.date() if pd.notna(published) else None,
                "published_year": int(published.year) if pd.notna(published) else None,
                "published_month": published.strftime("%Y-%m") if pd.notna(published) else None,
                "is_new_2026": 1 if pd.notna(published) and published.year == 2026 else 0,
                "variant_count": len(variants),
                "valid_variant_count": len(prices),
                "price_min": min(prices) if prices else np.nan,
                "price_max": max(prices) if prices else np.nan,
                "price_median": price_median,
                "compare_at_median": float(np.median(comps)) if comps else np.nan,
                "has_discount": has_discount,
                "max_discount_pct": max_discount if has_discount else 0.0,
                "sold_out_variants": sold_out,
                "sold_out_rate": sold_out / len(variants) if variants else np.nan,
                "available": 1 if any(v.get("available") for v in variants) else 0,
                "title_len": len(title),
                "tag_count": len(tags),
                "image_count": p.get("image_count", 0),
                "price_band": price_band(price_median),
                "price_ending": price_ending(price_median),
            })

    products = pd.DataFrame(product_rows)
    variants = pd.DataFrame(variant_rows)

    # 只保留有有效价格的商品进入分析主表
    products["published_at"] = pd.to_datetime(products["published_at"], utc=True, errors="coerce")
    products = products.drop_duplicates("product_key")

    # 品牌汇总：价格定位用非套装单品
    beauty = products[(products.is_beauty == 1) & (products.is_gift == 0) & (products.price_median > 0)]
    singles = beauty[beauty.is_set == 0]
    brand_rows = []
    for key, g in beauty.groupby("brand_key"):
        sg = singles[singles.brand_key == key]
        prices = sg.price_median.dropna()
        discounted = sg[sg.has_discount == 1]
        brand_rows.append({
            "brand_key": key,
            "brand_name": g.brand_name.iloc[0],
            "products": len(g),
            "single_products": len(sg),
            "variants": int(g.variant_count.sum()),
            "median_price": round(float(prices.median()), 2) if len(prices) else np.nan,
            "p25_price": round(float(prices.quantile(0.25)), 2) if len(prices) else np.nan,
            "p75_price": round(float(prices.quantile(0.75)), 2) if len(prices) else np.nan,
            "discount_product_share": round(float(sg.has_discount.mean()), 4) if len(sg) else np.nan,
            "median_discount_pct": round(float(discounted.max_discount_pct.median()), 4) if len(discounted) else 0.0,
            "sold_out_variant_share": round(float(g.sold_out_variants.sum() / g.variant_count.sum()), 4) if g.variant_count.sum() else np.nan,
            "new_2026_share": round(float(g.is_new_2026.mean()), 4) if len(g) else np.nan,
            "set_share": round(float(g.is_set.mean()), 4) if len(g) else np.nan,
            "avg_variants": round(float(g.variant_count.mean()), 2) if len(g) else np.nan,
        })
    brands = pd.DataFrame(brand_rows).sort_values("median_price", ascending=False)
    brands["price_rank"] = range(1, len(brands) + 1)

    # 月度上新（2026 年，按品牌）
    new2026 = beauty[beauty.is_new_2026 == 1]
    brand_month = (
        new2026.groupby(["published_month", "brand_key"])
        .size().reset_index(name="new_products")
        .sort_values(["published_month", "brand_key"])
    )

    # 品类汇总
    category_summary = (
        beauty.groupby("category")
        .agg(products=("product_key", "count"), median_price=("price_median", "median"),
             discount_share=("has_discount", "mean"), new_2026_share=("is_new_2026", "mean"),
             sold_out_rate=("sold_out_rate", "mean"))
        .reset_index()
    )
    category_summary["median_price"] = category_summary["median_price"].round(2)
    for c in ["discount_share", "new_2026_share", "sold_out_rate"]:
        category_summary[c] = category_summary[c].round(4)
    category_summary = category_summary.sort_values("products", ascending=False)

    # 价格带汇总（单品）
    band_order = ["<$10", "$10-20", "$20-30", "$30-50", "$50-100", "$100+"]
    price_bands = (
        singles.groupby(["brand_key", "price_band"]).size().reset_index(name="products")
    )
    price_bands["price_band"] = pd.Categorical(price_bands["price_band"], categories=band_order, ordered=True)
    price_bands = price_bands.sort_values(["brand_key", "price_band"])

    # 价格尾数（单品）
    endings = singles.groupby("price_ending").size().reset_index(name="products").sort_values("products", ascending=False)

    with sqlite3.connect(DB_PATH) as conn:
        products.to_sql("products", conn, index=False, if_exists="replace")
        variants.to_sql("variants", conn, index=False, if_exists="replace")
        brands.to_sql("brand_summary", conn, index=False, if_exists="replace")
        brand_month.to_sql("brand_month", conn, index=False, if_exists="replace")
        category_summary.to_sql("category_summary", conn, index=False, if_exists="replace")
        price_bands.to_sql("price_bands", conn, index=False, if_exists="replace")
        endings.to_sql("price_endings", conn, index=False, if_exists="replace")
        conn.execute("CREATE INDEX idx_products_brand ON products(brand_key)")
        conn.execute("CREATE INDEX idx_variants_brand ON variants(brand_key)")

    products.to_csv(PROCESSED / "products.csv", index=False, encoding="utf-8-sig")
    variants.to_csv(PROCESSED / "variants.csv", index=False, encoding="utf-8-sig")
    brands.to_csv(PROCESSED / "brand_summary.csv", index=False, encoding="utf-8-sig")

    print(f"商品 {len(products)} 个（美妆 {len(beauty)}，单品 {len(singles)}）")
    print(f"变体 {len(variants)} 个")
    print(f"数据库: {DB_PATH}")
    print("\n品牌价格定位（非套装单品中位价）:")
    print(brands[["brand_name", "products", "single_products", "median_price", "p25_price", "p75_price"]].to_string(index=False))
    print("\n品类分布:")
    print(category_summary.to_string(index=False))


if __name__ == "__main__":
    main()

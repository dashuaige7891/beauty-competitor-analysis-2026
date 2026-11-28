#!/usr/bin/env python3
"""抓取 Shopify 店铺公开商品目录（products.json）。

只读取公开商品字段，不涉及订单、客户、支付信息。
默认限速 1.2 秒/请求，带重试和本地缓存。
"""
import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from curl_cffi import requests

from brands import BRANDS

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

KEEP_FIELDS = [
    "id", "title", "handle", "product_type", "tags", "vendor",
    "published_at", "created_at", "updated_at", "options",
]


def check_robots(base: str) -> bool:
    """如果 robots.txt 明确禁止 /products.json，则跳过该品牌。"""
    try:
        r = requests.get(base + "/robots.txt", impersonate="chrome", timeout=20)
        if r.status_code != 200:
            return True
        agent = None
        for raw in r.text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.lower().startswith("user-agent:"):
                agent = line.split(":", 1)[1].strip()
            elif line.lower().startswith("disallow:") and agent in ("*", None):
                path = line.split(":", 1)[1].strip()
                if path in ("/products.json", "/products.json/"):
                    return False
        return True
    except Exception as exc:
        print(f"  robots.txt 检查失败，按允许处理: {exc}")
        return True


def fetch_page(base: str, page: int, retries: int = 4, timeout: int = 30):
    # country=US 强制 Shopify Markets 返回美元价格，避免按 IP 返回人民币/其他币种
    url = f"{base}/products.json?limit=250&page={page}&country=US"
    last = None
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, impersonate="chrome", timeout=timeout)
            if r.status_code == 200:
                return r.json().get("products", [])
            last = f"HTTP {r.status_code}"
        except Exception as exc:
            last = repr(exc)[:160]
        wait = 2 ** attempt
        print(f"  page {page} 第 {attempt} 次失败（{last}），{wait}s 后重试")
        time.sleep(wait)
    raise RuntimeError(f"{url} 抓取失败: {last}")


def slim(product: dict) -> dict:
    out = {k: product.get(k) for k in KEEP_FIELDS}
    out["variants"] = [
        {
            "id": v.get("id"),
            "title": v.get("title"),
            "sku": v.get("sku"),
            "price": v.get("price"),
            "compare_at_price": v.get("compare_at_price"),
            "available": v.get("available"),
            "option1": v.get("option1"),
            "option2": v.get("option2"),
            "option3": v.get("option3"),
        }
        for v in product.get("variants", [])
    ]
    out["image_count"] = len(product.get("images", []) or [])
    return out


def scrape(brand: dict, delay: float, refresh: bool) -> dict:
    key = brand["key"]
    out_file = RAW / f"{key}.json"
    if out_file.exists() and not refresh:
        data = json.loads(out_file.read_text(encoding="utf-8"))
        print(f"[skip] {brand['name']}: 已有 {len(data['products'])} 个商品（--refresh 可重抓）")
        return {"brand": key, "status": "cached", "products": len(data["products"])}

    if not check_robots(brand["base"]):
        print(f"[skip] {brand['name']}: robots.txt 禁止 /products.json")
        return {"brand": key, "status": "robots_disallow", "products": 0}

    print(f"[fetch] {brand['name']} {brand['base']}")
    products, page = [], 1
    while page <= 40:
        batch = fetch_page(brand["base"], page)
        products.extend(batch)
        print(f"  page {page}: +{len(batch)}，累计 {len(products)}")
        if len(batch) < 250:
            break
        page += 1
        time.sleep(delay)

    payload = {
        "brand": brand["name"],
        "brand_key": key,
        "base_url": brand["base"],
        "scraped_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": "Shopify public /products.json",
        "country": "US",
        "currency": "USD",
        "product_count": len(products),
        "products": [slim(p) for p in products],
    }
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[done] {brand['name']}: {len(products)} 个商品 -> {out_file.name}")
    return {"brand": key, "status": "ok", "products": len(products)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--brands", nargs="*", help="只抓指定品牌 key")
    parser.add_argument("--delay", type=float, default=1.2, help="翻页间隔秒数")
    parser.add_argument("--refresh", action="store_true", help="忽略缓存重新抓取")
    args = parser.parse_args()

    selected = [b for b in BRANDS if not args.brands or b["key"] in args.brands]
    log = []
    for brand in selected:
        try:
            log.append(scrape(brand, args.delay, args.refresh))
        except Exception as exc:
            print(f"[error] {brand['name']}: {exc}")
            log.append({"brand": brand["key"], "status": "error", "error": str(exc)})

    log_file = RAW / "scrape_log.json"
    log_file.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
    total = sum(x.get("products", 0) for x in log)
    print(f"\n完成 {len(log)} 个品牌，共 {total} 个商品。日志: {log_file}")


if __name__ == "__main__":
    main()

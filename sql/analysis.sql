-- ============================================================
-- 2026 美国美妆电商竞品定价与选品分析
-- 数据：10 个品牌 Shopify 公开商品目录快照（2026-11-27）
-- 口径：
--   1) 价格统一为美元；商品价格取有效变体价格中位数
--   2) is_beauty=1 AND is_gift=0 AND price_median>0 为美妆有效商品
--   3) 价格定位、价格带、尾数、新品对比默认只看非套装单品（is_set=0）
--   4) 划线价不等于真实成交折扣，仅代表商品页价格呈现
-- ============================================================

-- === 01 品牌总览 ===
SELECT
    brand_name,
    products,
    single_products,
    variants,
    median_price,
    p25_price,
    p75_price,
    ROUND(discount_product_share * 100, 1) AS compare_at_pct,
    ROUND(sold_out_variant_share * 100, 1) AS sold_out_pct,
    ROUND(new_2026_share * 100, 1) AS new_2026_pct,
    ROUND(set_share * 100, 1) AS set_pct
FROM brand_summary
ORDER BY median_price DESC;

-- === 02 品牌价格定位与价格带宽度 ===
SELECT
    brand_name,
    median_price,
    p25_price,
    p75_price,
    ROUND(p75_price - p25_price, 2) AS iqr,
    price_rank,
    ROUND(p75_price / NULLIF(median_price, 0), 2) AS upper_ratio
FROM brand_summary
ORDER BY price_rank;

-- === 03 价格带分布（非套装单品） ===
SELECT
    brand_name,
    COUNT(*) AS single_products,
    SUM(CASE WHEN price_band = '<$10' THEN 1 ELSE 0 END) AS under_10,
    SUM(CASE WHEN price_band = '$10-20' THEN 1 ELSE 0 END) AS band_10_20,
    SUM(CASE WHEN price_band = '$20-30' THEN 1 ELSE 0 END) AS band_20_30,
    SUM(CASE WHEN price_band = '$30-50' THEN 1 ELSE 0 END) AS band_30_50,
    SUM(CASE WHEN price_band = '$50-100' THEN 1 ELSE 0 END) AS band_50_100,
    SUM(CASE WHEN price_band = '$100+' THEN 1 ELSE 0 END) AS over_100,
    ROUND(SUM(CASE WHEN price_median < 20 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS under_20_pct
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
GROUP BY brand_name
ORDER BY under_20_pct DESC;

-- === 04 划线价呈现策略（非套装单品） ===
SELECT
    brand_name,
    COUNT(*) AS single_products,
    SUM(has_discount) AS with_compare_at,
    ROUND(AVG(has_discount) * 100, 1) AS compare_at_pct,
    ROUND(COALESCE(AVG(CASE WHEN has_discount = 1 THEN max_discount_pct END), 0) * 100, 1) AS avg_depth_pct,
    ROUND(MAX(max_discount_pct) * 100, 1) AS max_depth_pct
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
GROUP BY brand_name
ORDER BY compare_at_pct DESC;

-- === 05 2026 年月度上新节奏 ===
SELECT
    published_month,
    COUNT(*) AS new_products,
    COUNT(DISTINCT brand_key) AS brands,
    ROUND(AVG(price_median), 2) AS avg_price
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_new_2026 = 1
GROUP BY published_month
ORDER BY published_month;

-- === 06 品牌品类结构 ===
SELECT
    brand_name,
    COUNT(*) AS products,
    SUM(CASE WHEN category = 'Lips' THEN 1 ELSE 0 END) AS lips,
    SUM(CASE WHEN category = 'Cheeks' THEN 1 ELSE 0 END) AS cheeks,
    SUM(CASE WHEN category = 'Eyes' THEN 1 ELSE 0 END) AS eyes,
    SUM(CASE WHEN category = 'Face' THEN 1 ELSE 0 END) AS face,
    SUM(CASE WHEN category = 'Skincare' THEN 1 ELSE 0 END) AS skincare,
    SUM(CASE WHEN category = 'Fragrance' THEN 1 ELSE 0 END) AS fragrance,
    SUM(CASE WHEN category = 'Sets & Kits' THEN 1 ELSE 0 END) AS sets_kits,
    ROUND(SUM(CASE WHEN category = 'Sets & Kits' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS set_pct
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
GROUP BY brand_name
ORDER BY set_pct DESC;

-- === 07 同品类跨品牌价格对比（非套装单品，样本>=3） ===
SELECT
    category,
    brand_name,
    COUNT(*) AS products,
    ROUND(AVG(price_median), 2) AS avg_price,
    MIN(price_median) AS min_price,
    MAX(price_median) AS max_price,
    ROUND(MAX(price_median) - MIN(price_median), 2) AS price_range
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
GROUP BY category, brand_name
HAVING COUNT(*) >= 3
ORDER BY category, avg_price DESC;

-- === 08 售罄率：品牌与新品/老品对比 ===
SELECT
    brand_name,
    SUM(variant_count) AS variants,
    SUM(sold_out_variants) AS sold_out_variants,
    ROUND(SUM(sold_out_variants) * 100.0 / SUM(variant_count), 1) AS sold_out_pct,
    ROUND(
        SUM(CASE WHEN is_new_2026 = 1 THEN sold_out_variants ELSE 0 END) * 100.0 /
        NULLIF(SUM(CASE WHEN is_new_2026 = 1 THEN variant_count ELSE 0 END), 0), 1
    ) AS new_sold_out_pct,
    ROUND(
        SUM(CASE WHEN is_new_2026 = 0 THEN sold_out_variants ELSE 0 END) * 100.0 /
        NULLIF(SUM(CASE WHEN is_new_2026 = 0 THEN variant_count ELSE 0 END), 0), 1
    ) AS old_sold_out_pct
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
GROUP BY brand_name
ORDER BY sold_out_pct DESC;

-- === 09 价格尾数分布（非套装单品） ===
SELECT
    price_ending,
    COUNT(*) AS products,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
GROUP BY price_ending
ORDER BY products DESC;

-- === 10 套装策略与客单提升 ===
SELECT
    brand_name,
    SUM(is_set) AS sets,
    COUNT(*) - SUM(is_set) AS singles,
    ROUND(AVG(CASE WHEN is_set = 1 THEN price_median END), 2) AS set_median,
    ROUND(AVG(CASE WHEN is_set = 0 THEN price_median END), 2) AS single_median,
    ROUND(
        (AVG(CASE WHEN is_set = 1 THEN price_median END) /
         NULLIF(AVG(CASE WHEN is_set = 0 THEN price_median END), 0) - 1) * 100, 1
    ) AS set_premium_pct
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
GROUP BY brand_name
ORDER BY set_premium_pct DESC;

-- === 11 变体宽度：平均色号数与宽 SKU ===
SELECT
    brand_name,
    COUNT(*) AS products,
    ROUND(AVG(variant_count), 2) AS avg_variants,
    MAX(variant_count) AS max_variants,
    SUM(CASE WHEN variant_count >= 10 THEN 1 ELSE 0 END) AS wide_products
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
GROUP BY brand_name
ORDER BY avg_variants DESC;

-- === 12 色号最宽的商品 Top 15 ===
SELECT
    brand_name,
    title,
    category,
    variant_count,
    ROUND(price_median, 2) AS price
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0
ORDER BY variant_count DESC, price DESC
LIMIT 15;

-- === 13 2026 新品 vs 老品价格（非套装单品） ===
SELECT
    brand_name,
    SUM(CASE WHEN is_new_2026 = 1 THEN 1 ELSE 0 END) AS new_products,
    ROUND(AVG(CASE WHEN is_new_2026 = 1 THEN price_median END), 2) AS new_median,
    SUM(CASE WHEN is_new_2026 = 0 THEN 1 ELSE 0 END) AS old_products,
    ROUND(AVG(CASE WHEN is_new_2026 = 0 THEN price_median END), 2) AS old_median,
    ROUND(
        (AVG(CASE WHEN is_new_2026 = 1 THEN price_median END) /
         NULLIF(AVG(CASE WHEN is_new_2026 = 0 THEN price_median END), 0) - 1) * 100, 1
    ) AS price_change_pct
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
GROUP BY brand_name
HAVING new_products >= 3 AND old_products >= 3
ORDER BY price_change_pct DESC;

-- === 14 划线价与售罄率的关系（非套装单品） ===
SELECT
    brand_name,
    ROUND(AVG(CASE WHEN has_discount = 1 THEN sold_out_rate END) * 100, 1) AS compare_at_sold_out_pct,
    ROUND(AVG(CASE WHEN has_discount = 0 THEN sold_out_rate END) * 100, 1) AS regular_sold_out_pct,
    SUM(CASE WHEN has_discount = 1 THEN 1 ELSE 0 END) AS compare_at_products
FROM products
WHERE is_beauty = 1 AND is_gift = 0 AND price_median > 0 AND is_set = 0
GROUP BY brand_name
ORDER BY compare_at_sold_out_pct DESC;

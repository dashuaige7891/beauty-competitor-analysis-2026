# SQL 执行结果

> 数据：10 个美国美妆品牌 Shopify 公开商品目录快照（2026-11-27）。
> 价格单位：美元；价格定位与新品对比默认只统计非套装单品。

## 01 品牌总览

返回 10 行。

| brand_name       |   products |   single_products |   variants |   median_price |   p25_price |   p75_price |   compare_at_pct |   sold_out_pct |   new_2026_pct |   set_pct |
|:-----------------|-----------:|------------------:|-----------:|---------------:|------------:|------------:|-----------------:|---------------:|---------------:|----------:|
| Pat McGrath Labs |        109 |                56 |        508 |          39.00 |       34.75 |       63.75 |            17.90 |          32.50 |          18.40 |     48.60 |
| Ilia             |         75 |                48 |        325 |          37.50 |       27.00 |       50.50 |             2.10 |           6.80 |          42.70 |     36.00 |
| Saie             |         64 |                35 |        236 |          29.00 |       24.00 |       32.00 |             5.70 |          21.20 |          26.60 |     45.30 |
| Glossier         |         74 |                56 |        266 |          26.00 |       20.00 |       34.25 |            12.50 |           2.30 |          21.60 |     24.30 |
| Summer Fridays   |        139 |                96 |        165 |          26.00 |       24.00 |       36.50 |             1.00 |          20.60 |          57.60 |     30.90 |
| Kosas            |         66 |                38 |        297 |          25.50 |       22.00 |       33.50 |             0.00 |          14.10 |          31.80 |     42.40 |
| Tower 28         |         57 |                32 |        222 |          20.00 |       17.50 |       28.00 |             6.30 |           9.50 |          35.10 |     43.90 |
| Kylie Cosmetics  |        204 |                78 |        637 |          17.50 |       14.70 |       23.60 |            78.20 |          20.40 |          30.90 |     61.80 |
| Rare Beauty      |        103 |                83 |        466 |          16.80 |       14.40 |       22.40 |           100.00 |          29.40 |          35.00 |     19.40 |
| ColourPop        |       1091 |               930 |       1091 |          10.00 |        9.00 |       14.00 |             1.30 |           6.20 |          32.50 |     14.80 |

## 02 品牌价格定位与价格带宽度

返回 10 行。

| brand_name       |   median_price |   p25_price |   p75_price |   iqr |   price_rank |   upper_ratio |
|:-----------------|---------------:|------------:|------------:|------:|-------------:|--------------:|
| Pat McGrath Labs |          39.00 |       34.75 |       63.75 | 29.00 |            1 |          1.63 |
| Ilia             |          37.50 |       27.00 |       50.50 | 23.50 |            2 |          1.35 |
| Saie             |          29.00 |       24.00 |       32.00 |  8.00 |            3 |          1.10 |
| Glossier         |          26.00 |       20.00 |       34.25 | 14.25 |            4 |          1.32 |
| Summer Fridays   |          26.00 |       24.00 |       36.50 | 12.50 |            5 |          1.40 |
| Kosas            |          25.50 |       22.00 |       33.50 | 11.50 |            6 |          1.31 |
| Tower 28         |          20.00 |       17.50 |       28.00 | 10.50 |            7 |          1.40 |
| Kylie Cosmetics  |          17.50 |       14.70 |       23.60 |  8.90 |            8 |          1.35 |
| Rare Beauty      |          16.80 |       14.40 |       22.40 |  8.00 |            9 |          1.33 |
| ColourPop        |          10.00 |        9.00 |       14.00 |  5.00 |           10 |          1.40 |

## 03 价格带分布（非套装单品）

返回 10 行。

| brand_name       |   single_products |   under_10 |   band_10_20 |   band_20_30 |   band_30_50 |   band_50_100 |   over_100 |   under_20_pct |
|:-----------------|------------------:|-----------:|-------------:|-------------:|-------------:|--------------:|-----------:|---------------:|
| ColourPop        |               930 |        320 |          520 |           51 |           27 |            12 |          0 |          90.30 |
| Kylie Cosmetics  |                78 |          6 |           45 |           19 |            2 |             5 |          1 |          65.40 |
| Rare Beauty      |                83 |          5 |           49 |           26 |            1 |             2 |          0 |          65.10 |
| Tower 28         |                32 |          0 |           11 |           16 |            4 |             1 |          0 |          34.40 |
| Saie             |                35 |          0 |            6 |           12 |           17 |             0 |          0 |          17.10 |
| Glossier         |                56 |          2 |            7 |           24 |           14 |             9 |          0 |          16.10 |
| Kosas            |                38 |          2 |            4 |           20 |           12 |             0 |          0 |          15.80 |
| Summer Fridays   |                96 |          1 |            6 |           51 |           29 |             9 |          0 |           7.30 |
| Pat McGrath Labs |                56 |          1 |            1 |            6 |           26 |            11 |         11 |           3.60 |
| Ilia             |                48 |          1 |            0 |           16 |           18 |             8 |          5 |           2.10 |

## 04 划线价呈现策略（非套装单品）

返回 10 行。

| brand_name       |   single_products |   with_compare_at |   compare_at_pct |   avg_depth_pct |   max_depth_pct |
|:-----------------|------------------:|------------------:|-----------------:|----------------:|----------------:|
| Rare Beauty      |                83 |                83 |           100.00 |           22.00 |           40.00 |
| Kylie Cosmetics  |                78 |                61 |            78.20 |           30.00 |           30.00 |
| Pat McGrath Labs |                56 |                10 |            17.90 |           28.40 |           40.30 |
| Glossier         |                56 |                 7 |            12.50 |           32.00 |           38.10 |
| Tower 28         |                32 |                 2 |             6.30 |           39.30 |           39.30 |
| Saie             |                35 |                 2 |             5.70 |           22.10 |           24.10 |
| Ilia             |                48 |                 1 |             2.10 |           20.00 |           20.00 |
| ColourPop        |               930 |                12 |             1.30 |           29.50 |           40.00 |
| Summer Fridays   |                96 |                 1 |             1.00 |           16.70 |           16.70 |
| Kosas            |                38 |                 0 |             0.00 |            0.00 |            0.00 |

## 05 2026 年月度上新节奏

返回 11 行。

| published_month   |   new_products |   brands |   avg_price |
|:------------------|---------------:|---------:|------------:|
| 2026-01           |             92 |        9 |       30.19 |
| 2026-02           |             11 |        6 |       37.62 |
| 2026-03           |             50 |        8 |       44.94 |
| 2026-04           |             34 |        5 |       40.60 |
| 2026-05           |             52 |        7 |       24.12 |
| 2026-06           |             55 |        7 |       32.52 |
| 2026-07           |             74 |        9 |       49.13 |
| 2026-08           |             37 |        7 |       45.43 |
| 2026-09           |            107 |        9 |       35.66 |
| 2026-10           |             57 |        7 |       41.56 |
| 2026-11           |             91 |        9 |       37.77 |

## 06 品牌品类结构

返回 10 行。

| brand_name       |   products |   lips |   cheeks |   eyes |   face |   skincare |   fragrance |   sets_kits |   set_pct |
|:-----------------|-----------:|-------:|---------:|-------:|-------:|-----------:|------------:|------------:|----------:|
| Kylie Cosmetics  |        204 |     18 |       12 |     14 |     12 |          2 |          13 |         126 |     61.80 |
| Pat McGrath Labs |        109 |     10 |       10 |     21 |     14 |          1 |           0 |          53 |     48.60 |
| Saie             |         64 |      5 |       10 |      4 |      9 |          0 |           0 |          29 |     45.30 |
| Tower 28         |         57 |      6 |        6 |      5 |      5 |          8 |           0 |          25 |     43.90 |
| Kosas            |         66 |      9 |        4 |      8 |      9 |          6 |           1 |          28 |     42.40 |
| Ilia             |         75 |      7 |        6 |     11 |     12 |          6 |           0 |          27 |     36.00 |
| Summer Fridays   |        139 |     43 |       13 |      4 |      2 |         25 |           8 |          43 |     30.90 |
| Glossier         |         74 |      9 |        4 |      5 |      3 |         15 |          12 |          18 |     24.30 |
| Rare Beauty      |        103 |     14 |       16 |     14 |     19 |          8 |           8 |          20 |     19.40 |
| ColourPop        |       1091 |    357 |      161 |    248 |    124 |          8 |           0 |         161 |     14.80 |

## 07 同品类跨品牌价格对比（非套装单品，样本>=3）

返回 57 行。

| category        | brand_name       |   products |   avg_price |   min_price |   max_price |   price_range |
|:----------------|:-----------------|-----------:|------------:|------------:|------------:|--------------:|
| Body            | Glossier         |          7 |       26.14 |        5.00 |       63.00 |         58.00 |
| Body            | ColourPop        |          4 |       11.00 |       10.00 |       14.00 |          4.00 |
| Cheeks          | Ilia             |          6 |       71.67 |       36.00 |      153.00 |        117.00 |
| Cheeks          | Pat McGrath Labs |         10 |       50.70 |       29.00 |      128.00 |         99.00 |
| Cheeks          | Kosas            |          4 |       32.25 |       28.00 |       38.00 |         10.00 |
| Cheeks          | Summer Fridays   |         13 |       30.15 |       26.00 |       32.00 |          6.00 |
| Cheeks          | Saie             |         10 |       28.00 |       18.00 |       44.00 |         26.00 |
| Cheeks          | Glossier         |          4 |       24.75 |       24.00 |       26.00 |          2.00 |
| Cheeks          | Kylie Cosmetics  |         12 |       22.73 |       15.40 |       68.00 |         52.60 |
| Cheeks          | Tower 28         |          6 |       20.33 |       18.00 |       22.00 |          4.00 |
| Cheeks          | Rare Beauty      |         16 |       18.99 |       12.80 |       24.00 |         11.20 |
| Cheeks          | ColourPop        |        161 |       11.39 |        6.00 |       42.00 |         36.00 |
| Eyes            | Pat McGrath Labs |         21 |       90.71 |       15.00 |      300.00 |        285.00 |
| Eyes            | Summer Fridays   |          4 |       41.00 |       24.00 |       50.00 |         26.00 |
| Eyes            | Ilia             |         11 |       32.55 |       23.00 |       62.00 |         39.00 |
| Eyes            | Kosas            |          8 |       25.00 |       17.00 |       34.00 |         17.00 |
| Eyes            | Saie             |          4 |       22.50 |       16.00 |       26.00 |         10.00 |
| Eyes            | Glossier         |          5 |       21.20 |       20.00 |       24.00 |          4.00 |
| Eyes            | Rare Beauty      |         14 |       17.59 |       11.20 |       24.00 |         12.80 |
| Eyes            | Tower 28         |          5 |       16.80 |       12.00 |       20.00 |          8.00 |
| Eyes            | Kylie Cosmetics  |         14 |       15.15 |        9.10 |       24.50 |         15.40 |
| Eyes            | ColourPop        |        248 |       13.39 |        3.00 |       77.00 |         74.00 |
| Face            | Ilia             |         12 |       52.08 |       32.00 |      140.00 |        108.00 |
| Face            | Pat McGrath Labs |         14 |       50.36 |       32.00 |       86.00 |         54.00 |
| Face            | Glossier         |          3 |       30.67 |       28.00 |       34.00 |          6.00 |
| Face            | Kosas            |          9 |       29.67 |       17.00 |       45.00 |         28.00 |
| Face            | Tower 28         |          5 |       29.00 |       24.00 |       36.00 |         12.00 |
| Face            | Saie             |          9 |       28.22 |       16.00 |       40.00 |         24.00 |
| Face            | Kylie Cosmetics  |         12 |       23.65 |       16.10 |       35.00 |         18.90 |
| Face            | Rare Beauty      |         19 |       18.88 |        4.00 |       30.40 |         26.40 |
| Face            | ColourPop        |        124 |       13.01 |        6.00 |       16.80 |         10.80 |
| Fragrance       | Glossier         |         12 |       53.17 |       25.00 |       88.00 |         63.00 |
| Fragrance       | Kylie Cosmetics  |         13 |       39.21 |       17.15 |       74.50 |         57.35 |
| Fragrance       | Summer Fridays   |          8 |       37.25 |       24.00 |       82.00 |         58.00 |
| Fragrance       | Rare Beauty      |          8 |       30.90 |       12.80 |       62.40 |         49.60 |
| Lips            | Pat McGrath Labs |         10 |       31.30 |        7.00 |       39.00 |         32.00 |
| Lips            | Ilia             |          7 |       30.86 |       26.00 |       53.00 |         27.00 |
| Lips            | Saie             |          5 |       28.60 |       20.00 |       38.00 |         18.00 |
| Lips            | Glossier         |          9 |       25.44 |       16.00 |       65.00 |         49.00 |
| Lips            | Summer Fridays   |         43 |       23.56 |       18.00 |       32.00 |         14.00 |
| Lips            | Kosas            |          9 |       18.56 |        5.00 |       26.00 |         21.00 |
| Lips            | Tower 28         |          6 |       16.17 |       15.00 |       18.00 |          3.00 |
| Lips            | Rare Beauty      |         14 |       16.00 |       12.00 |       20.00 |          8.00 |
| Lips            | Kylie Cosmetics  |         18 |       15.88 |       13.30 |       24.00 |         10.70 |
| Lips            | ColourPop        |        357 |       12.37 |        6.00 |       84.00 |         78.00 |
| Other           | ColourPop        |          8 |       53.25 |       10.00 |       74.00 |         64.00 |
| Skincare        | Ilia             |          6 |       69.33 |       26.00 |      129.00 |        103.00 |
| Skincare        | Summer Fridays   |         25 |       39.64 |        7.00 |       72.00 |         65.00 |
| Skincare        | Kosas            |          6 |       36.33 |       22.00 |       48.00 |         26.00 |
| Skincare        | Tower 28         |          8 |       30.25 |       12.00 |       68.00 |         56.00 |
| Skincare        | Glossier         |         15 |       30.07 |       18.00 |       63.00 |         45.00 |
| Skincare        | Rare Beauty      |          8 |       15.05 |        2.40 |       28.80 |         26.40 |
| Skincare        | ColourPop        |          8 |       13.63 |       10.00 |       18.00 |          8.00 |
| Tools & Brushes | Saie             |          4 |       30.50 |       28.00 |       32.00 |          4.00 |
| Tools & Brushes | Ilia             |          5 |       28.20 |        8.00 |       41.00 |         33.00 |
| Tools & Brushes | Rare Beauty      |          3 |        9.87 |        8.00 |       12.00 |          4.00 |
| Tools & Brushes | ColourPop        |         20 |        8.55 |        5.00 |       22.00 |         17.00 |

## 08 售罄率：品牌与新品/老品对比

返回 10 行。

| brand_name       |   variants |   sold_out_variants |   sold_out_pct |   new_sold_out_pct |   old_sold_out_pct |
|:-----------------|-----------:|--------------------:|---------------:|-------------------:|-------------------:|
| Pat McGrath Labs |        508 |                 165 |          32.50 |              38.80 |              31.50 |
| Rare Beauty      |        466 |                 137 |          29.40 |               5.10 |              35.90 |
| Saie             |        236 |                  50 |          21.20 |               7.00 |              24.40 |
| Summer Fridays   |        165 |                  34 |          20.60 |              11.50 |              30.80 |
| Kylie Cosmetics  |        637 |                 130 |          20.40 |               0.00 |              23.20 |
| Kosas            |        297 |                  42 |          14.10 |               2.90 |              15.60 |
| Tower 28         |        222 |                  21 |           9.50 |              11.90 |               8.60 |
| Ilia             |        325 |                  22 |           6.80 |               3.80 |               7.70 |
| ColourPop        |       1091 |                  68 |           6.20 |               4.80 |               6.90 |
| Glossier         |        266 |                   6 |           2.30 |               0.00 |               2.40 |

## 09 价格尾数分布（非套装单品）

返回 4 行。

| price_ending   |   products |   pct |
|:---------------|-----------:|------:|
| .00            |       1335 | 91.90 |
| Other          |        106 |  7.30 |
| .50            |         10 |  0.70 |
| .90            |          1 |  0.10 |

## 10 套装策略与客单提升

返回 10 行。

| brand_name       |   sets |   singles |   set_median |   single_median |   set_premium_pct |
|:-----------------|-------:|----------:|-------------:|----------------:|------------------:|
| Kylie Cosmetics  |    126 |        78 |        87.29 |           22.84 |            282.20 |
| ColourPop        |    161 |       930 |        36.63 |           12.83 |            185.50 |
| Tower 28         |     25 |        32 |        52.88 |           23.00 |            129.90 |
| Saie             |     29 |        35 |        65.97 |           28.77 |            129.30 |
| Kosas            |     28 |        38 |        49.58 |           26.71 |             85.60 |
| Summer Fridays   |     43 |        96 |        55.74 |           31.04 |             79.60 |
| Ilia             |     27 |        48 |        81.56 |           47.29 |             72.50 |
| Rare Beauty      |     20 |        83 |        32.00 |           18.58 |             72.20 |
| Pat McGrath Labs |     53 |        56 |        97.16 |           62.00 |             56.70 |
| Glossier         |     18 |        56 |        47.61 |           32.27 |             47.50 |

## 11 变体宽度：平均色号数与宽 SKU

返回 10 行。

| brand_name       |   products |   avg_variants |   max_variants |   wide_products |
|:-----------------|-----------:|---------------:|---------------:|----------------:|
| Pat McGrath Labs |        109 |           4.66 |             36 |              14 |
| Rare Beauty      |        103 |           4.52 |             48 |              12 |
| Kosas            |         66 |           4.50 |             38 |              11 |
| Ilia             |         75 |           4.33 |             42 |              10 |
| Tower 28         |         57 |           3.89 |             36 |               6 |
| Saie             |         64 |           3.69 |             36 |               7 |
| Glossier         |         74 |           3.59 |             32 |               7 |
| Kylie Cosmetics  |        204 |           3.12 |             40 |              13 |
| Summer Fridays   |        139 |           1.19 |             12 |               1 |
| ColourPop        |       1091 |           1.00 |              1 |               0 |

## 12 色号最宽的商品 Top 15

返回 15 行。

| brand_name       | title                                                  | category    |   variant_count |   price |
|:-----------------|:-------------------------------------------------------|:------------|----------------:|--------:|
| Rare Beauty      | True to Myself Natural Matte Longwear Foundation       | Face        |              48 |   30.40 |
| Rare Beauty      | Liquid Touch Weightless Foundation                     | Face        |              48 |   24.00 |
| Rare Beauty      | Liquid Touch Brightening Concealer                     | Face        |              48 |   14.40 |
| Ilia             | Skin Rewind Complexion Stick                           | Face        |              42 |   50.00 |
| Kylie Cosmetics  | Power Plush Longwear Foundation                        | Face        |              40 |   26.60 |
| Kylie Cosmetics  | Power Plush Longwear Concealer                         | Face        |              40 |   19.60 |
| Kosas            | Revealer Concealer                                     | Face        |              38 |   32.00 |
| Kylie Cosmetics  | Matte Lip Kit                                          | Sets & Kits |              38 |   24.50 |
| Kylie Cosmetics  | Matte Liquid Lipstick                                  | Lips        |              38 |   15.40 |
| Pat McGrath Labs | Skin Fetish: Sublime Perfection Foundation & Brush Duo | Sets & Kits |              36 |  112.00 |
| Pat McGrath Labs | Skin Fetish: Sublime Perfection Foundation             | Face        |              36 |   69.00 |
| Kosas            | Revealer Skin-Improving Foundation SPF 25              | Face        |              36 |   45.00 |
| Saie             | Glowy Super Skin Tint Foundation                       | Face        |              36 |   40.00 |
| Tower 28         | Swipe Serum Foundation                                 | Face        |              36 |   36.00 |
| Pat McGrath Labs | Skin Fetish: Sublime Perfection Concealer              | Face        |              36 |   34.00 |

## 13 2026 新品 vs 老品价格（非套装单品）

返回 9 行。

| brand_name       |   new_products |   new_median |   old_products |   old_median |   price_change_pct |
|:-----------------|---------------:|-------------:|---------------:|-------------:|-------------------:|
| Kylie Cosmetics  |             14 |        37.46 |             64 |        19.64 |              90.70 |
| Glossier         |              4 |        52.50 |             52 |        30.71 |              70.90 |
| Ilia             |             13 |        61.15 |             35 |        42.14 |              45.10 |
| ColourPop        |            263 |        14.81 |            667 |        12.05 |              22.90 |
| Rare Beauty      |             16 |        21.40 |             67 |        17.91 |              19.50 |
| Tower 28         |              5 |        24.00 |             27 |        22.81 |               5.20 |
| Summer Fridays   |             47 |        28.57 |             49 |        33.41 |             -14.50 |
| Saie             |              6 |        23.50 |             29 |        29.86 |             -21.30 |
| Pat McGrath Labs |              5 |        45.00 |             51 |        63.67 |             -29.30 |

## 14 划线价与售罄率的关系（非套装单品）

返回 10 行。

| brand_name       |   compare_at_sold_out_pct |   regular_sold_out_pct |   compare_at_products |
|:-----------------|--------------------------:|-----------------------:|----------------------:|
| Saie             |                     50.00 |                   9.20 |                     2 |
| Pat McGrath Labs |                     35.70 |                  33.90 |                    10 |
| ColourPop        |                     25.00 |                   5.90 |                    12 |
| Rare Beauty      |                     16.40 |                 nan    |                    83 |
| Kylie Cosmetics  |                     13.50 |                   0.20 |                    61 |
| Tower 28         |                      0.00 |                  16.10 |                     2 |
| Summer Fridays   |                      0.00 |                  19.20 |                     1 |
| Ilia             |                      0.00 |                   6.20 |                     1 |
| Glossier         |                      0.00 |                   3.10 |                     7 |
| Kosas            |                    nan    |                   5.80 |                     0 |

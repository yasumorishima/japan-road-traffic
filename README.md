# Japan Road Traffic Volume (daily archive)

**How many cars pass each point of Japan's main roads, hour by hour, kept every day before the government's open data deletes it.**

[![Kaggle dataset](https://img.shields.io/badge/Kaggle-dataset-20BEFF?logo=kaggle&logoColor=white)](https://www.kaggle.com/datasets/yasunorim/japan-road-traffic-volume)
[![Updated daily](https://img.shields.io/badge/updated-daily-2ea44f)](https://github.com/yasumorishima/japan-road-traffic/actions/workflows/collect.yml)
[![Data CC BY 4.0 compatible](https://img.shields.io/badge/data-CC%20BY%204.0%20compatible-lightgrey)](#source-and-terms)

<a href="https://yasumorishima.github.io/japan-road-traffic/"><img src="docs/figures/japan_3d.gif" alt="Turning 3D map of Japan through a workday: one upright bar per traffic counter, standing on the mountains and plains, almost flat at 3:00 and tall from the morning rush to the evening" width="640"></a>

*An average workday on Japan's four main islands. Each bar is a traffic counter on the road: the longer the bar, the more vehicles in that hour (under 90 and over 4,500 the length no longer changes); the paler the bar, the more of them are trucks and buses.*

**[▶ Turn the map yourself](https://yasumorishima.github.io/japan-road-traffic/)** (opens in the browser, nothing to install) · [more 3D maps on Kaggle](https://www.kaggle.com/code/yasunorim/japan-road-traffic-in-3d)

## In one minute

- **What**: about 2,000 counters on national highways and expressways count every passing vehicle. Japan's Ministry of Land, Infrastructure, Transport and Tourism (MLIT) publishes the counts, every hour for the whole country and every 5 minutes around Tokyo.
- **The problem**: the government site keeps them only for a short time (5-minute counts for about one month, hourly counts for about three months). After that they are gone.
- **What this does**: a small program here collects the new counts three times a day, every day, and keeps them for good. It also cleans them into tables and publishes them on Kaggle, where anyone can open them in the browser.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/how_it_works_dark.svg">
  <img src="docs/figures/how_it_works_light.svg" alt="Diagram: counters on the road, then the government API that deletes old values, then this repository that collects three times a day and keeps everything, then the Kaggle dataset; weather and police detector counts are kept here too">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/archive_vs_source_dark.svg">
  <img src="docs/figures/archive_vs_source_light.svg" alt="Timeline: the government API still holds only the last month of 5-minute counts and the last three months of hourly counts; this archive holds hourly counts since July 5, 2026 and 5-minute counts since September 5, 2026, growing every day">
</picture>

### Where to start

| you want to… | go to |
|---|---|
| just look at what Japan's traffic does | the [3D map](https://yasumorishima.github.io/japan-road-traffic/) you can turn, the pictures below, and the Kaggle notebooks [a first look](https://www.kaggle.com/code/yasunorim/japan-road-traffic-a-first-look), [Obon 2026](https://www.kaggle.com/code/yasunorim/japan-road-traffic-obon-2026) and [Japan's roads in 3D](https://www.kaggle.com/code/yasunorim/japan-road-traffic-in-3d) (interactive maps, nothing to install) |
| analyse the data yourself | the [Kaggle dataset](https://www.kaggle.com/datasets/yasunorim/japan-road-traffic-volume) (clean Parquet files, English columns, updated daily) |
| try predicting traffic | the notebook [a forecasting starter](https://www.kaggle.com/code/yasunorim/japan-road-traffic-a-forecasting-starter), with baselines to beat |
| use the raw files or the code | [Files](#files), [How it is collected](#how-it-is-collected) |

<details>
<summary><b>日本語の概要</b></summary>

国土交通省の交通量 API が公開している、全国の国道・高速道路にある約 2,000 か所の計数器の交通量（全国は 1 時間ごと、関東は 5 分ごと）を、毎日集めて保存しています。元のサイトでは 5 分値は約 1 か月、1 時間値は約 3 か月で消えてしまうため、ここに残したものが唯一の長い記録になります。

- 1 日 3 回、自動で取得して GitHub の Releases に保存します。
- 毎日、使いやすい表（英語の列名、祝日・曜日つき）にして [Kaggle](https://www.kaggle.com/datasets/yasunorim/japan-road-traffic-volume) に公開しています。
- アメダスの気象（雨・雪・気温）と、2017 年からの警察の一般道の感知器（約 3 万 8,600 地点）の交通量も保存しています（2026 年 10 月までの 118 か月分、364 億行）。
- 一番上の地図は、平日の一日の交通量を棒の長さで表したものです。[地図だけのページ](https://yasumorishima.github.io/japan-road-traffic/)では、指やマウスで回したり、時刻を変えたりできます。
- 下の図は、平日の一日の動き、お盆やシルバーウィークに交通が増えた地域、雨の日の交通を示しています。

</details>

### In detail

- **Nationwide, hourly**: permanent counters and AI counters on CCTV images, both directions, small and large vehicles (on 2026-10-05: 993 permanent and 981 CCTV counters on national highways; 76 permanent and 1 CCTV counter on expressways).
- **Kanto, every 5 minutes**: the same kinds of counters inside the box longitude 138.4–140.95, latitude 34.85–37.2 (Tokyo, Kanagawa, Saitama, Chiba, Ibaraki, Tochigi, Gunma, and the edges of neighbouring prefectures).
- **Police detectors on general roads, every 5 minutes, from 2017** (a separate source, JARTIC 断面交通量情報, about 38,600 points, 36.4 billion rows so far; location only to a 10 km mesh): see [below](#police-detector-counts-from-2017).

**Kaggle**: [Japan Road Traffic Volume (Hourly Archive)](https://www.kaggle.com/datasets/yasunorim/japan-road-traffic-volume) (Parquet, updated daily) · notebooks: [a first look](https://www.kaggle.com/code/yasunorim/japan-road-traffic-a-first-look), [a forecasting starter](https://www.kaggle.com/code/yasunorim/japan-road-traffic-a-forecasting-starter), [Obon 2026](https://www.kaggle.com/code/yasunorim/japan-road-traffic-obon-2026), [Japan's roads in 3D](https://www.kaggle.com/code/yasunorim/japan-road-traffic-in-3d)

The Kaggle files are ready to use: `vehicles` per row for both kinds of counter (empty for hours a counter flags as faulty), `weekday`, `is_holiday` (Japanese national holidays), and prefecture and municipality names in English as well as Japanese (`prefecture_en`; `municipality_en` in `counters.csv`, e.g. Yokohama-shi Tsurumi-ku).

## What the data shows

The map at the top is drawn by `notebooks/roads-3d/readme_gif.py` from the data up to 2026-12-22 and stays as it is. The figures below are drawn from the archive by `scripts/figures.py`, `scripts/cover.py`, `scripts/animate.py` and `scripts/rain.py`; the charts are redrawn every ten days and the animated maps every month. They drop rows the source flags as faulty or missing; the charts use permanent counters only.

<img src="docs/figures/map.jpg" alt="Map of Japan drawn by the traffic counters, one point of light per counter, brighter where more vehicles passed that day, with close-ups of the Tokyo area and of Osaka, Kyoto and Kobe">

**The road network draws itself.** Every counter on one day, as a point of light at its location: the national highway network appears by itself. On the right, the Tokyo area and the Osaka, Kyoto and Kobe area close up, on the same brightness scale; the boxes on the map of Japan show where they are.

<img src="docs/figures/day_japan.gif" alt="Animated map of Japan through a workday, hour by hour: one point of light per traffic counter, brightening from 6:00 and fading after 19:00" width="600">

**Japan wakes up and goes to sleep.** A workday as points of light, hour by hour (mean over workdays): the roads wake up around 6:00 and fade after 19:00; at 3:00 the brightest points are around Tokyo and Nagoya.

<img src="docs/figures/day_kanto.gif" alt="Animated map of the Tokyo area through a workday, every 15 minutes, from the five-minute counts">

**Tokyo, closer.** The same around Tokyo every 15 minutes, from the five-minute counts.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/day_shape_dark.png">
  <img src="docs/figures/day_shape_light.png" alt="Line chart of mean vehicles per hour: workdays with a morning and an evening peak, weekends and holidays flat from late morning to evening">
</picture>

**Rush hours only on workdays.** Workdays have a morning and an evening rush; weekends and holidays have no rush hours but stay busy all day.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/large_share_dark.png">
  <img src="docs/figures/large_share_light.png" alt="Line chart of the share of large vehicles by hour">
</picture>

**Trucks rule the night.** Large vehicles make up a much larger share of traffic at night.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/vs_usual_dark.png">
  <img src="docs/figures/vs_usual_light.png" alt="Line chart of nationwide traffic relative to the usual level for the same weekday, with holiday peaks labelled">
</picture>

**Holidays stand out.** Each day compared with the same weekday at the same counter: holiday periods rise well above the usual level.

<img src="docs/figures/busier_obon.gif" alt="Animated map of Japan during the Obon holidays 2026, every two hours: counters above their usual traffic glow orange, most of the country outside Tokyo">

**Obon: the regions get busier, Tokyo gets quieter.** The Obon holidays (August 2026), every two hours: each counter against its own usual for that hour and kind of day. Orange counters carry more than 10% above usual. From 8:00 to 20:00 on August 8–16, 56% of the counter-hours outside the Tokyo area (longitude 139.0–140.3, latitude 35.2–36.2) were orange, against 13% inside it: most of the country gets busier while traffic around Tokyo stays near its usual level (median ×0.98). The bright cluster on the east coast of Kyushu (around Nobeoka, Miyazaki) is not a holiday effect alone: traffic there jumped on July 29, before Obon. This is traffic volume, not congestion: the source has no speeds.

The Kaggle notebook [Obon 2026](https://www.kaggle.com/code/yasunorim/japan-road-traffic-obon-2026) draws this map from the dataset and goes further: on the Obon weekdays (August 12 to 14) the Tokyo area carried 13 to 16% fewer vehicles than a usual workday while the rest of Japan carried 6 to 11% more, a ranking of prefectures (Hokkaido, Yamagata and Iwate over 20% above usual; Tokyo and Chiba 8% below), and the trip out and back in the two directions of the road. Its map and daily chart are interactive: play the map hour by hour and hover over a counter or a day for its numbers.

<img src="docs/figures/busier_silver_week.gif" alt="Animated map of Japan during the September 2026 holidays, every two hours">

**Silver Week.** The same for the September 2026 holidays.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/rain_effect_dark.png">
  <img src="docs/figures/rain_effect_light.png" alt="Line chart: counters in the rain carry a few percent fewer vehicles than dry roads nearby at the same hour, by the amount of rain">
</picture>

**A little less traffic in the rain.** Traffic in the rain (`scripts/rain.py`, with the AMeDAS observations below): each permanent counter takes the rain of its nearest AMeDAS station within 10 km, and is compared first with its usual for that hour and kind of day, then with the dry counters within 200 km at the same hour, so that what the region does that hour cancels out. At the first drawing (2026-09-29 to 10-06, 5,918 counter-hours with 1 mm or more), counters in the rain carried about 2.5% fewer vehicles than dry roads nearby. The drop looks larger on weekends and holidays (about 4%, against 2% on workdays), but almost all of those rainy weekend hours fall on one Sunday (October 4), so that difference is not established yet. Compared with all dry roads in Japan instead of nearby ones the drop doubles, because the rainy region differs from the rest of the country in other ways that day. The chart is redrawn every ten days as the record grows.

<img src="docs/figures/rain_day.gif" alt="Animated map of the rainiest full day in the record, hour by hour: blue rain moves across Japan and the counters under it mostly show fewer vehicles than dry roads">

**Following the rain.** The rainiest full day in the record, hour by hour: blue is the rain at the stations, white a counter in the rain with fewer vehicles than dry roads that hour, orange one with more. The line below is the median of the counters in the rain against dry roads, each hour.

Land outlines: [Natural Earth](https://www.naturalearthdata.com/) (public domain).

## Why this exists

Japan's Ministry of Land, Infrastructure, Transport and Tourism (MLIT) opened this API in May 2025, but it is a rolling window. There is no long history to study weekday patterns, holidays (Golden Week, Obon, New Year), weather, or events. This repository collects every day so that history builds up.

## Files

Every day is stored as release assets in the release `raw-YYYYMM` (JST month):

| asset | contents |
|---|---|
| `loop_1h_road3_YYYYMMDD.csv.gz` | hourly, permanent counters, national highways (一般国道) |
| `cctv_1h_road3_YYYYMMDD.csv.gz` | hourly, AI counters on CCTV images, national highways |
| `loop_1h_road1_…` / `cctv_1h_road1_…` | hourly, expressways (高速自動車国道) with MLIT counters |
| `loop_5m_road3_…` / `cctv_5m_road3_…` / `loop_5m_road1_…` | 5-minute, Kanto box (there are no CCTV counters on expressways in this box, so there is no `cctv_5m_road1`) |

Columns are the source's own names (Japanese), plus longitude and latitude. Each layer has its own field names
(`scripts/fetch.py` holds the three lists); all of them start with:

| column | meaning |
|---|---|
| 時間コード | start of the interval, JST, `YYYYMMDDhhmm` (code 0905 is 09:05–09:09 in the API specification) |
| 常時観測点コード | counter ID |
| 道路種別 | 1 = expressway, 3 = national highway |
| 地方整備局等番号 | regional bureau (81 Hokkaido … 90 Okinawa) |
| 開発建設部／都道府県コード | sub-region (Hokkaido and Chubu only) |
| 経度 / 緯度 | counter location (WGS84), last two columns |

- **Permanent counters (`loop_*`)**: 上り・小型交通量 / 上り・大型交通量 / 上り・車種判別不能交通量 (vehicles in the interval, "up" direction: small / large / unclassified) and the flags 上り・停電 / 上り・ループ異常 / 上り・超音波異常 / 上り・欠測 (1 = power failure / loop fault / ultrasonic fault / missing); the same for 下り ("down").
- **CCTV, hourly (`cctv_1h_*`)**: 上り・自動車交通量 (all vehicles), 上り・小型交通量, 上り・大型交通量, 上り・小型大型判別不能交通量, and 上り・5分欠測処理フラグ (API specification: 1 = "5-minute processing", 2 = "1 hour"; 0 also occurs and is not defined there); the same for 下り.
- **CCTV, 5-minute (`cctv_5m_*`)**: the same counts with the suffix （集計値）, plus camera status fields (カメラプリセット位置, 気象影響による映像不良, 照度不足, 突発事象（交通事故等）, サーバの稼働, カメラの映像受信, 映像のデコード処理, デコード映像から映像解析機能への取込加工処理の失敗, 映像解析機能のフリーズ, その他エラー: 0 = normal, 1 = abnormal, blank = could not be judged).

CCTV counts are often blank. In the September 2026 five-minute data 28% of CCTV rows have no counts (the specification blanks them when the camera is off its preset position, 19% of rows, but 9% are blank with the camera at its preset); in the July 2026 hourly data 39% are blank, and where filled the total differs from small + large + unclassified in 1.4% of rows. Permanent-counter rows are almost always filled.

Files collected before 2026-10-06 (commit `906b6d6`) used the permanent-counter field names for the CCTV layers and lost their counts. Those files were deleted and the CCTV days are being fetched again while the source still holds them (from 2026-07-05 hourly and 2026-09-05 five-minute).

`data/counters.csv` lists every counter (ID and sensor) seen in the API or in the archive, with its location, the prefecture, municipality and town at that point from the GSI reverse geocoder (出典：国土地理院), and `last_seen`, the latest day it reported. A counter that stops reporting keeps its row. The API gives no road or place names. Two counters got no municipality from the geocoder.

### Weather (AMeDAS)

To study traffic against rain, snow and temperature, hourly observations of every JMA AMeDAS station are kept as well, in the release `amedas-YYYYMM`: `amedas_YYYYMMDD.csv.gz` (the 24 hourly maps from 01:00 of that day to 00:00 of the next, one row per station and hour) and `amedas_stations_YYYYMM.csv.gz` (station ID, type, latitude and longitude in degrees, altitude, and the names in Japanese, kana and English, as listed that month). The JMA site serves these maps for only about 9 days, so the record starts on 2026-09-29 (that day lacks 02:00 to 08:00, already gone when collection started).

| column | meaning |
|---|---|
| `obs_time_jst` | observation time, JST, `YYYYMMDDhhmm` |
| `hour_start_jst` | `obs_time_jst` minus one hour: the hour that hourly amounts cover, matching `時間コード` / `time_jst` of the traffic files |
| `station_id` | AMeDAS station number (joins the station table) |
| `temp_c`, `humidity_pct`, `wind_ms`, `wind_dir16` (16-point compass direction as coded by the JMA site; 0 when the wind is calm), `pressure_hpa`, `sea_level_pressure_hpa`, `visibility_m`, `weather_code`, `snow_depth_cm` | readings at the observation time |
| `precip_10m_mm`, `precip_1h_mm`, `precip_3h_mm`, `precip_24h_mm`, `sun_10m_min`, `sun_1h_h`, `snow_1h_cm` … `snow_24h_cm` | amounts over the period ending at the observation time |
| `<column>_aqc` | JMA quality flag of the value; 0 is normal |

Each station measures only some elements: an element it does not measure is blank, except the snowfall amounts (`snow_1h_cm` …), which the source fills with 0 and a blank flag at stations without a snow gauge, so read them only where the flag is 0 (stations with a gauge carried flag 6 in early October, outside the snow season).

### Road Traffic Census 2021

`data/census_2021_counters.csv` ties 365 permanent counters on national highways to their section of the 2021 Road Traffic Census
(全国道路・街路交通情勢調査, MLIT): census section number, route (Japanese, and English such as National Route 5), lanes, speed limit,
and the 2021 autumn weekday travel speeds per direction at rush hours (7-9h or 17-19h, whichever is congested) and off-peak (9-17h).
Neither source links the two: the census has no coordinates and the API has no route names, so the tie is inferred
(`scripts/census/`). Each counter is paired one to one with a census section that the road manager observes with a permanent counter,
within 3 km of the census observation address (pairs whose address the GSI address search places only at the prefecture or municipality are left out), by the closest 24-hour volume (the counter's September 2026 weekday median against
the census 2021 value, kept within 0.86-1.16). A pair is kept only when two traffic fingerprints that the volume does not decide also
agree: the share of traffic going up (within 2 points) and the day/night ratio (within 0.05). Two further checks: the daytime
peak-hour share differs by more than 1 point for 3.8% of the kept pairs, against 47.4% for shuffled pairs (this check was used to
tighten the rule, so it is not independent of it); and, not used by the rule, where a counter's up and down large-vehicle shares
differ by more than 2 points, the census shows the same side heavier for 93% (so both use the same up and down). The speeds are 2021 values, not today's, and the column `match_vol_ratio` describes the matching, not traffic growth.

### Road graph

`data/road_graph_2021.csv` gives the road distance between those 365 counters, the input a graph model of traffic needs
(the role the sensor adjacency plays in PEMS-BAY or METR-LA). The census lists, for each end of each section, the section
it connects to; `scripts/census/build_graph.py` joins the 99,417 census sections (expressways, national highways,
prefectural and designated-city roads; sections impassable to vehicles left out) into one network on those links and takes
the shortest path between counters. One row per pair within 60 km by road (1,777 pairs; 352 of the 365 counters have at
least one), with the straight-line distance, `same_route`, and `direct` (no other counter in between; 1,016 pairs). A census
section number names a survey unit that can span several sections (route 29 in Hyogo: one unit runs over ten sections in
three cities), so a counter is placed at the middle of the unit's sections in its own municipality; `placed_km` in
`census_2021_counters.csv` is the length of that stretch, and `placed_in_municipality` is False for the 4 counters whose
unit has no section in their municipality.

Checks: a straight line cannot be longer than the road, and it is longer by more than the placement allows for 4 of the
1,777 pairs (by 0.75-1.35 km; census lengths there look short). Not used to build it: for two counters with a road path
between them, the hour-by-hour departure from their usual traffic (`vs_baseline`) moves together more when the road
distance is shorter, beyond what the straight-line distance says (Spearman of the correlation of the two series with
road distance against straight-line distance: -0.18 against -0.10 at 10-20 km, -0.27 against -0.13 at 20-40 km, -0.13
against +0.03 at 40-60 km; for counters on different routes -0.26 against -0.13 at 20-40 km; no difference below 10 km,
-0.31 against -0.29; `scripts/census/graph_validate.py`).

Building the graph also found one wrong tie in the census table: counters 3110650 (山北町, Kanagawa) and 5114680 (小山町,
Shizuoka), 0.4 km apart on either side of the prefecture border on route 246, had each other's census section (similar
traffic on both). The rule now swaps two ties when neither town name is in its census address and both are after the
swap, with volume, fingerprints and the 3 km limit still passing (`scripts/census/build_census.py`, third amendment); this
was the only such pair. Three counters in Itabashi-ku hold one another's sections in a three-way rotation; they fail the
rule as they are and are not tied (the amendment swaps pairs only).

The Kaggle notebook [a first look](https://www.kaggle.com/code/yasunorim/japan-road-traffic-a-first-look) sets these speeds against the 2026 counts: ranked by vehicles per lane in the busiest rush hour of an average weekday, the quietest fifth of the tied counters hardly slows at rush hour and the busiest fifth loses about 15% of its daytime speed (rank correlation 0.58 over 363 counters; it holds within two-lane and within four-lane roads). This compares roads; it does not say a road was congested on any day of the archive.

### Forecasting starter

The Kaggle notebook [a forecasting starter](https://www.kaggle.com/code/yasunorim/japan-road-traffic-a-forecasting-starter)
(source in `notebooks/forecasting-starter/`) sets two tasks with baselines to beat, scored on the last 21 days, which
no model sees while it learns. Tomorrow's vehicles per counter from `daily_summary.csv` (WAPE, run of 2026-10-17):

| days | same weekday last week | usual count (`baseline_vehicles`) | gradient boosting, 10 features |
|---|---|---|---|
| all | 8.0% | 5.8% | 4.9% |
| working days | 5.8% | 3.6% | 3.5% |
| ordinary weekends | 12.4% | 10.3% | 7.1% |
| runs of 3+ days off | 9.7% | 8.0% | 7.3% |

On working days the usual count is as good as the model; the gain is on days off. One hour ahead, adding the mean
departure from usual of the counters next to it on the road (`road_graph_2021.csv`, `direct` pairs) lowers the error
of a counter's own last three hours from 0.0846 to 0.0833 (log `vs_baseline`, 352 counters), while the neighbours of
a random counter give 0.0844 (mean of 5 draws): the road graph helps at the short horizon. A day ahead, yesterday's
neighbours add nothing.

## Police detector counts, from 2017

A second, separate source: JARTIC's 「断面交通量情報」, the counts of the police vehicle detectors on general roads (prefectural police, about 38,600 points in August 2026), every 5 minutes. JARTIC's open-data page keeps only one month (the month two months back, replaced on the 1st). Every month since 2017-01 has been kept by a private archive (compusophia.com), and `.github/workflows/collect-police.yml` takes one month per run from it (four runs a day), at most 10 MB/s, the official month first and then the archive from the newest month back.

Each month goes to the release `police-YYYY` as four files:

| asset | contents |
|---|---|
| `police_5min_YYYYMM.parquet` | `source` (情報源コード, the police force), `point` (計測地点番号), `time_jst`, `vehicles` (5-minute count) |
| `police_hourly_YYYYMM.parquet` | `source`, `point`, `hour_jst`, `vehicles` (sum of the 5-minute counts present), `n_5min` (how many of the 12 were present; `vehicles` is empty when none was) |
| `police_points_YYYYMM.csv.gz` | one row per point: `region`, `name` (計測地点名称, the most common non-empty name in the month), `mesh2` (2次メッシュコード), link fields (`link_kind`, `link_no`, `link_dist_10m`, `link_version`), `rows`, `first_jst`, `last_jst`, and `n_names` / `n_mesh2` when a point had more than one |
| `police_manifest_YYYYMM.json` | the input files with sha256 and URL, per-region counts of every row dropped and why, and the gates |

A point is identified by (`source`, `point`); the same number can occur in two forces.

The converter (`scripts/police/convert.py`) reads the three header generations of the source (7 columns in 2017-01, 9 from 2017-08, 10 now), drops point 0 (undefined), rows outside the month or off a 5-minute mark, byte-identical copies of a file (the Tochigi zip of 2026-08 holds the same CSV twice), and a (point, time) given two different counts; repeated identical rows are kept once; counts outside 0–32767 become empty. Each kind of row dropped is counted in the manifest per region. A month is not uploaded when, in any region, more than 0.1% of the rows are outside the month, in conflict or without an integer point number, or more than 1% have a bad count; when a region has no row left; when a region of the official list is missing (from 2017-08; for the seven months before, a region the archive holds for that month: 39 in 2017-01, 38 in 2017-02 to 04, 42 in 2017-05 to 07); when a member of an archive is neither a regional archive of that month nor a CSV; or when the month has fewer than 5,000 points. Two exceptions are written into the code by name after the files were looked at: the 2017-12 Mie CSV has no header line and is read with the 2017-11 Mie header (the manifest lists it under `header_supplied`); 2017-10 Osaka holds two different counts for almost every point and time from 10-12 11:00 to 10-13 10:50 JST, so those times are dropped (928,788 rows, counted under `conflict_rows`) and that region and month may exceed the 0.1% conflict gate by exactly that many rows. A few regions of every month (the two smallest, one more chosen by the month among all but the largest quarter, and any lzh archive) are recomputed independently in plain Python (`scripts/police/verify.py`) and must agree with the 5-minute file, the hourly file and the point list, attributes included, row for row; the largest regions (Tokyo, Kanagawa, Osaka and the like, 15 to 21 million rows) are not recomputed. The 2019-06 Hyogo archive is an lzh file under a .zip name; it is read with lhasa after its headers, CRC and sizes are checked, and no name from inside it is used as a path. A month that fails to convert or check leaves `police_failed_YYYYMM.json` (the reason) in its release and later runs leave it out, so it is downloaded once; deleting that asset makes it run again. Each run also leaves `police_attempt_YYYYMM_N.json` before it downloads a month and removes these when the month is done, so a month started three times without finishing (a cut download, a killed or timed-out run) is left out in the same way. `data/police_skip.txt` lists months left out on purpose, with the reason. The three data files are uploaded and their sizes checked before the manifest, and a month counts as complete only when all four are fully uploaded; an earlier run's partial files are deleted before a month is uploaded again.

**Location: only the name and the 2nd-order mesh (about 10 km square).** JARTIC sells the detector coordinates separately (日本交通管理技術協会, a paid product); this repository does not use them, nor the overview maps, and does not geocode the names. Names follow each force's own style (a route and 上り/下り in some prefectures, an intersection and an inflow direction such as 東入 in others, plain numbers in Tokyo and Osaka).

**Status (2026-12-26): complete.** All 118 months from 2017-01 to 2026-10 are in the releases: 36.4 billion 5-minute rows, 41.6 GB. The first months lack some prefectures (38 to 42 of the 51 regions until 2017-07); all 51 are there from 2017-08 on. Each new official month is added as it appears.

In August 2026: 4.2 GB of zip, 321.2 million 5-minute rows from 51 regions and 38,617 points (Tochigi's second copy of the same file and 109,909 rows of point 0 left out), no row dropped by any other rule; the month's files are 322 MB (5-minute), 41 MB (hourly) and 0.7 MB (points); one run takes about 20 minutes and 6.8 GB of memory. 93.2% of the 5-minute slots of the points present hold a count. Point 0 is not always rare: in June 2019 it is 10.2 million of Osaka's 25.1 million rows. 2017-01 has 39 regions.

## Caveats

- These are counts, not live speeds. Congestion has to be inferred, for example by comparing a count with the same weekday and hour. `data/census_2021_counters.csv` adds a static 2021 travel speed for 365 counters (above).
- The values are reference values, not official MLIT traffic survey results. Some counters are unpublished at times because of faults.
- A permanent counter that fails reports 0 vehicles with a fault or missing flag (in the archive through 2026-10-05, 11,782 of the 17,652 zero-count rows carry a flag; one counter reads 0 with every hour flagged from late July). Drop flagged rows before using the counts (in the Kaggle files, `vehicles` is already empty for them).
- The API does not give road names. Route names come only from the 2021 census, for the 365 counters tied to it; the other route-name sources found were non-commercial (National Land Numerical Information, emergency transport roads) or share-alike (OpenStreetMap). Place names come from the location.

## How it is collected

`.github/workflows/collect.yml` runs three times a day. `scripts/collect.py` lists the days the source still holds but the releases do not have, fetches them one request at a time with a pause between requests, and uploads a file when every time code of the day is present (24 hourly or 288 five-minute codes). The source itself lacks a few time codes on many days (for example 287 of 288 five-minute codes; asking again returns nothing), so a day older than yesterday with at most 5% of its codes missing is uploaded as it is. A time code with far fewer counters than the rest of the day counts as missing. A day with a larger gap is retried for a week and then kept as it is, if it has rows; days about to leave the source are fetched first, then the newest days. A missing time code means the source has no value for it. A missed run is recovered by the next one while the day is still in the source window.

`.github/workflows/collect-weather.yml` runs `scripts/amedas.py` three times a day, separately from the traffic collector: it uploads a day when all 24 hourly maps are served, retries a day with a missing map (or a map with far fewer stations than the rest of the day), and keeps a day as it is (never empty) once it is the oldest day of the 9-day window. A day once uploaded is not filled in later. A failing day does not stop the run from fetching the other days.

## Kaggle dataset

`.github/workflows/publish.yml` runs after each collect run. It lists the release assets with their sha256, and when the list differs from `data/published_assets.txt` it downloads them, adds new counters to `data/counters.csv` (`scripts/build_counters.py --from-files`), writes one Parquet file per ten days and resolution with English column names (`scripts/build_kaggle.py`: `hourly_YYYY-MM_DD-DD.parquet`, `five_minute_kanto_YYYY-MM_DD-DD.parquet`, plus `counters.csv`, `census_2021_counters.csv`, `road_graph_2021.csv` and `daily_summary.csv`, one row per counter and day summed from the hourly files by `scripts/daily.py`, with day totals only for days with all 24 hours and none for a stopped day (`stopped`: 24 counted hours with fewer vehicles than hours, a stopped camera or counter; 2,252 days through 2026-10-15, 2,148 of them CCTV); Kaggle's preview failed on monthly files of 1.1 million rows and more), and writes the metadata (`scripts/make_kaggle_meta.py`, which stops if a column has no description). It publishes a new version of [yasunorim/japan-road-traffic-volume](https://www.kaggle.com/datasets/yasunorim/japan-road-traffic-volume) only when the repository variable `KAGGLE_PUBLISH` is `true` (a manual run with `publish` always does), and records the list as published only after Kaggle reports the new version ready. The Kaggle files also carry derived columns: `up_vehicles` / `down_vehicles` / `vehicles` (one column for both sensors, empty when a permanent counter flags a fault), `flagged`, `weekday`, `is_holiday` (national and substitute holidays from `data/holidays_jp.csv`, taken from the Cabinet Office list: 出典：内閣府ホームページ「国民の祝日について」（公共データ利用規約 第1.0版）を加工して作成; the build stops when the data reaches a year the list does not cover) and `prefecture` / `prefecture_en`. In the hourly files, after them come the calendar (`day_off`, `days_off_in_run`, `customary_break`; the holiday names in Japanese and English are in `calendar.csv`, where the list's 休日 is told apart as 振替休日 or 国民の休日 by the rule of the Holiday Act), a baseline built only from earlier days (`baseline_vehicles`: the median of the same counter and time of day on the 4 most recent earlier days of the same weekday within 35 days, holidays counted as Sunday, Obon and New Year days and stopped days not used, so a camera that read 0 or 1 vehicle a day no longer drags the baseline to 0 or 1; a stop of only part of a day is not detected; `vs_baseline` = vehicles / baseline), and the weather of the nearest AMeDAS station that reports each element (`precip_mm` within 10 km, `temp_c` / `wind_ms` / `snow_depth_cm` within 20 km, normal quality flag only), all from `scripts/enrich.py`; the AMeDAS archive itself goes to Kaggle as `weather_hourly_YYYY-MM_DD-DD.parquet` and `weather_stations.csv`, and the chosen stations as columns of `counters.csv`. The build stops when, for rain, temperature or wind, fewer than 90% of the rows of a ten-day hourly file that have a station and an archived hour get a value, or when too few (counter, sensor) rows of `counters.csv` get a station (75% for rain, 90% for temperature and wind; this check applies from 100 rows, and the fill check from 1,000 rows of a file with a station and an archived hour). The five-minute files keep their columns, because five more would take a ten-day file (573,000 rows x 47 columns) past the size at which Kaggle's preview failed before. The published `counters.csv` adds `prefecture_en` and `municipality_en` (e.g. Yokohama-shi Tsurumi-ku) from `data/municipalities_en.csv`, made by `scripts/make_municipalities_en.py` from the MIC local government code list (出典：「全国地方公共団体コード」（総務省）（https://www.soumu.go.jp/denshijiti/code.html）を加工して作成, for the type of municipality) and Wikidata's English labels (CC0, for the name); town names stay in Japanese. Column descriptions for the dataset page are in `kaggle/settings.json`; the cover image is the map above as committed in `66d9aa3` (`scripts/cover.py`, the traffic of 2026-10-07), uploaded by hand to the dataset page; later redraws do not change it.

## Source and terms

出典：「交通量 API（国土交通省）機能による交通量(参考値)」を加工して作成
（データ提供：公益財団法人日本道路交通情報センター https://www.jartic-open-traffic.org/ ）

Traffic volume data from the MLIT Traffic Volume API (reference values), provided by the Japan Road Traffic Information Center (JARTIC), processed by this repository. The JARTIC terms state compatibility with CC BY 4.0. This archive is not made or endorsed by MLIT or JARTIC.

Weather: 出典：気象庁ホームページ（https://www.jma.go.jp/bosai/amedas/）のアメダス観測値を加工して作成. Observations from the Japan Meteorological Agency website, used under the JMA website terms (Public Data License 1.0, compatible with CC BY 4.0). Only observations are stored; no forecast or warning is redistributed. This archive is not made or endorsed by JMA.

Road Traffic Census: 出典：「令和3年度全国道路・街路交通情勢調査（道路交通センサス）一般交通量調査 箇所別基本表」（国土交通省）（https://www.mlit.go.jp/road/census/r3/index.html）を加工して作成. Used under the MLIT website terms (Public Data License 1.0, compatible with CC BY 4.0). The tie between counters and census sections is made by this repository, not by MLIT. Observation addresses were located with the GSI address search (国土地理院).

Terrain in the 3D map: 出典：[国土地理院「標高タイル」](https://maps.gsi.go.jp/development/ichiran.html)を加工して作成. Elevation tiles of the Geospatial Information Authority of Japan, averaged to about 5 km by this repository.

Police detector counts: 出典：「断面交通量情報」（公益財団法人日本道路交通情報センター）（https://www.jartic.or.jp/service/opendata/）を加工して作成. Months no longer on the JARTIC page were taken from the archive at compusophia.com, a copy of the same official files. The JARTIC terms allow commercial use and state compatibility with CC BY 4.0. These files are made by this repository, not by JARTIC or the police.

Code: MIT License.

"""Turn the daily release files into the Kaggle layout: one Parquet file per ten days (days 1-10, 11-20 and 21 to
the end of the month) and resolution, English column names, JST timestamps. Input: a directory holding the
downloaded release assets (any depth).

  hourly_YYYY-MM_DD-DD.parquet             nationwide, hourly (permanent and CCTV counters, national highways and expressways)
  five_minute_kanto_YYYY-MM_DD-DD.parquet  Kanto box, every 5 minutes
Files are flat (no folders) so the upload does not depend on how Kaggle unpacks folders. Kaggle's file preview
failed on monthly files of 1.1 million rows and more and worked up to 900,000 (measured 2026-10-07); ten days
are at most about 0.6 million rows. The name of a chunk stays the same while its days fill in, so descriptions
entered on the dataset page carry over to later versions.
  counters.csv                    one row per counter with location and place names, with English prefecture and
                                  municipality names added (data/municipalities_en.csv)
  census_2021_counters.csv        365 loop counters tied to their 2021 Road Traffic Census section (route, lanes, speed
                                  limit, 2021 travel speeds), copied from data/ (made by scripts/census/)
  road_graph_2021.csv             road distance between those counters on the census road network (pairs within
                                  60 km), copied from data/ (made by scripts/census/build_graph.py)

Derived columns are appended after the source's columns: vehicles per direction and in total (blank when a
permanent counter flags a fault, because flagged hours are unreliable even when they carry counts), one flag column,
the weekday, Japanese national holidays (data/holidays_jp.csv, from the Cabinet Office list) and the prefecture;
then, in the hourly files, the calendar, a baseline from earlier days and the nearest AMeDAS weather (enrich.py).
The five-minute files keep their columns: with five more, a ten-day file (573,000 rows x 47 columns, 26.9 million
cells) would pass the size at which Kaggle's preview failed before (1.1 million rows x 24 columns, 26.4 million).
  calendar.csv                    one row per day of the data: days off, runs of days off, holiday names
  weather_hourly_YYYY-MM_DD-DD.parquet, weather_stations.csv   the AMeDAS archive (amedas-* releases)
  daily_summary.csv               one row per counter, sensor and day from the hourly files (daily.py): totals for
                                  days with all 24 hours, with the calendar, the baseline and the weather"""
import argparse, calendar, glob, os, re, shutil, sys
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daily, enrich

KEY = {"時間コード": "time_code", "常時観測点コード": "counter_id", "道路種別": "road_type",
       "地方整備局等番号": "regional_bureau", "開発建設部／都道府県コード": "sub_region"}
# Field names differ by layer (permanent counters / CCTV hourly / CCTV 5-minute); they map onto one table.
LOOP = {"上り・小型交通量": "up_small", "上り・大型交通量": "up_large", "上り・車種判別不能交通量": "up_unclassified",
        "上り・停電": "up_power_failure", "上り・ループ異常": "up_loop_fault", "上り・超音波異常": "up_ultrasonic_fault",
        "上り・欠測": "up_missing",
        "下り・小型交通量": "down_small", "下り・大型交通量": "down_large", "下り・車種判別不能交通量": "down_unclassified",
        "下り・停電": "down_power_failure", "下り・ループ異常": "down_loop_fault",
        "下り・超音波異常": "down_ultrasonic_fault", "下り・欠測": "down_missing"}
CCTV_1H = {"上り・自動車交通量": "up_total", "上り・小型交通量": "up_small", "上り・大型交通量": "up_large",
           "上り・小型大型判別不能交通量": "up_unclassified", "上り・5分欠測処理フラグ": "up_missing_processing",
           "下り・自動車交通量": "down_total", "下り・小型交通量": "down_small", "下り・大型交通量": "down_large",
           "下り・小型大型判別不能交通量": "down_unclassified", "下り・5分欠測処理フラグ": "down_missing_processing"}
CCTV_5M = {"上り・自動車交通量（集計値）": "up_total", "上り・小型交通量（集計値）": "up_small",
           "上り・大型交通量（集計値）": "up_large", "上り・小型大型判別不能交通量（集計値）": "up_unclassified",
           "下り・自動車交通量（集計値）": "down_total", "下り・小型交通量（集計値）": "down_small",
           "下り・大型交通量（集計値）": "down_large", "下り・小型大型判別不能交通量（集計値）": "down_unclassified",
           "カメラプリセット位置": "cam_preset_position", "気象影響による映像不良": "cam_weather_degraded",
           "照度不足": "cam_low_light", "突発事象（交通事故等）": "cam_incident", "サーバの稼働": "cam_server_status",
           "カメラの映像受信": "cam_feed_status", "映像のデコード処理": "cam_decode_status",
           "デコード映像から映像解析機能への取込加工処理の失敗": "cam_import_failure",
           "映像解析機能のフリーズ": "cam_analyzer_freeze", "その他エラー": "cam_other_error"}
SCHEMA = {("loop", "5m"): LOOP, ("loop", "1h"): LOOP, ("cctv", "1h"): CCTV_1H, ("cctv", "5m"): CCTV_5M}
NAME = re.compile(r"^(loop|cctv)_(5m|1h)_road([13])_(\d{8})\.csv\.gz$")
COUNTS = ["up_total", "up_small", "up_large", "up_unclassified", "down_total", "down_small", "down_large",
          "down_unclassified"]
FLAGS = ["up_power_failure", "up_loop_fault", "up_ultrasonic_fault", "up_missing",
         "down_power_failure", "down_loop_fault", "down_ultrasonic_fault", "down_missing"]
# hourly CCTV: API spec "1: 5-minute processing, 2: 1 hour"; 0 also occurs (not defined in the spec)
CODES = ["up_missing_processing", "down_missing_processing"]
STATUS = [v for v in CCTV_5M.values() if v.startswith("cam_")]
ORDER = (["time_jst", "counter_id", "sensor", "road_type", "regional_bureau", "sub_region"] + COUNTS + FLAGS + CODES)
DERIVED = ["up_vehicles", "down_vehicles", "vehicles", "flagged", "weekday", "is_holiday", "prefecture", "prefecture_en"]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# JIS X 0401 prefecture codes (the first two digits of the local government code)
PREF = {"01": ("北海道", "Hokkaido"), "02": ("青森県", "Aomori"), "03": ("岩手県", "Iwate"), "04": ("宮城県", "Miyagi"),
        "05": ("秋田県", "Akita"), "06": ("山形県", "Yamagata"), "07": ("福島県", "Fukushima"), "08": ("茨城県", "Ibaraki"),
        "09": ("栃木県", "Tochigi"), "10": ("群馬県", "Gunma"), "11": ("埼玉県", "Saitama"), "12": ("千葉県", "Chiba"),
        "13": ("東京都", "Tokyo"), "14": ("神奈川県", "Kanagawa"), "15": ("新潟県", "Niigata"), "16": ("富山県", "Toyama"),
        "17": ("石川県", "Ishikawa"), "18": ("福井県", "Fukui"), "19": ("山梨県", "Yamanashi"), "20": ("長野県", "Nagano"),
        "21": ("岐阜県", "Gifu"), "22": ("静岡県", "Shizuoka"), "23": ("愛知県", "Aichi"), "24": ("三重県", "Mie"),
        "25": ("滋賀県", "Shiga"), "26": ("京都府", "Kyoto"), "27": ("大阪府", "Osaka"), "28": ("兵庫県", "Hyogo"),
        "29": ("奈良県", "Nara"), "30": ("和歌山県", "Wakayama"), "31": ("鳥取県", "Tottori"), "32": ("島根県", "Shimane"),
        "33": ("岡山県", "Okayama"), "34": ("広島県", "Hiroshima"), "35": ("山口県", "Yamaguchi"), "36": ("徳島県", "Tokushima"),
        "37": ("香川県", "Kagawa"), "38": ("愛媛県", "Ehime"), "39": ("高知県", "Kochi"), "40": ("福岡県", "Fukuoka"),
        "41": ("佐賀県", "Saga"), "42": ("長崎県", "Nagasaki"), "43": ("熊本県", "Kumamoto"), "44": ("大分県", "Oita"),
        "45": ("宮崎県", "Miyazaki"), "46": ("鹿児島県", "Kagoshima"), "47": ("沖縄県", "Okinawa")}

def places(path):
    """(counter_id, sensor) -> (prefecture, prefecture_en); the Japanese name must agree with the code."""
    c = pd.read_csv(path, dtype={"municipality_code": str, "prefecture": str})
    out = {}
    for r in c.itertuples(index=False):
        code, name = r.municipality_code, r.prefecture
        if pd.isna(code) and pd.isna(name):
            out[(r.counter_id, r.sensor)] = (None, None)  # the reverse geocoder found no municipality (e.g. offshore)
            continue
        if pd.isna(code) or code[:2] not in PREF or PREF[code[:2]][0] != name:
            sys.exit(f"{path}: counter {r.counter_id} {r.sensor}: prefecture {name!r} does not match code {code!r}")
        out[(r.counter_id, r.sensor)] = PREF[code[:2]]
    return out

def counters_en(path, names_path):
    """counters.csv with prefecture_en after prefecture and municipality_en after municipality."""
    c = pd.read_csv(path, dtype=str, keep_default_na=False)  # every other column is written back as it was
    names = pd.read_csv(names_path, dtype=str, keep_default_na=False)
    en = dict(zip(names.municipality_code, names.municipality_en))
    missing = sorted(set(c.municipality_code) - set(en) - {""})
    if missing:
        sys.exit(f"{names_path} has no English name for {missing[:10]}: rerun scripts/make_municipalities_en.py")
    pref = {v[0]: v[1] for v in PREF.values()}
    c.insert(c.columns.get_loc("prefecture") + 1, "prefecture_en", [pref.get(p, "") for p in c.prefecture])
    c.insert(c.columns.get_loc("municipality") + 1, "municipality_en", [en.get(k, "") for k in c.municipality_code])
    if ((c.municipality_code != "") & (c.municipality_en == "")).any():
        sys.exit(f"{names_path}: an empty English name")
    bad = (c.prefecture != "") & (c.prefecture_en == "")
    if bad.any():
        sys.exit(f"{path}: unknown prefecture names {sorted(set(c.prefecture[bad]))}")
    return c

def holidays(path):
    h = pd.read_csv(path, dtype=str)
    if list(h.columns) != ["date", "name"] or h.date.duplicated().any():
        sys.exit(f"{path}: expected unique rows of date,name")
    days = pd.to_datetime(h.date, format="%Y-%m-%d")
    return set(days.dt.date), days.max().year

def derive(df, place, hol, last_year):
    """Append DERIVED to one chunk. Vehicles: permanent counters sum small + large + unclassified when all three are
    given and none of that direction's four flags is True or unknown; CCTV counters take the source's total."""
    loop = (df.sensor == "loop").to_numpy()
    for d in ("up", "down"):
        fl = df[[f"{d}_{k}" for k in ("power_failure", "loop_fault", "ultrasonic_fault", "missing")]]
        clean = fl.eq(False).fillna(False).all(axis=1).to_numpy()  # all four known and False (all() skips a blank)
        parts = df[[f"{d}_small", f"{d}_large", f"{d}_unclassified"]].astype("float64")
        s = parts.sum(axis=1, min_count=3).to_numpy()
        v = pd.Series(df[f"{d}_total"].astype("float64").to_numpy(), index=df.index)
        v[loop] = s[loop]
        v[loop & ~clean] = float("nan")
        df[f"{d}_vehicles"] = v.round().astype("Int32")
    df["vehicles"] = (df.up_vehicles + df.down_vehicles).astype("Int32")
    f = df[FLAGS]
    flagged = pd.array([None] * len(df), "boolean")
    flagged[f.eq(True).any(axis=1).to_numpy() & loop] = True
    flagged[f.eq(False).fillna(False).all(axis=1).to_numpy() & loop] = False
    df["flagged"] = flagged
    if df.time_jst.dt.year.max() > last_year:
        sys.exit(f"data reaches {df.time_jst.max():%Y-%m-%d} but the holiday list ends in {last_year}: "
                 f"add the next year to data/holidays_jp.csv from the Cabinet Office list")
    df["weekday"] = df.time_jst.dt.dayofweek.astype("int8")
    df["is_holiday"] = df.time_jst.dt.date.isin(hol).astype("bool")
    keys = pd.MultiIndex.from_arrays([df.counter_id, df.sensor])
    pr = [place[k] for k in keys]
    df["prefecture"] = pd.array([p[0] for p in pr], "string")
    df["prefecture_en"] = pd.array([p[1] for p in pr], "string")
    return df

def number(col, dtype):
    """A text column as pandas numbers, blank = missing. Plain digits are converted in bulk; a column holding anything
    else (a sign, a decimal point, a space, a word) goes through pd.to_numeric, which decides what is a number."""
    text = pc.if_else(pc.equal(col, ""), pa.scalar(None, pa.string()), col)
    if pc.all(pc.match_substring_regex(text, "^[0-9]{1,9}$"), min_count=0).as_py():
        return text.cast(pa.int32()).to_pandas(types_mapper={pa.int32(): pd.Int32Dtype()}.get).astype(dtype)
    return pd.to_numeric(col.to_pandas().replace("", None)).astype(dtype)

def read(path, sensor, res):
    mapping = dict(KEY, **SCHEMA[(sensor, res)], **{"経度": None, "緯度": None})
    raw = pacsv.read_csv(path, convert_options=pacsv.ConvertOptions(column_types={c: pa.string() for c in mapping}))
    if sorted(raw.column_names) != sorted(mapping):
        sys.exit(f"{os.path.basename(path)}: columns {sorted(set(raw.column_names) ^ set(mapping))} do not match the layer")
    text = {name: raw[c] for c, name in mapping.items() if name}  # locations live in counters.csv
    n = raw.num_rows

    def codes(c, allowed):
        bad = set(pc.unique(text[c]).to_pylist()) - allowed
        if bad:
            sys.exit(f"{os.path.basename(path)}: unexpected values {sorted(bad)} in {c}")
        return text[c]

    def yes_no(c):
        col = codes(c, {"0", "1", ""})
        flag = pc.if_else(pc.equal(col, ""), pa.scalar(None, pa.bool_()), pc.equal(col, "1"))
        return flag.to_pandas(types_mapper={pa.bool_(): pd.BooleanDtype()}.get)

    def blank(dtype):
        return pd.Series(pd.NA, index=pd.RangeIndex(n), dtype=dtype)

    when, distinct = pd.factorize(text["time_code"].to_pandas())  # few different times: parse each once
    df = {"time_jst": pd.to_datetime(pd.Series(distinct), format="%Y%m%d%H%M").take(when).reset_index(drop=True), "sensor": sensor}
    for c in ["counter_id", "road_type", "regional_bureau"]:
        df[c] = number(text[c], "int32")
    df["sub_region"] = text["sub_region"].to_pandas().replace("", None)
    for c in COUNTS:
        df[c] = number(text[c], "Int32") if c in text else blank("Int32")
    for c in FLAGS:
        df[c] = yes_no(c) if c in text else blank("boolean")
    for c in CODES:
        df[c] = number(codes(c, {"0", "1", "2", ""}), "Int8") if c in text else blank("Int8")
    # camera status (5-minute CCTV): 0 normal, 1 abnormal, blank = could not be judged -> True means abnormal
    for c in STATUS:
        if c in text:
            df[c] = yes_no(c)
    cols = ORDER + (STATUS if (sensor, res) == ("cctv", "5m") else [])
    return pd.DataFrame(df)[cols]

def chunk(day):
    """YYYYMMDD -> 'YYYY-MM_01-10', 'YYYY-MM_11-20' or 'YYYY-MM_21-<last day of the month>'."""
    y, m, d = int(day[:4]), int(day[4:6]), int(day[6:])
    a, b = (1, 10) if d <= 10 else (11, 20) if d <= 20 else (21, calendar.monthrange(y, m)[1])
    return f"{y:04d}-{m:02d}_{a:02d}-{b:02d}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--counters", required=True)
    ap.add_argument("--holidays", default=os.path.join(ROOT, "data", "holidays_jp.csv"))
    ap.add_argument("--names", default=os.path.join(ROOT, "data", "municipalities_en.csv"))
    ap.add_argument("--weather", required=True, help="directory with the files of the amedas-* releases")
    a = ap.parse_args()
    hol, last_year = holidays(a.holidays)
    cal = enrich.calendar(a.holidays)
    w, stations, has = enrich.load_weather(a.weather)
    place = places(a.counters)  # checks the prefecture against its code before counters_en reads the names
    cen = counters_en(a.counters, a.names)
    near = enrich.nearest_stations(cen, stations, has)
    near.index = pd.MultiIndex.from_arrays([cen.counter_id.astype("int32"), cen.sensor], names=["counter_id", "sensor"])
    prev = None
    days = []  # daily_summary.csv, built from each hourly chunk
    first_day = last_day = None
    groups = {}
    for p in glob.glob(os.path.join(a.src, "**", "*.csv.gz"), recursive=True):
        m = NAME.match(os.path.basename(p))
        if m:
            sensor, res, road, day = m.groups()
            groups.setdefault((res, chunk(day)), []).append((p, sensor))
            first_day = min(first_day or day, day); last_day = max(last_day or day, day)
    if not groups:
        sys.exit("no release files found")
    enrich.check_span(cal, pd.Timestamp(last_day).date())
    os.makedirs(a.out, exist_ok=True)
    known = set(place)
    unknown = set()
    for (res, month), files in sorted(groups.items()):
        parts = [read(p, s, res) for p, s in sorted(files)]
        df = pd.concat(parts, ignore_index=True)
        if res == "5m":  # camera status columns exist only for CCTV rows; keep one schema per file
            for c in STATUS:
                df[c] = df[c].astype("boolean") if c in df else pd.array([None] * len(df), "boolean")
            df = df[ORDER + STATUS]
        df = df.sort_values(["time_jst", "counter_id", "sensor"], kind="stable").reset_index(drop=True)
        dup = df.duplicated(["time_jst", "counter_id", "sensor"]).sum()
        if dup:
            sys.exit(f"{res} {month}: {dup} duplicated (time, counter, sensor) rows")
        new = set(df[["counter_id", "sensor"]].drop_duplicates().itertuples(index=False, name=None)) - known
        if new:
            unknown |= new
            continue
        df = derive(df, place, hol, last_year)
        if res == "1h":
            df = enrich.add_calendar(df, cal)
            prev = enrich.baseline(df, cal, prev)
            df = enrich.add_weather(df, w, near)
            days.append(daily.summarise(df))
        name = ("hourly" if res == "1h" else "five_minute_kanto") + f"_{month}.parquet"  # month = 'YYYY-MM_DD-DD'
        df.to_parquet(os.path.join(a.out, name), index=False, compression="zstd", row_group_size=50_000)
        print(f"{name}: {len(df):,} rows, {df.time_jst.dt.date.nunique()} days", flush=True)
    if unknown:
        sys.exit(f"{len(unknown)} counters are not in {a.counters} (rebuild it with --from-files): {sorted(unknown)[:10]}")
    pd.concat([cen, near.reset_index(drop=True).set_axis(cen.index)], axis=1).to_csv(
        os.path.join(a.out, "counters.csv"), index=False, lineterminator="\n")
    shutil.copy(os.path.join(ROOT, "data", "census_2021_counters.csv"), a.out)
    shutil.copy(os.path.join(ROOT, "data", "road_graph_2021.csv"), a.out)
    lo, hi = pd.Timestamp(first_day).date(), pd.Timestamp(last_day).date()
    cal[(cal.date >= lo) & (cal.date <= hi)].to_csv(os.path.join(a.out, "calendar.csv"), index=False,
                                                    lineterminator="\n")
    w = w[w.time_jst.dt.date <= hi]
    for name, g in w.groupby(w.time_jst.dt.strftime("%Y%m%d").map(chunk)):
        g.to_parquet(os.path.join(a.out, f"weather_hourly_{name}.parquet"), index=False, compression="zstd",
                     row_group_size=50_000)
        print(f"weather_hourly_{name}.parquet: {len(g):,} rows, {g.time_jst.dt.date.nunique()} days", flush=True)
    stations.to_csv(os.path.join(a.out, "weather_stations.csv"), index=False, lineterminator="\n")
    if not days:
        sys.exit("daily summary: no hourly files were built")
    dd = pd.concat(days, ignore_index=True).sort_values(["date", "counter_id", "sensor"], kind="stable")
    if dd.duplicated(["date", "counter_id", "sensor"]).any():
        sys.exit("daily summary: a (date, counter, sensor) row came from two chunks")
    dd.to_csv(os.path.join(a.out, "daily_summary.csv"), index=False, lineterminator="\n")
    print(f"daily_summary.csv: {len(dd):,} rows, {int(dd.vehicles.notna().sum()):,} full days", flush=True)

if __name__ == "__main__":
    main()

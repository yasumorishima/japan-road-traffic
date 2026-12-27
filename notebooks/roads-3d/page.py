"""Write docs/index.html, the workday map on a page of its own (GitHub Pages), with the code of the notebook.

    python notebooks/roads-3d/page.py OUT.html

Run it in a folder whose data/ holds the Kaggle files (counters.csv, hourly_*.parquet). Needs plotly, pandas, pyarrow, Pillow.
The words and the controls are in page_template.html. After a change to them alone, no data is needed:

    python notebooks/roads-3d/page.py OUT.html --data-of docs/index.html
"""
import csv
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
PLOTLY = "2.35.2"  # the version of plotly.js the page was checked with
MARK = "const D = "


def japanese_names():
    """'Nanae-cho, Hokkaido' -> '北海道 七飯町'. Names that two municipalities of a prefecture share are left out."""
    code = open(f"{ROOT}/scripts/build_kaggle.py", encoding="utf-8").read()
    prefs = {ja: en for ja, en in re.findall(r'\("([^"]+)", "([A-Za-z]+)"\)', code)}
    assert len(prefs) >= 47
    names = {}
    for r in csv.DictReader(open(f"{ROOT}/data/municipalities_en.csv", encoding="utf-8")):
        names.setdefault(f"{r['municipality_en']}, {prefs[r['prefecture']]}", set()).add(f"{r['prefecture']} {r['municipality']}")
    return {k: v.pop() for k, v in names.items() if len(v) == 1}


def place(en, lat, names):
    if en == "Esashi-cho, Hokkaido":  # two towns of the same reading, at the two ends of Hokkaido
        return "北海道 江差町" if lat < 43 else "北海道 枝幸町"
    return "場所の名前なし" if en.startswith("?") else names[en]


def page_data(fig):
    """The figure of the notebook, cut down to what the page needs. fig: the figure as a dict of plain lists."""
    land, bars, hover, ground = fig["data"]
    veh, pct = [], []
    for f in fig["frames"]:
        tips = f["data"][1]["customdata"]
        veh.append([int(t.split(" ")[0].replace(",", "")) for t in tips])
        pct.append([None if "not known" in t else int(re.search(r"(\d+)% large", t)[1]) for t in tips])
    names = japanese_names()
    data = dict(
        land=land, ground=ground, x=hover["x"], y=hover["y"], foot=bars["z"][::3], veh=veh, pct=pct,
        share=[round(statistics.median([p for p in q if p is not None])) for q in pct],
        en=[t.replace("?, ?", "Place not known") for t in hover["text"]],
        ja=[place(t, lat, names) for t, lat in zip(hover["text"], hover["y"])],
        bars=dict(type="scatter3d", mode="lines", hoverinfo="skip",
                  line=dict(width=3, cmin=0, cmax=60, showscale=False, colorscale=bars["line"]["colorscale"])),
        hover={k: hover[k] for k in ("type", "mode", "marker", "hovertemplate")},
        layout=dict(paper_bgcolor="#0c101c", font=fig["layout"]["font"], showlegend=False, uirevision="keep", margin=dict(l=0, r=0, t=0, b=0),
                    scene=dict({k: v for k, v in fig["layout"]["scene"].items() if k != "camera"}, domain=dict(x=[0, 1], y=[0, 1]))))
    assert len(veh) == 24 and {len(q) for q in veh + pct} == {len(data["foot"])}
    return data


def main(out, page=None):
    if page:
        text = open(page, encoding="utf-8").read()
        data = json.JSONDecoder().raw_decode(text, text.index(MARK) + len(MARK))[0]
    else:
        from readme_gif import workday
        data = page_data(json.loads(workday()["fig"].to_json()))
    html = open(f"{HERE}/page_template.html", encoding="utf-8").read()
    for h in (3, 18):
        html = html.replace(f"__SHARE{h}__", str(data["share"][h]))
    html = html.replace("__PLOTLY__", PLOTLY).replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[3] if sys.argv[2:3] == ["--data-of"] else None)

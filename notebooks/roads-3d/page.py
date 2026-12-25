"""Write docs/index.html, the workday map alone on a full page (GitHub Pages), with the code of the notebook.

    python notebooks/roads-3d/page.py OUT.html

Run it in a folder whose data/ holds the Kaggle files (counters.csv, hourly_*.parquet). Needs plotly, pandas, pyarrow, Pillow.
"""
import sys

from readme_gif import workday

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Japan's roads in 3D</title>
<meta name="description" content="A 3D map you can turn: vehicles an hour at about 1,500 traffic counters in Japan, through an average workday.">
<style>
html, body { margin: 0; height: 100%; background: #0c101c; color: #b8c0d4; font: 14px/1.45 system-ui, sans-serif; }
body { display: flex; flex-direction: column; height: 100vh; height: 100dvh; }
#map { flex: 1; min-height: 440px; position: relative; }
#map > div { position: absolute; inset: 0; }
footer { padding: 8px 16px 12px; order: 1; }  /* first in the file, so that the map is drawn at its final height */
a { color: #9dbcf0; }
</style>
</head>
<body>
<footer><b>Drag to turn, scroll or pinch to zoom.</b> Mean of the workdays from November 1 to December 22, 2026; under 90 and over 4,500
vehicles an hour the bars no longer change in length. Mountains are drawn about 55 times too high.
<a href="https://github.com/yasumorishima/japan-road-traffic">About the data</a> &middot;
<a href="https://www.kaggle.com/code/yasunorim/japan-road-traffic-in-3d">More 3D maps</a> &middot;
Terrain: <a href="https://maps.gsi.go.jp/development/ichiran.html">GSI elevation tiles</a>, averaged</footer>
<div id="map">MAP</div>
</body>
</html>
"""

fig = workday()["fig"]
fig.layout.height = None
html = fig.to_html(full_html=False, include_plotlyjs="cdn", auto_play=False, default_height="100%",
                   config=dict(responsive=True, displayModeBar=False))
with open(sys.argv[1], "w") as f:
    f.write(PAGE.replace("MAP", html))

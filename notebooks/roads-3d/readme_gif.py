"""Draw docs/figures/japan_3d.gif, the turning 3D map at the top of the README, with the code of the notebook.

    python notebooks/roads-3d/readme_gif.py OUT.gif

Run it in a folder whose data/ holds the Kaggle files (counters.csv, hourly_*.parquet). Needs plotly, pandas, pyarrow,
Pillow, and node with playwright and its Chromium. The camera swings back to where it started, so the loop has no jump.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

STEPS = 3  # images per hour; between two hourly means the bars move in a straight line
W, H = 640, 520
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
SHOOT = r"""
const { chromium } = require('playwright'), fs = require('fs');
(async () => {
  const dir = process.argv[1], [w, h, n] = process.argv.slice(2).map(Number);
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  await Promise.all([0, 1, 2].map(async first => {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.goto('file://' + dir + '/scene.html');
    await p.waitForTimeout(3000);
    for (let k = first; k < n; k += 3) {
      const url = await p.evaluate(async ([k, n, w, h]) => {
        const t = 0.3 + 0.36 * Math.sin(2 * Math.PI * k / n), r = 1.42, g = document.getElementById('g');
        await Plotly.update(g, { z: [F.z[k]], 'line.color': [F.c[k]] }, { 'scene.camera': {
          eye: { x: -0.06 + r * Math.sin(t), y: -r * Math.cos(t), z: 1.25 }, center: { x: -0.06, y: 0, z: -0.24 } } }, [1]);
        return Plotly.toImage(g, { format: 'png', width: w, height: h, scale: 1.5 });
      }, [k, n, w, h]);
      fs.writeFileSync(`${dir}/${String(k).padStart(3, '0')}.png`, Buffer.from(url.split(',')[1], 'base64'));
    }
  }));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def workday():
    """Run the notebook's cells up to its workday map; returns their variables (fig is the map)."""
    here = os.path.dirname(os.path.abspath(__file__))
    cells = ["".join(c["source"]) for c in json.load(open(f"{here}/japan-road-traffic-in-3d.ipynb"))["cells"] if c["cell_type"] == "code"]
    ns = {}
    for start in ("import base64", "# Coastline", "RELIEF"):  # setup, terrain, bars3d()
        exec(next(c for c in cells if c.startswith(start)), ns)
    # an island off Vladivostok looks like a stray pixel in the empty sea
    ns["LAND"] = [ring for ring in ns["LAND"] if not all(lon < 135 and lat > 40 for lon, lat in ring)]
    code = next(c for c in cells if c.startswith("work = "))
    assert code.count("\nbars3d(") == 1
    exec(code.replace("\nbars3d(", "\nfig = bars3d(").replace(".show()", ""), ns)
    return ns


def main(out):
    ns = workday()
    veh, share = ns["veh"].to_numpy(), np.nan_to_num(ns["share"].to_numpy())
    frames = []
    for k in range(24 * STEPS):
        a, b, w = k // STEPS, (k // STEPS + 1) % 24, k % STEPS / STEPS
        frames.append((str(k), veh[:, a] * (1 - w) + veh[:, b] * w, share[:, a] * (1 - w) + share[:, b] * w, [""] * len(veh)))
    fig = ns["bars3d"](ns["pts"], frames, "", ns["VIOLET"], (0, 60), 4500, "", "%", z=0.32)
    moves = [f["data"][0] for f in fig.to_plotly_json()["frames"]]
    moves = json.dumps(dict(z=[m["z"] for m in moves], c=[m["line"]["color"] for m in moves]))
    fig.frames, fig.layout.updatemenus, fig.layout.sliders = [], [], []
    fig.data = [fig.data[0], fig.data[1], fig.data[3]]
    fig.data[1].line.showscale = False
    fig.update_layout(width=W, height=H, margin=dict(l=0, r=0, t=0, b=0), scene_domain=dict(x=[0, 1], y=[0, 1]))
    with tempfile.TemporaryDirectory() as tmp:
        html = fig.to_html(include_plotlyjs=True, div_id="g")
        with open(f"{tmp}/scene.html", "w") as f:
            f.write(html.replace("</body>", f"<script>window.F={moves}</script></body>"))
        subprocess.run(["node", "-e", SHOOT, tmp, str(W), str(H), str(len(frames))], check=True)
        images = []
        for k, p in enumerate(sorted(glob.glob(f"{tmp}/*.png"))):
            im = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
            d = ImageDraw.Draw(im)
            d.text((18, 14), f"{k // STEPS}:00", font=ImageFont.truetype(FONT % "-Bold", 30), fill="#f2f2f2")
            d.text((18, 52), "average workday\nbar = vehicles an hour", font=ImageFont.truetype(FONT % "", 20), fill="#b8c0d4", spacing=6)
            images.append(im)
    assert len(images) == len(frames)
    strip = Image.new("RGB", (W * 6, H))
    for i in range(6):
        strip.paste(images[i * 4 * STEPS], (W * i, 0))
    palette = strip.quantize(128, method=Image.Quantize.MEDIANCUT)  # one palette for all images, so that nothing flickers
    images = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in images]
    images[0].save(out, save_all=True, append_images=images[1:], duration=120, loop=0, optimize=True)


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))

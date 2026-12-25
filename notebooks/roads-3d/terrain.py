"""Make the DEM text embedded in the notebook: GSI elevation tiles averaged to a grid of about 5 km.

python notebooks/roads-3d/terrain.py <folder for the tiles> > dem.txt     (needs numpy and Pillow)

One byte per cell, rows from south to north: height in steps of 15 m, 255 = sea or outside the drawn coastline.
"""
import base64
import io
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ZOOM = 7
N = 2 ** ZOOM
WEST, EAST, SOUTH, NORTH, DX, DY = 128.5, 146.2, 30.5, 45.8, 0.06, 0.05
NX, NY = round((EAST - WEST) / DX), round((NORTH - SOUTH) / DY)


def tile_x(lon):
    return (lon + 180) / 360 * N


def tile_y(lat):
    return (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * N


def tile(folder, x, y):
    path = folder / f"{ZOOM}_{x}_{y}.png"
    if not path.exists():
        try:
            with urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{ZOOM}/{x}/{y}.png", timeout=20) as r:
                data = r.read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            data = b""  # open sea has no tile
        path.write_bytes(data)
        time.sleep(0.1)
    return path.read_bytes()


folder = pathlib.Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=True)
total, count = np.zeros((NY, NX)), np.zeros((NY, NX))
pixel = (np.arange(256) + 0.5) / 256
for x in range(int(tile_x(WEST)), int(tile_x(EAST)) + 1):
    for y in range(int(tile_y(NORTH)), int(tile_y(SOUTH)) + 1):
        data = tile(folder, x, y)
        if not data:
            continue
        rgb = np.asarray(Image.open(io.BytesIO(data)).convert("RGB")).astype(np.int64)
        v = rgb[..., 0] * 65536 + rgb[..., 1] * 256 + rgb[..., 2]
        meters = np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01
        lon = (x + pixel) / N * 360 - 180
        lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y + pixel) / N))))
        i, j = np.meshgrid(np.floor((lon - WEST) / DX).astype(int), np.floor((lat - SOUTH) / DY).astype(int))
        ok = (v != 2 ** 23) & (i >= 0) & (i < NX) & (j >= 0) & (j < NY)  # 2**23 = no value (sea)
        np.add.at(total, (j[ok], i[ok]), meters[ok])
        np.add.at(count, (j[ok], i[ok]), 1)

grid = np.clip(np.round(total / np.maximum(count, 1) / 15), 0, 254)
grid = np.where(count >= count.max() * 0.35, grid, 255).astype(np.uint8)

# keep only what lies inside the coastline drawn in the notebook, with one cell of slack
notebook = json.loads((pathlib.Path(__file__).parent / "japan-road-traffic-in-3d.ipynb").read_text())
source = next(s for s in ("".join(c["source"]) for c in notebook["cells"]) if "LAND = json.loads(" in s)
land = json.loads(re.search(r'LAND = json.loads\("""(.*?)"""\)', source, re.S).group(1))
mask = Image.new("L", (NX, NY))
for ring in land:
    ImageDraw.Draw(mask).polygon([((a - WEST) / DX - 0.5, (b - SOUTH) / DY - 0.5) for a, b in ring], fill=255, outline=255)
grid[np.asarray(mask.filter(ImageFilter.MaxFilter(3))) == 0] = 255
print(base64.b85encode(zlib.compress(grid.tobytes(), 9)).decode())

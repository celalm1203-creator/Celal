#!/usr/bin/env python3
"""Download Terrain Tiles (terrarium PNG, AWS open data) for the map extent and stitch an elevation grid.

  python3 tools/fetch_dem.py <tile_cache_dir> geo/dem_z9.npz  [zoom lon0 lon1 lat0 lat1]
Default: zoom 9, lon 2.5..16.5, lat 46.0..55.8 (Web Mercator). Close-up layer used by map_roman.py:
  python3 tools/fetch_dem.py <cache> geo/dem_z10.npz 10 8.3 11.9 51.0 52.6
"""
import io, math, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

Z = int(sys.argv[3]) if len(sys.argv) > 3 else 9
LON0, LON1, LAT0, LAT1 = (map(float, sys.argv[4:8]) if len(sys.argv) > 7 else (2.5, 16.5, 46.0, 55.8))


def tile_x(lon): return int((lon + 180) / 360 * 2 ** Z)
def tile_y(lat):
    r = math.radians(lat)
    return int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** Z)


cache, out = sys.argv[1], sys.argv[2]
x0, x1, y0, y1 = tile_x(LON0), tile_x(LON1), tile_y(LAT1), tile_y(LAT0)


def get(xy):
    x, y = xy
    p = os.path.join(cache, f"{Z}_{x}_{y}.png")
    if not os.path.exists(p):
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png"
        for _ in range(4):
            try:
                open(p, "wb").write(urllib.request.urlopen(url, timeout=30).read()); break
            except Exception:
                pass
    return xy, p


with ThreadPoolExecutor(12) as ex:
    res = dict(ex.map(get, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
H, W = (y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256
dem = np.zeros((H, W), np.float32)
for (x, y), p in res.items():
    a = np.asarray(Image.open(p).convert("RGB"), np.float32)
    dem[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
np.savez_compressed(out, dem=dem, z=Z, x0=x0, y0=y0)
print(dem.shape, dem.min(), dem.max())

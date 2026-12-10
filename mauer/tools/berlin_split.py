#!/usr/bin/env python3
"""Build geo/berlin_west_ost.geojson (West and East Berlin) from the 12 Bezirke.

Ten Bezirke lie wholly in one half. Mitte (Mitte | Tiergarten, Wedding) and
Friedrichshain-Kreuzberg (Friedrichshain | Kreuzberg) are cut along the 1989 wall
line (Hinterlandmauer); small gaps in that line (< 150 m) are bridged first. Each
piece is assigned by seed points. Check: West about 480 km2, East about 403 km2.
"""
import json
import math
import os

from shapely.geometry import LineString, Point, mapping, shape
from shapely.ops import linemerge, polygonize, unary_union

GEO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "geo")
bz = {f["properties"]["spatial_alias"]: shape(f["geometry"])
      for f in json.load(open(os.path.join(GEO, "berliner-bezirke.geojson")))["features"]}
wall = shape(json.load(open(os.path.join(GEO, "berlin_wall_hinterlandmauer.geojson"))))
mixed = unary_union([bz["Mitte"], bz["Friedrichshain-Kreuzberg"]])
segs = list(linemerge(unary_union([g for g in wall.geoms if g.intersects(mixed.buffer(0.003))])).geoms)
kx, ky = 111.32 * math.cos(math.radians(52.5)), 110.57


def km(a, b):
    return math.hypot((a[0] - b[0]) * kx, (a[1] - b[1]) * ky)


ends = [p for s in segs for p in (s.coords[0], s.coords[-1])]
bridges = [LineString([a, b]) for i, a in enumerate(ends) for b in ends[i + 1:] if 0 < km(a, b) < 0.15]
faces = [p for p in polygonize(unary_union([mixed.boundary] + segs + bridges))
         if mixed.buffer(1e-7).contains(p.representative_point())]
WEST = [(13.350, 52.514), (13.355, 52.548), (13.385, 52.550), (13.340, 52.527),
        (13.405, 52.497), (13.430, 52.500), (13.340, 52.518)]   # Tiergarten, Wedding, Kreuzberg
EAST = [(13.413, 52.522), (13.392, 52.517), (13.450, 52.515), (13.405, 52.511),
        (13.400, 52.530), (13.470, 52.507)]                     # Mitte, Friedrichshain
west, east = [], []
for p in faces:
    hw = sum(p.contains(Point(x)) for x in WEST)
    he = sum(p.contains(Point(x)) for x in EAST)
    c = p.representative_point()
    dw = min(c.distance(Point(x)) for x in WEST)
    de = min(c.distance(Point(x)) for x in EAST)
    (west if (hw > he or (hw == he and dw < de)) else east).append(p)
wb = unary_union([bz[k] for k in ("Spandau", "Charlottenburg-Wilmersdorf", "Steglitz-Zehlendorf",
                                  "Tempelhof-Schöneberg", "Neukölln", "Reinickendorf")] + west).buffer(0)
eb = unary_union([bz[k] for k in ("Pankow", "Treptow-Köpenick", "Marzahn-Hellersdorf",
                                  "Lichtenberg")] + east).buffer(0)
print(f"West {wb.area * kx * ky:.1f} km2, East {eb.area * kx * ky:.1f} km2")
json.dump({"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"name": "West-Berlin"}, "geometry": mapping(wb)},
    {"type": "Feature", "properties": {"name": "Ost-Berlin"}, "geometry": mapping(eb)}]},
    open(os.path.join(GEO, "berlin_west_ost.geojson"), "w"))

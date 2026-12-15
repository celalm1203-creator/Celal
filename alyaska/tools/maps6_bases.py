"""Base maps for Teil 6 (supply route, Rezanov, California, gold rush)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_alaska as M

SPEC = {
    "supply": ("supply", -178, 62, -5.5e6, 3.3e6, -2.45e6, 2.5e6, 6300, 5, "50m"),     # Irkutsk .. Okhotsk .. Sitka
    "world6": ("world6", 125, 70, -6.0e6, 6.2e6, -2.5e6, 4.36e6, 6400, 5, "50m"),     # Rome .. Siberia .. California
    "westcoast": ("westcoast", -128, 47, -2.6e6, 3.0e6, -1.9e6, 1.75e6, 5600, 6, "50m"),  # Sitka .. San Diego
    "calif": ("calif", -122.0, 38.6, -2.67e5, 2.67e5, -1.7e5, 1.3e5, 3840, 8, "10m"),  # SF bay, Fort Ross, Coloma
    "northam": ("northam", -112, 50, -4.2e6, 4.0e6, -3.7e6, 3.3e6, 6000, 5, "50m"),  # Alaska .. Atlantic .. Mexico (Teil 7)
    "europe": ("europe", 30, 50, -2.9e6, 2.9e6, -1.65e6, 1.6e6, 5600, 5, "50m"),   # Crimean war (Teil 8)
    "petro": ("petro", 158.62, 52.97, -4.2e4, 4.2e4, -2.4e4, 2.3e4, 3840, 11, "10m"),  # Avacha bay, Petropavlovsk
    "atlantic": ("atlantic", -25, 50, -5.0e6, 4.0e6, -2.0e6, 3.06e6, 6000, 5, "50m"),  # St Petersburg .. Washington (Teil 9)
    "seward": ("seward", -95, 48, -6.75e6, 6.75e6, -4.2e6, 3.4e6, 6400, 5, "50m"),   # Alaska .. Greenland .. Caribbean
    "diomede": ("diomede", -169.0, 65.77, -1.5e4, 1.5e4, -8.4e3, 8.5e3, 3840, 13, "10m"),  # Big / Little Diomede
    "america": ("america", -100, 35, -3.6e6, 3.6e6, -3.05e6, 1.9e6, 5600, 5, "50m"),  # USA .. Panama
}


class NorthBase(M.Base):
    """for the hemisphere view: all northern land, no longitude clip (it cut Greenland)"""

    def land_polys(self):
        if hasattr(self, "_lp"):
            return self._lp
        clip = M.box(-180, 2, 180, 89.5)
        out = []
        for g in M.countries(self.res).values():
            if not g.intersects(clip):
                continue
            for p in M.polys(g.intersection(clip).buffer(0)):
                q = self.geom_px(p)
                if q.is_valid and not q.is_empty:
                    out.append(q)
        self._lp = out
        return out


class DemBase(M.Base):
    """for close-up harbour maps: the coastline is traced from the elevation tiles (Natural Earth is too coarse)"""

    def land_polys(self):
        if hasattr(self, "_lp"):
            return self._lp
        import numpy as np
        from skimage import measure
        from scipy.ndimage import gaussian_filter
        k = 3
        w, h = self.w // k, self.h // k
        xs = self.x0 + (np.arange(w) + 0.5) * self.mpp * k
        ys = self.y1 - (np.arange(h) + 0.5) * self.mpp * k
        lon, lat = self.inv.transform(*np.meshgrid(xs, ys))
        dem = M.dem_sample(lon, lat, self.z)
        m = gaussian_filter((dem > 0.5).astype(float), 1.6)
        mp = np.pad(m, 1)
        lands, holes = [], []
        for c in measure.find_contours(mp, 0.5):
            if len(c) < 8:
                continue
            pts = [((x - 1 + 0.5) * k, (y - 1 + 0.5) * k) for y, x in c]
            poly = M.Polygon(pts).buffer(0)
            if poly.is_empty or poly.area < 40 * k * k:
                continue
            q = poly.representative_point()
            yy, xx = int(q.y / k), int(q.x / k)
            if m[min(h - 1, yy), min(w - 1, xx)] > 0.5:
                lands.append(poly)
            elif poly.area > 6000:
                holes.append(poly)
        from shapely.ops import unary_union
        g = unary_union(lands)
        if holes:
            g = g.difference(unary_union(holes))
        op = getattr(self, "opening", 0)
        if op:
            g = g.buffer(-op).buffer(op)
        self._lp = [p for p in M.polys(g.buffer(0))]
        return self._lp


def B(key):
    if key not in M._B:
        n, lo, la, x0, x1, y0, y1, w, z, res = SPEC[key]
        cls = NorthBase if key == "world6" else DemBase if key in ("petro", "diomede") else M.Base
        if key == "diomede":
            cls = type("DioBase", (DemBase,), {"opening": 110})
        M._B[key] = cls(n, lo, la, x0, x1, y0, y1, w, z, res=res)
    return M._B[key]


if __name__ == "__main__":
    for k in sys.argv[1:] or SPEC:
        B(k)
        print("ok", k, flush=True)

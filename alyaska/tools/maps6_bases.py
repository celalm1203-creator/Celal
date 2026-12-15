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


def B(key):
    if key not in M._B:
        n, lo, la, x0, x1, y0, y1, w, z, res = SPEC[key]
        cls = NorthBase if key == "world6" else M.Base
        M._B[key] = cls(n, lo, la, x0, x1, y0, y1, w, z, res=res)
    return M._B[key]


if __name__ == "__main__":
    for k in sys.argv[1:] or SPEC:
        B(k)
        print("ok", k, flush=True)

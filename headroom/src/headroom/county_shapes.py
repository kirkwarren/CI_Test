"""Texas county outlines as SVG paths, from the us-atlas package (Census shapes, public domain).

Run:  python -m headroom.county_shapes path/to/counties-10m.json
"""
from __future__ import annotations

import json
import math
import sys

from .composition import ROOT

WIDTH = 640


def _simplify(pts: list, tol: float) -> list:
    """Douglas-Peucker; applied to shared arcs, so neighbouring counties still meet."""
    if len(pts) < 3:
        return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1e-9
    closed = n < 1e-6
    far, k = 0.0, 0
    for i in range(1, len(pts) - 1):
        px, py = pts[i]
        d = math.hypot(px - x0, py - y0) if closed else abs(dy * (px - x0) - dx * (py - y0)) / n
        if d > far:
            far, k = d, i
    if far <= tol:
        return [pts[0], pts[-1]]
    return _simplify(pts[:k + 1], tol)[:-1] + _simplify(pts[k:], tol)


def build(path: str, tol: float = 0.5) -> None:
    topo = json.load(open(path))
    (sx, sy), (tx, ty) = topo["transform"]["scale"], topo["transform"]["translate"]
    # Albers equal-area for Texas
    r = math.radians
    p1, p2, lat0, lon0 = r(27.5), r(35), r(31.25), r(-100)
    nn = (math.sin(p1) + math.sin(p2)) / 2
    c = math.cos(p1) ** 2 + 2 * nn * math.sin(p1)
    rho0 = math.sqrt(c - 2 * nn * math.sin(lat0)) / nn

    def project(lon, lat):
        rho = math.sqrt(c - 2 * nn * math.sin(r(lat))) / nn
        th = nn * (r(lon) - lon0)
        return rho * math.sin(th), -(rho0 - rho * math.cos(th))

    geoms = [g for g in topo["objects"]["counties"]["geometries"] if str(g["id"]).zfill(5).startswith("48")]
    used = set()

    def walk(a):
        if isinstance(a, int):
            used.add(a if a >= 0 else ~a)
        else:
            for x in a:
                walk(x)
    for g in geoms:
        walk(g["arcs"])
    arcs = {}
    for i in used:
        x = y = 0
        pts = []
        for ddx, ddy in topo["arcs"][i]:
            x += ddx; y += ddy
            pts.append(project(x * sx + tx, y * sy + ty))
        arcs[i] = pts
    xs = [p[0] for a in arcs.values() for p in a]; ys = [p[1] for a in arcs.values() for p in a]
    k = WIDTH / (max(xs) - min(xs))
    arcs = {i: _simplify([((x - min(xs)) * k, (y - min(ys)) * k) for x, y in a], tol) for i, a in arcs.items()}

    def ring(idx):
        pts = []
        for i in idx:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += a if not pts else a[1:]
        return pts
    out = []
    for g in geoms:
        polys = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"]
        rings = [ring(rr) for poly in polys for rr in poly]
        big = max(rings, key=lambda q: abs(sum(q[i][0] * q[i - 1][1] - q[i - 1][0] * q[i][1] for i in range(len(q)))))
        d = "".join("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in q) + "Z" for q in rings if len(q) > 3)
        out.append({"name": g["properties"]["name"], "d": d, "cx": round(sum(p[0] for p in big) / len(big), 1), "cy": round(sum(p[1] for p in big) / len(big), 1)})
    height = round((max(ys) - min(ys)) * k, 1)
    p = ROOT / "site" / "counties.json"
    p.write_text(json.dumps({"width": WIDTH, "height": height, "counties": out}, separators=(",", ":")))
    print(len(out), "counties", p.stat().st_size // 1000, "KB", WIDTH, height)


if __name__ == "__main__":
    build(sys.argv[1])

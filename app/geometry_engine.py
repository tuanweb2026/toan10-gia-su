"""Exact Euclidean & Coordinate Geometry Engine for Toán 10 Tutor.

Resolves declarative constructions (on_circle, midpoint, foot, intersect,
circumcenter, centroid, incenter, vector_add) to exact floating-point coordinates
so altitudes are truly 90°, intersections are exact, and cyclic points lie on circles.
"""
from __future__ import annotations

import math
from typing import Any


def _dist(p1: tuple[float, float], p2: tuple[float, float]) -> float:
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def _foot_of_perp(
    p: tuple[float, float], a: tuple[float, float], b: tuple[float, float]
) -> tuple[float, float]:
    dx, dy = b[0] - a[0], b[1] - a[1]
    denom = dx * dx + dy * dy
    if denom < 1e-12:
        return a
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / denom
    return (a[0] + t * dx, a[1] + t * dy)


def _line_intersect(
    a1: tuple[float, float],
    a2: tuple[float, float],
    b1: tuple[float, float],
    b2: tuple[float, float],
) -> tuple[float, float] | None:
    x1, y1 = a1
    x2, y2 = a2
    x3, y3 = b1
    x4, y4 = b2
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-12:
        return None
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denom
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denom
    return (px, py)


def _circumcenter(
    a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]
) -> tuple[float, float] | None:
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return None
    a2 = ax * ax + ay * ay
    b2 = bx * bx + by * by
    c2 = cx * cx + cy * cy
    ux = (a2 * (by - cy) + b2 * (cy - ay) + c2 * (ay - by)) / d
    uy = (a2 * (cx - bx) + b2 * (ax - cx) + c2 * (bx - ax)) / d
    return (ux, uy)


def _incenter(
    a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]
) -> tuple[float, float]:
    la = _dist(b, c)
    lb = _dist(a, c)
    lc = _dist(a, b)
    s = la + lb + lc
    if s < 1e-12:
        return a
    return ((la * a[0] + lb * b[0] + lc * c[0]) / s, (la * a[1] + lb * b[1] + lc * c[1]) / s)


def resolve_diagram(raw: dict[str, Any] | None) -> dict[str, Any] | None:
    """Resolve construction operations and sanitize diagram spec."""
    if not isinstance(raw, dict):
        return None

    def _num(v: Any, default: float = 0.0) -> float:
        try:
            f = float(v)
            if f != f or abs(f) > 1e5:
                return default
            return round(f, 4)
        except (TypeError, ValueError):
            return default

    def _step(v: Any) -> int:
        try:
            return max(1, min(10, int(v)))
        except (TypeError, ValueError):
            return 1

    coords: dict[str, tuple[float, float]] = {}
    points_out: list[dict[str, Any]] = []

    for p in raw.get("points") or []:
        if not isinstance(p, dict) or not p.get("id"):
            continue
        pid = str(p["id"]).strip()[:20]
        op = str(p.get("op") or "").strip().lower()
        xy: tuple[float, float] | None = None

        if op == "on_circle":
            center_id = str(p.get("center") or "")
            cx, cy = coords.get(center_id, (_num(p.get("cx")), _num(p.get("cy"))))
            r = _num(p.get("r"), 4.0)
            deg = _num(p.get("deg"), 0.0)
            rad = math.radians(deg)
            xy = (cx + r * math.cos(rad), cy + r * math.sin(rad))
        elif op == "midpoint":
            refs = p.get("of") or []
            if len(refs) >= 2 and refs[0] in coords and refs[1] in coords:
                p1, p2 = coords[refs[0]], coords[refs[1]]
                xy = ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)
        elif op == "foot":
            src = str(p.get("from") or "")
            onto = p.get("onto") or []
            if src in coords and len(onto) >= 2 and onto[0] in coords and onto[1] in coords:
                xy = _foot_of_perp(coords[src], coords[onto[0]], coords[onto[1]])
        elif op == "intersect":
            l1 = p.get("line1") or []
            l2 = p.get("line2") or []
            if (
                len(l1) >= 2
                and len(l2) >= 2
                and l1[0] in coords
                and l1[1] in coords
                and l2[0] in coords
                and l2[1] in coords
            ):
                xy = _line_intersect(coords[l1[0]], coords[l1[1]], coords[l2[0]], coords[l2[1]])
        elif op == "circumcenter":
            refs = p.get("of") or []
            if len(refs) >= 3 and all(r in coords for r in refs[:3]):
                xy = _circumcenter(coords[refs[0]], coords[refs[1]], coords[refs[2]])
        elif op == "centroid":
            refs = p.get("of") or []
            if len(refs) >= 3 and all(r in coords for r in refs[:3]):
                p1, p2, p3 = coords[refs[0]], coords[refs[1]], coords[refs[2]]
                xy = ((p1[0] + p2[0] + p3[0]) / 3.0, (p1[1] + p2[1] + p3[1]) / 3.0)
        elif op == "incenter":
            refs = p.get("of") or []
            if len(refs) >= 3 and all(r in coords for r in refs[:3]):
                xy = _incenter(coords[refs[0]], coords[refs[1]], coords[refs[2]])

        if xy is None:
            xy = (_num(p.get("x")), _num(p.get("y")))

        coords[pid] = (round(xy[0], 4), round(xy[1], 4))
        points_out.append(
            {
                "id": pid,
                "x": coords[pid][0],
                "y": coords[pid][1],
                "label": str(p.get("label") if p.get("label") is not None else pid)[:32],
                "color": str(p.get("color") or "primary"),
                "hide_dot": bool(p.get("hide_dot", False)),
                "step": _step(p.get("step", 1)),
            }
        )

    circles_out: list[dict[str, Any]] = []
    for c in raw.get("circles") or []:
        if not isinstance(c, dict):
            continue
        cx, cy, r = _num(c.get("cx")), _num(c.get("cy")), _num(c.get("r"), 0.0)
        center_id = str(c.get("center") or "").strip()
        through_id = str(c.get("through") or "").strip()
        through_3 = c.get("through_points") or []
        if len(through_3) >= 3 and all(pid in coords for pid in through_3[:3]):
            cc = _circumcenter(coords[through_3[0]], coords[through_3[1]], coords[through_3[2]])
            if cc:
                cx, cy = cc
                r = _dist(cc, coords[through_3[0]])
        else:
            if center_id and center_id in coords:
                cx, cy = coords[center_id]
            if through_id and through_id in coords:
                r = _dist((cx, cy), coords[through_id])
        if r > 1e-6:
            circles_out.append(
                {
                    "cx": round(cx, 4),
                    "cy": round(cy, 4),
                    "r": round(r, 4),
                    "style": "dashed" if c.get("style") == "dashed" else "solid",
                    "color": str(c.get("color") or "blue"),
                    "label": str(c.get("label") or "")[:32],
                    "step": _step(c.get("step", 1)),
                }
            )

    segments_out = []
    for s in raw.get("segments") or []:
        if isinstance(s, dict) and s.get("from") in coords and s.get("to") in coords:
            segments_out.append(
                {
                    "from": str(s["from"]),
                    "to": str(s["to"]),
                    "style": "dashed" if s.get("style") == "dashed" else "solid",
                    "color": str(s.get("color") or "primary"),
                    "label": str(s.get("label") or "")[:40],
                    "ticks": int(s.get("ticks") or 0) if str(s.get("ticks") or "0").isdigit() else 0,
                    "step": _step(s.get("step", 1)),
                }
            )

    vectors_out = []
    for v in raw.get("vectors") or []:
        if isinstance(v, dict) and v.get("from") in coords and v.get("to") in coords:
            vectors_out.append(
                {
                    "from": str(v["from"]),
                    "to": str(v["to"]),
                    "color": str(v.get("color") or "blue"),
                    "label": str(v.get("label") or "")[:40],
                    "step": _step(v.get("step", 1)),
                }
            )

    polygons_out = []
    for poly in raw.get("polygons") or []:
        if isinstance(poly, dict) and isinstance(poly.get("points"), list):
            pts = [str(pid) for pid in poly["points"] if str(pid) in coords]
            if len(pts) >= 3:
                polygons_out.append(
                    {
                        "points": pts,
                        "color": str(poly.get("color") or "accent"),
                        "step": _step(poly.get("step", 1)),
                    }
                )

    angles_out = []
    for a in raw.get("angles") or []:
        if (
            isinstance(a, dict)
            and a.get("at") in coords
            and a.get("from") in coords
            and a.get("to") in coords
        ):
            angles_out.append(
                {
                    "at": str(a["at"]),
                    "from": str(a["from"]),
                    "to": str(a["to"]),
                    "right": bool(a.get("right", False)),
                    "label": str(a.get("label") or "")[:20],
                    "color": str(a.get("color") or "accent"),
                    "step": _step(a.get("step", 1)),
                }
            )

    functions_out = []
    for fn in raw.get("functions") or []:
        if isinstance(fn, dict) and fn.get("expr"):
            functions_out.append(
                {
                    "expr": str(fn["expr"]).strip()[:120],
                    "x_min": _num(fn.get("x_min"), -6.0),
                    "x_max": _num(fn.get("x_max"), 6.0),
                    "color": str(fn.get("color") or "primary"),
                    "label": str(fn.get("label") or "")[:40],
                    "step": _step(fn.get("step", 1)),
                }
            )

    annotations_out = []
    for ann in raw.get("annotations") or []:
        if isinstance(ann, dict) and ann.get("text"):
            annotations_out.append(
                {
                    "x": _num(ann.get("x")),
                    "y": _num(ann.get("y")),
                    "text": str(ann["text"])[:60],
                    "color": str(ann.get("color") or "danger"),
                    "step": _step(ann.get("step", 1)),
                }
            )

    if not points_out and not circles_out and not functions_out:
        return None

    steps_out = []
    for st in raw.get("steps") or []:
        if isinstance(st, dict) and st.get("caption"):
            steps_out.append(
                {
                    "step": _step(st.get("step", len(steps_out) + 1)),
                    "caption": str(st["caption"])[:240],
                }
            )
    steps_out.sort(key=lambda x: x["step"])

    return {
        "title": str(raw.get("title") or "Hình minh họa từng bước")[:100],
        "show_axes": bool(raw.get("show_axes", False)),
        "steps": steps_out,
        "points": points_out,
        "segments": segments_out,
        "vectors": vectors_out,
        "polygons": polygons_out,
        "circles": circles_out,
        "angles": angles_out,
        "functions": functions_out,
        "annotations": annotations_out,
    }

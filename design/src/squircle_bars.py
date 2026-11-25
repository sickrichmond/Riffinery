"""Apple-style (continuous-curvature) bar ends for the Half Print mark.

Each end of a bar is half a superellipse |dx/a|^n + |dy/b|^n = 1 with n = 3:
  a = w/2 (fully round across the width), b = 1.6 * a (the curve eases 60 % further
  into the long straight side, the Figma "60 % smoothing" idea). Curvature is 0 where the
  cap meets the straight side, so there is no curvature jump like a circular arc has.
Output is a real SVG path made of cubic Beziers (Catmull-Rom through samples), usable as an
Android VectorDrawable pathData."""
import math

N, SMOOTH, STEPS = 3.0, 0.6, 12

def _cap(cx, cy, a, b, top):
    # points from left joint, over the tip, to right joint
    pts = []
    for i in range(2 * STEPS + 1):
        t = math.pi * i / (2 * STEPS)            # 0..pi
        c, s = -math.cos(t), math.sin(t)          # x from -1 to 1, y 0 -> 1 -> 0
        dx = a * math.copysign(abs(c) ** (2 / N), c)
        dy = b * abs(s) ** (2 / N)
        pts.append((cx + dx, cy - dy if top else cy + dy))
    return pts if top else pts[::-1]

def _cubics(pts):
    out = []
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f"C{c1[0]:.3f} {c1[1]:.3f} {c2[0]:.3f} {c2[1]:.3f} {p2[0]:.3f} {p2[1]:.3f}")
    return out

def bar_path_d(x, y, w, h):
    a = w / 2
    b = min((1 + SMOOTH) * a, h / 2)
    cx = x + a
    top = _cap(cx, y + b, a, b, True)           # left joint -> right joint
    bot = _cap(cx, y + h - b, a, b, False)      # right joint -> left joint
    d = [f"M{top[0][0]:.3f} {top[0][1]:.3f}"] + _cubics(top)
    d.append(f"L{bot[0][0]:.3f} {bot[0][1]:.3f}")
    d += _cubics(bot) + ["Z"]
    return " ".join(d)

def bar_path(x, y, w, h, fill="currentColor"):
    return f'<path d="{bar_path_d(x, y, w, h)}" fill="{fill}"/>'

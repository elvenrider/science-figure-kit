"""SVG 경로 원소 — 손으로 다듬은(또는 기출 물체를 추적한) 베지어 경로를 그림에 붙인다.

용도: 구름·세포·기관처럼 원·다각형으로는 어색한 유기적 모양, 일러스트 SVG(장기·동물·기구).
외부 패키지 없이 numpy·matplotlib만 쓴다(배포본 조건). 추적(potrace 등)은 작업장에서만 하고
결과 경로 문자열만 원소 파일에 넣는다.

    import svgshape as S
    shapes = S.load_svg(open("liver.svg").read())       # 또는 S.load_svg(문자열)
    S.place(cv, shapes, at=(2, 1), width=3, angle=20)   # 너비 3 cm, 가운데 (2,1)
    p = S.parse_path("M 0 0 C ...")                     # d 문자열 하나 → matplotlib Path

지원: 경로 명령 M L H V C S Q T Z(대·소문자), <g>/<path>의 transform(translate·scale·rotate·matrix),
fill·stroke·stroke-width(속성 또는 style). 호(A)·그라데이션·<circle> 등은 지원하지 않는다 —
그림 도구에서 '경로로 변환' 후 저장할 것. 색은 기본으로 회색조로 바꾼다(시험지 흑백).
"""
import re
import xml.etree.ElementTree as ET

import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path
from matplotlib.transforms import Affine2D

_TOKEN = re.compile(r"[A-Za-z]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_NARGS = dict(M=2, L=2, H=1, V=1, C=6, S=4, Q=4, T=2, Z=0)


def parse_path(d):
    """SVG d 문자열 → matplotlib Path (좌표는 SVG 그대로, y 아래쪽)."""
    toks = _TOKEN.findall(d)
    verts, codes = [], []
    cur = np.zeros(2); start = np.zeros(2); last_c = None; last_cmd = ""
    i, cmd = 0, None
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd.upper() == "A":
                raise ValueError("호 명령 A는 지원하지 않음 — 그림 도구에서 경로를 베지어로 변환")
            if cmd.upper() not in _NARGS:
                raise ValueError(f"모르는 경로 명령 {cmd}")
            if cmd.upper() == "Z":
                codes.append(Path.CLOSEPOLY); verts.append(start.copy())
                cur = start.copy(); last_c = None; last_cmd = "Z"
                continue
        if cmd is None:
            raise ValueError("경로가 명령 없이 시작함")
        n = _NARGS[cmd.upper()]
        a = np.array(toks[i:i + n], float); i += n
        rel = cmd.islower(); U = cmd.upper()
        if U == "M":
            p = cur + a if rel else a
            verts.append(p); codes.append(Path.MOVETO); cur = start = p; last_c = None
            cmd = "l" if rel else "L"                      # 이어지는 좌표는 L
        elif U in "LHV":
            if U == "L": p = cur + a if rel else a
            elif U == "H": p = np.array([cur[0] + a[0] if rel else a[0], cur[1]])
            else: p = np.array([cur[0], cur[1] + a[0] if rel else a[0]])
            verts.append(p); codes.append(Path.LINETO); cur = p; last_c = None
        elif U in "CS":
            pts = a.reshape(-1, 2) + (cur if rel else 0)
            if U == "S":
                c1 = 2 * cur - last_c if last_cmd in "CS" and last_c is not None else cur.copy()
                pts = np.vstack([c1, pts])
            verts += list(pts); codes += [Path.CURVE4] * 3
            last_c = pts[1]; cur = pts[2]
        elif U in "QT":
            pts = a.reshape(-1, 2) + (cur if rel else 0)
            if U == "T":
                c = 2 * cur - last_c if last_cmd in "QT" and last_c is not None else cur.copy()
                pts = np.vstack([c, pts])
            verts += list(pts); codes += [Path.CURVE3] * 2
            last_c = pts[0]; cur = pts[1]
        last_cmd = U
    return Path(np.array(verts, float), codes)


class Shape:
    """경로 하나와 그 모양새(fill·stroke는 색 문자열 또는 None, width는 SVG 단위)."""
    def __init__(self, path, fill="#000000", stroke=None, width=1.0):
        self.path, self.fill, self.stroke, self.width = path, fill, stroke, width


def _transform(s):
    m = Affine2D()
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in _TOKEN.findall(args)]
        if name == "translate": t = Affine2D().translate(v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale": t = Affine2D().scale(v[0], v[1] if len(v) > 1 else v[0])
        elif name == "rotate":
            t = Affine2D().rotate_deg_around(v[1], v[2], v[0]) if len(v) == 3 else Affine2D().rotate_deg(v[0])
        elif name == "matrix":
            a, b, c, d, e, f = v
            t = Affine2D(np.array([[a, c, e], [b, d, f], [0, 0, 1]]))
        else:
            raise ValueError(f"지원하지 않는 transform {name}")
        m = t + m                      # SVG: 왼쪽 것이 바깥(나중) 변환
    return m


def _style(el, inherit):
    st = dict(inherit)
    for k in ("fill", "stroke", "stroke-width"):
        if el.get(k) is not None: st[k] = el.get(k)
    for kv in (el.get("style") or "").split(";"):
        if ":" in kv:
            k, v = (x.strip() for x in kv.split(":", 1))
            if k in ("fill", "stroke", "stroke-width"): st[k] = v
    return st


def load_svg(text):
    """SVG 문서 문자열 → Shape 목록 (그리는 순서대로, 좌표는 SVG 단위·y 아래쪽)."""
    root = ET.fromstring(text)
    out = []

    def walk(el, m, st):
        tag = el.tag.split("}")[-1]
        m2 = _transform(el.get("transform")) + m
        st2 = _style(el, st)
        if tag == "path" and el.get("d"):
            fill = st2.get("fill", "#000000"); stroke = st2.get("stroke")
            out.append(Shape(parse_path(el.get("d")).transformed(m2),
                             None if fill == "none" else fill,
                             None if stroke in (None, "none") else stroke,
                             float(re.sub(r"[a-z]+$", "", st2.get("stroke-width", "1")))))
        for ch in el:
            walk(ch, m2, st2)
    walk(root, Affine2D(), {})
    return out


_NAMED = {"black": "#000000", "white": "#ffffff", "gray": "#808080", "grey": "#808080"}


def to_gray(c):
    """색 → 같은 밝기의 회색 (#rrggbb). none/None → None."""
    if c in (None, "none"): return None
    c = _NAMED.get(c.lower(), c)
    h = c.lstrip("#")
    if len(h) == 3: h = "".join(x * 2 for x in h)
    r, g, b = (int(h[k:k + 2], 16) for k in (0, 2, 4))
    y = round(0.299 * r + 0.587 * g + 0.114 * b)
    return "#%02x%02x%02x" % (y, y, y)


def _bounds(shapes):
    vs = np.vstack([s.path.vertices for s in shapes])
    return vs.min(0), vs.max(0)


def place(cv, shapes, at=(0, 0), width=1.0, angle=0.0, mirror=False, ref=None,
          fill=None, stroke=None, lw=None, gray=True, z=3):
    """Shape 목록을 캔버스에 붙인다.

    at: 가운데(cm) · width: 기준 상자 너비(cm) · angle: 반시계 회전(도) · mirror: 좌우 대칭
    ref: 크기·가운데의 기준이 되는 Shape 목록(여러 층을 따로 붙일 때 같은 틀 유지). 없으면 shapes.
    fill·stroke: 색 덮어쓰기(채움이 없는 경로는 비운 채) · lw: 선 굵기(pt). 없으면 core 기본 굵기
    gray: 원래 색을 회색조로. 반환: 추가한 PathPatch 목록.
    """
    from core import BASE
    lo, hi = _bounds(ref or shapes)
    c = (lo + hi) / 2; k = width / max(hi[0] - lo[0], 1e-12)
    T = (Affine2D().translate(-c[0], -c[1]).scale(k * (-1 if mirror else 1), -k)
         .rotate_deg(angle).translate(*at))
    out = []
    for s in shapes:
        fc = s.fill if fill is None or s.fill is None else fill
        ec = stroke or s.stroke or (cv.s["line"] if s.fill is None else None)
        if gray: fc, ec = to_gray(fc) if fc else fc, to_gray(ec) if ec else ec
        p = PathPatch(s.path.transformed(T), fc=fc or "none", ec=ec or "none",
                      lw=(lw or BASE["lw"]) * cv.k, zorder=z, joinstyle="round")
        cv.ax.add_patch(p); out.append(p)
    return out

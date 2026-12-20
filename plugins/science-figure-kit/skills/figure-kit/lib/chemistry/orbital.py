"""오비탈 — 전자 배치 상자(↑↓)와 오비탈 모양(s 구, p 아령) + 3축.

근거(확인): 평가원·학평 화학Ⅰ 2020~2027. 상자: 정사각형, p는 3칸이 붙어 있고 부껍질 사이는 띄움,
위에 1s·2s·2p(숫자 로마체, 문자 이탤릭), 왼쪽에 (가)(나). 화살표는 가는 선 + 작은 머리,
짝이면 ↑↓ 나란히. 모양: z 위, y 오른쪽, x 왼쪽 아래(사선) 축에 화살표와 이탤릭 축 이름,
s는 회색 음영 구, p는 축을 따라 두 물방울 꼴 음영 로브.

    from orbital import Boxes, Axes3, s, p
    Boxes(cv, [("1s", 2), ("2s", 2), ("2p", 3)], origin=(0, 0), row="(가)")   # 2p 3개 → 훈트 규칙(↑↑↑)
    Boxes(cv, [("2p", [2, 1, 0])], ...)             # 칸마다 직접
    ax = Axes3(cv, (3, 0), L=1.0); p(cv, ax, "z")   # p_z 오비탈
"""
import numpy as np
from matplotlib.patches import Polygon, Rectangle

import shade
from core import BASE, SERIF, unit


def _hund(n, k):
    if n > 2 * k:
        raise ValueError(f"전자 {n}개는 {k}칸에 못 들어감")
    out = [0] * k
    for i in range(n):
        out[i % k] += 1
    return out


class Boxes:
    def __init__(self, cv, spec, origin=(0, 0), size=0.45, gap=0.25, row=None, labels=True,
                 lw=None, head=0.07):
        self.size, self.gap = size, gap
        self.cells, self.fills = [], []
        self.n_up = self.n_down = 0
        x, y = origin; lw = (lw or BASE["lw"] * 0.7) * cv.k
        for name, fill in spec:
            k = 1 if name[-1] == "s" else 3 if name[-1] == "p" else 5 if name[-1] == "d" else None
            if k is None:
                raise ValueError(f"모르는 부껍질 '{name}'")
            fl = [fill] if (k == 1 and np.isscalar(fill)) else (_hund(fill, k) if np.isscalar(fill) else list(fill))
            if len(fl) != k or any(f < 0 or f > 2 for f in fl):
                raise ValueError(f"{name}: 칸 {k}개, 칸마다 0~2개")
            x0 = x
            for f in fl:
                cv.ax.add_patch(Rectangle((x, y), size, size, fc="white", ec=cv.s["line"], lw=lw, zorder=3))
                self.cells.append(((x, y), (x + size, y + size))); self.fills.append(f)
                self._arrows(cv, (x + size / 2, y), f, lw, head)
                x += size
            if labels:
                cv.text(((x0 + x) / 2, y + size + 0.12), rf"${name}$", va="bottom")
            x += gap
        if row:
            cv.panel((origin[0] - 0.32, y + size / 2), row)
        cv.add_obstacle([(origin[0], y), (x - gap, y + size)])

    def _arrows(self, cv, c, f, lw, head):
        h = self.size; dx = 0.075 if f == 2 else 0
        for i in range(f):
            xx = c[0] + (-dx if i == 0 else dx)
            up = i == 0
            p0, p1 = ((xx, c[1] + 0.15 * h), (xx, c[1] + 0.85 * h)) if up else \
                     ((xx, c[1] + 0.85 * h), (xx, c[1] + 0.15 * h))
            cv.arrow(p0, p1, color=cv.s["line"], lw=BASE["lw"] * 0.6, head=head)
            if up:
                self.n_up += 1
            else:
                self.n_down += 1


class Axes3:
    """x(왼쪽 아래 사선), y(오른쪽), z(위) 축. L: 양쪽 팔 길이(cm)."""

    def __init__(self, cv, origin=(0, 0), L=1.0, x_angle=225, x_scale=0.75, labels=True, z=2):
        self.o = np.asarray(origin, float); self.L = L
        self.e = {"x": x_scale * unit(x_angle), "y": np.array([1.0, 0]), "z": np.array([0, 1.0])}
        lw = BASE["lw"] * 0.7 * cv.k
        for k, e in self.e.items():
            a, b = self.o - e * L, self.o + e * L
            cv.arrow(a, b, color=cv.s["line"], lw=BASE["lw"] * 0.7, head=0.12, z=z)
            if labels:
                d = e / np.linalg.norm(e)
                off = {"x": (-0.1, -0.13), "y": (0.16, 0), "z": (0, 0.17)}[k]
                cv.text(b + np.array(off), rf"${k}$", size=BASE["fontsize"])
        self.zorder = z

    def P(self, v):
        """3차원 (x, y, z) → 그림 좌표."""
        v = np.asarray(v, float)
        return self.o + v[0] * self.e["x"] + v[1] * self.e["y"] + v[2] * self.e["z"]


def s(cv, ax, size=0.5, z=3):
    return shade.sphere(cv, ax.o, size, tone="mid", z=z)


def _lobe(size, n=60):
    """물방울 꼴 로브: 원점에서 뾰족, 축 방향으로 부풀어 둥글게 닫힘. 반환 (축 방향 거리, 반폭)."""
    t = np.linspace(0, np.pi, n)
    u = size * (1 - np.cos(t)) / 2
    w = 0.5 * size * np.sin(t) * np.sqrt((1 - np.cos(t)) / 2)
    return np.r_[u, u[::-1]], np.r_[w, -w[::-1]]


def p(cv, ax, axis="z", size=0.55, z=3):
    """p 오비탈 두 로브(축 양방향). 반환: 로브 Polygon 2개(음영 이미지의 클립 영역)."""
    e = ax.e[axis]; L = np.linalg.norm(e); d = e / L
    n = np.array([-d[1], d[0]])
    u, w = _lobe(size)
    lobes = []
    for sgn in (1, -1):
        pts = ax.o + np.outer(sgn * u * L, d) + np.outer(w, n)
        poly = Polygon(pts, closed=True, fc="none", ec="none", transform=cv.ax.transData)
        cv.ax.add_patch(poly)
        c = ax.o + sgn * d * size * L * 0.55
        im = shade.sphere(cv, c, size * 0.75, tone="mid", z=z)
        im.set_clip_path(poly)
        lobes.append(poly)
    return lobes

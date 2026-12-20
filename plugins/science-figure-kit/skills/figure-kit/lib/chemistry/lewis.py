"""전자점식(루이스 구조)과 구조식.

근거(확인): 평가원·학평 화학Ⅰ 2020~2027 — 원소 기호는 세리프 로마체, 결합선은 가는 실선(2중·3중은 평행선),
전자점식은 공유 전자쌍을 두 원자 사이 점 2개(결합축에 수직으로 나란히), 비공유 전자쌍은 기호 위·아래·
왼·오른쪽에 점 2개, 이온은 [ ]와 오른쪽 위 전하.

    from lewis import Molecule
    m = Molecule({"N": (0, 0), "H1": (1, 0), "H2": (-1, 0), "H3": (0, -1)},     # 격자 좌표(칸)
                 bonds=[("N", "H1"), ("N", "H2"), ("N", "H3")],
                 lone={"N": ["up"]}, style="line", origin=(2, 1), unit=0.6)
    m.draw(cv)          # 이름 뒤 숫자는 지움(H1 → H). labels={...}로 직접 지정 가능
    style="dot": 결합을 점으로(전자점식). charge="-": 전체를 [ ]로 감싸고 전하.
"""
import re

import numpy as np
from matplotlib.patches import Circle

from core import BASE

DIRS = {"up": (0, 1), "down": (0, -1), "left": (-1, 0), "right": (1, 0)}
DOT_R = 0.026
PAIR_SEP = 0.085        # 쌍 두 점 사이(cm)
LONE_GAP = 0.215        # 기호 중심 → 비공유 쌍(cm)
BOND_GAP = 0.16         # 기호 중심 → 결합선 끝(cm)


class Molecule:
    def __init__(self, atoms, bonds=(), lone=None, single=None, style="line", labels=None,
                 origin=(0, 0), unit=0.6, charge=None, size=None):
        self.unit, self.origin = unit, np.asarray(origin, float)
        self.pos = {k: self.origin + unit * np.asarray(v, float) for k, v in atoms.items()}
        self.labels = {k: re.sub(r"\d+$", "", k) for k in atoms}
        self.labels.update(labels or {})
        self.bonds = [(b[0], b[1], b[2] if len(b) > 2 else 1) for b in bonds]
        self.lone, self.single = lone or {}, single or {}
        if style not in ("line", "dot"):
            raise ValueError("style은 'line' 또는 'dot'")
        self.style, self.charge, self.size = style, charge, size
        self.bond_lines, self.bond_dots, self.lone_dots = [], [], []

    def _dot(self, cv, p, z):
        cv.ax.add_patch(Circle(p, DOT_R * cv.k, fc=cv.s["line"], ec="none", zorder=z))

    def draw(self, cv, z=5):
        lw = BASE["lw"] * 0.75 * cv.k
        for a, b, k in self.bonds:
            pa, pb = self.pos[a], self.pos[b]
            e = (pb - pa) / np.linalg.norm(pb - pa); n = np.array([-e[1], e[0]])
            if self.style == "line":
                for t in (np.arange(k) - (k - 1) / 2) * 0.06:
                    s0, s1 = pa + e * BOND_GAP + n * t, pb - e * BOND_GAP + n * t
                    cv.ax.plot([s0[0], s1[0]], [s0[1], s1[1]], color=cv.s["line"], lw=lw,
                               zorder=z, solid_capstyle="butt")
                    self.bond_lines.append((s0, s1)); cv.add_obstacle([s0, s1])
            else:
                m = (pa + pb) / 2
                for t in (np.arange(k) - (k - 1) / 2) * PAIR_SEP:
                    for u in (-0.5, 0.5):
                        p = m + e * t + n * u * PAIR_SEP
                        self._dot(cv, p, z); self.bond_dots.append(p)
        for name, ds in self.lone.items():
            for d in ds:
                d = np.asarray(DIRS[d], float); n = np.array([-d[1], d[0]])
                for u in (-0.5, 0.5):
                    p = self.pos[name] + d * LONE_GAP + n * u * PAIR_SEP
                    self._dot(cv, p, z); self.lone_dots.append(p)
        for name, ds in self.single.items():
            for d in ds:
                p = self.pos[name] + np.asarray(DIRS[d], float) * LONE_GAP
                self._dot(cv, p, z); self.lone_dots.append(p)
        for k, p in self.pos.items():
            cv.name(p, self.labels[k], size=self.size, z=z + 1)
        if self.charge:
            P = np.array(list(self.pos.values()))
            lo, hi = P.min(0) - 0.32, P.max(0) + 0.32
            (x0, y0), (x1, y1), t = lo, hi, 0.06
            for xs in ([x0 + t, x0, x0, x0 + t], [x1 - t, x1, x1, x1 - t]):
                cv.ax.plot(xs, [y0, y0, y1, y1], color=cv.s["line"], lw=lw * 1.2, zorder=z)
            cv.text((x1 + 0.03, y1), "$" + str(self.charge).replace("+", "{+}").replace("-", "{-}") + "$", ha="left", va="center", size=BASE["fontsize"] * 0.8)
        return self

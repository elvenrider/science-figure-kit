"""공-막대 분자 모형 — 3차원 원자 좌표를 정사영해 음영 구(원자)와 막대(결합)로 그린다.

근거(확인): 학평 화학Ⅰ 2021 4월·7월 등 (탄소 짙은 회색, 수소 흰색, 산소 연회색 음영 구,
막대는 연회색, 앞쪽 원자가 뒤 원자·막대를 가림, 범례 '○ 수소 ● 탄소 ◎ 산소').

    from ballstick import Model, tetrahedral
    v = tetrahedral(0.55)
    m = Model({"C": (0, 0, 0), **{f"H{i}": v[i] for i in range(4)}},
              bonds=[("C", f"H{i}") for i in range(4)], center=(2, 2), view=(15, -25))
    m.draw(cv)          # kinds 기본: 이름 앞 글자(H1 → H)
"""
import re

import numpy as np
from matplotlib.patches import Polygon

import shade
from core import BASE

RADIUS = {"H": 0.11, "C": 0.17, "N": 0.165, "O": 0.16, "Cl": 0.19, "F": 0.15}
TONE = {"H": "white", "C": "dark", "N": "mid", "O": "light", "Cl": "light", "F": "light"}
STICK = "#d9d9d9"


def tetrahedral(L=1.0):
    v = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float)
    return L * v / np.sqrt(3)


def _rot(elev, azim):
    a, e = np.radians(azim), np.radians(elev)
    Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    return Rx @ Rz


class Model:
    """atoms: {이름: (x, y, z)} cm (z가 보는 사람 쪽). view=(elev, azim) 도 — 그림 회전."""

    def __init__(self, atoms, bonds=(), kinds=None, center=(0, 0), view=(0, 0), scale=1.0, stick_w=0.06):
        R = _rot(*view)
        self.p3 = {k: R @ (scale * np.asarray(v, float)) for k, v in atoms.items()}
        self.kinds = {k: re.match(r"[A-Z][a-z]?", k).group(0) for k in atoms}
        self.kinds.update(kinds or {})
        self.bonds, self.c, self.stick_w = list(bonds), np.asarray(center, float), stick_w
        self.zorders = {}

    def P(self, k):
        return self.c + self.p3[k][:2]

    def draw(self, cv, z0=3.0):
        depth = {k: v[2] for k, v in self.p3.items()}
        lo, hi = min(depth.values()), max(depth.values())
        zz = lambda d: z0 + (d - lo) / ((hi - lo) or 1) * 1.5
        for k in self.p3:
            el = self.kinds[k]; self.zorders[k] = zz(depth[k]) + 0.02
            shade.sphere(cv, self.P(k), RADIUS.get(el, 0.15), tone=TONE.get(el, "light"),
                         edge=True, z=self.zorders[k])
        for a, b in self.bonds:
            pa, pb = self.P(a), self.P(b); d = pb - pa
            if np.linalg.norm(d) < 1e-9:
                continue
            n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * self.stick_w / 2
            q = Polygon([pa + n, pb + n, pb - n, pa - n], fc=STICK, ec=cv.s["line"],
                        lw=BASE["lw"] * 0.45 * cv.k, zorder=min(zz(depth[a]), zz(depth[b])) - 0.01)   # 막대는 두 원자 뒤
            cv.ax.add_patch(q)
        return self

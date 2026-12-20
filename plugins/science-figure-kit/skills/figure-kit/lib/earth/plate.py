"""판 경계 단면 — 섭입대(해양판이 대륙판 아래로), 판 이동 화살표.

근거(확인): 학평 2025 3월 지구과학Ⅰ (해양 지각 짙은 회색 얇은 띠 + 그 아래 암석권 연회색,
해구에서 비스듬히 내려감, 대륙 지각은 점 무늬, 판 이동 방향은 굵은 검은 화살표, 범례 상자).
마그마 생성 부분·화산 모양은 문항마다 달라 넣지 않았다 — 필요하면 svgshape/직접.

    from plate import Subduction
    s = Subduction((0, 0), width=6, depth=2.5, trench=3.0, dip=35); s.draw(cv)
"""
import numpy as np
from matplotlib.patches import Polygon

import strata
from core import BASE

CRUST = "#7f7f7f"; LITHO = "#cccccc"


class Subduction:
    def __init__(self, origin, width=6.0, depth=2.5, trench=3.0, dip=35, crust=0.07, litho=0.35,
                 cont_thick=0.8, surface=None):
        self.o = np.asarray(origin, float); self.W, self.D = width, depth
        self.trench, self.dip, self.crust, self.litho, self.cont = trench, dip, crust, litho, cont_thick
        self.top = self.o[1] + depth if surface is None else surface
        # 해양판 윗면: 왼쪽 평탄 → 해구에서 부드럽게 꺾여 dip로 내려감
        x = np.linspace(self.o[0], self.o[0] + width, 200)
        t = np.tan(np.radians(dip)); xr = self.o[0] + trench
        bend = 0.35
        y = np.where(x <= xr, 0.0, -t * ((x - xr) - bend / 2 * (1 - np.exp(-(x - xr) / bend * 2)) ))
        y = np.minimum(y, 0.0)
        self.slab_top = list(zip(x, self.top - self.cont * 0 + y))

    def draw(self, cv, z=3):
        lw = BASE["lw"] * 0.7 * cv.k
        S = np.asarray(self.slab_top); x, y = S.T
        d = np.gradient(y, x); n = np.c_[d, -np.ones_like(d)]; n /= np.linalg.norm(n, axis=1)[:, None]
        c_bot = S + n * self.crust
        l_bot = S + n * (self.crust + self.litho)
        yb = self.o[1]
        keep = lambda P: np.c_[P[:, 0], np.maximum(P[:, 1], yb)]
        cv.ax.add_patch(Polygon(np.r_[keep(c_bot), keep(l_bot)[::-1]], fc=LITHO, ec=cv.s["line"], lw=lw, zorder=z))
        cv.ax.add_patch(Polygon(np.r_[keep(S), keep(c_bot)[::-1]], fc=CRUST, ec=cv.s["line"], lw=lw, zorder=z + 0.1))
        # 대륙 지각(해구 오른쪽, 점 무늬)
        xr = self.o[0] + self.trench
        m = x >= xr + 0.25
        cont = np.r_[[(xr + 0.25, self.top)], [(x[-1], self.top + 0.12)],
                     list(zip(x[m][::-1], np.maximum(S[m][::-1, 1], self.top - self.cont)))]
        strata.fill(cv, cont, "sandstone", z=z + 0.2, spacing=0.09)
        cv.ax.add_patch(Polygon(cont, fc="none", ec=cv.s["line"], lw=lw, zorder=z + 0.3))
        cv.add_obstacle(S)
        return self

    def motion(self, cv, at, d=(1, 0), length=0.6):
        at = np.asarray(at, float); d = np.asarray(d, float) / np.linalg.norm(d)
        cv.arrow(at, at + d * length, color=cv.s["line"], lw=BASE["lw"] * 2.0, head=0.16)

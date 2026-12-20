"""수용액 비커·네모 용기·피스톤 용기·원형 용기 (옆에서 본 평면 그림).

근거(확인): 평가원 2021 수능·6월 화학Ⅰ(비커: 굵은 벽, 위 끝이 바깥으로 말린 입구, 둥근 바닥 모서리,
용액은 연회색 #eeeeee + 수면 가는 선, 글자는 용액 위 빈 곳에 쓰고 가는 지시선을 용액으로 내림),
2022 6월(피스톤 용기: 굵은 U자 벽, 회색 피스톤 막대, '피스톤' 지시선), 원형 용기(굵은 원 + 안 글자).

    from vessel import Beaker, Box, PistonVessel, round_vessel
    b = Beaker((0, 0), w=2.0, h=2.2, level=0.25); b.draw(cv)
    b.label(cv, [r"$a$ M  NaOH$(aq)$", "20 mL"])      # 글자 + 지시선
    v = PistonVessel((4, 0), w=2.2, h=2.6, piston=2.2); v.draw(cv); v.text(cv, ["A$(g)$  $w$ g", "15$V$ L"])
"""
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from core import BASE

LIQUID = "#eeeeee"     # 기출 실측 밝기 238
WALL_LW = 1.4          # pt — 기출: 용기 벽은 다른 선보다 굵다
PISTON = "#a6a6a6"


class _Vessel:
    def text(self, cv, lines, y=None, dy=0.4, size=None, x=None):
        """용기 안 가운데에 여러 줄 글자(위에서 아래로). 반환: 마지막 줄의 아래 y."""
        x = self.cx if x is None else x
        y = (self.y0 + self.h * 0.62) if y is None else y
        for i, s in enumerate(lines):
            cv.text((x, y - i * dy), s, size=size)
        return y - (len(lines) - 1) * dy - 0.15


class Beaker(_Vessel):
    def __init__(self, bottom, w=2.0, h=2.2, level=0.3, lip=0.09, r=0.18, liquid=LIQUID):
        self.cx, self.y0 = bottom; self.w, self.h, self.level = w, h, level
        self.lip, self.r, self.liquid = lip, r, liquid
        self.inner = (self.cx - w / 2, self.cx + w / 2)
        self.liquid_top = level * h

    def _outline(self, n=12):
        x0, x1 = self.inner; y0, r = self.y0, self.r; top = y0 + self.h
        a = np.linspace(np.pi, 1.5 * np.pi, n); b = np.linspace(1.5 * np.pi, 2 * np.pi, n)
        L = np.r_[[[x0 - self.lip, top + self.lip * 0.6], [x0, top - self.lip * 0.4]],
                  np.c_[x0 + r + r * np.cos(a), y0 + r + r * np.sin(a)],
                  np.c_[x1 - r + r * np.cos(b), y0 + r + r * np.sin(b)],
                  [[x1, top - self.lip * 0.4], [x1 + self.lip, top + self.lip * 0.6]]]
        return L

    def draw(self, cv, z=3):
        L = self._outline()
        if self.level > 0:
            yl = self.y0 + self.liquid_top
            inside = L[1:-1]; m = inside[:, 1] <= yl
            poly = np.r_[[[self.inner[0], yl]], inside[m], [[self.inner[1], yl]]]
            cv.ax.add_patch(Polygon(poly, closed=True, fc=self.liquid, ec="none", zorder=z - 0.2))
            cv.ax.plot(self.inner, [yl, yl], color=cv.s["line"], lw=BASE["lw"] * 0.6 * cv.k, zorder=z - 0.1)
        cv.ax.plot(L[:, 0], L[:, 1], color=cv.s["line"], lw=WALL_LW * cv.k, zorder=z,
                   solid_joinstyle="round", solid_capstyle="round")
        cv.add_obstacle(L)
        return self

    def label(self, cv, lines, dy=0.4, size=None):
        """용액 이름(여러 줄)을 수면 위에 쓰고 가는 지시선을 용액 안으로 내린다(기출 방식)."""
        yl = self.y0 + self.liquid_top
        y_last = yl + 0.35
        y_first = y_last + (len(lines) - 1) * dy
        bottom = self.text(cv, lines, y=y_first, dy=dy, size=size)
        y_end = self.y0 + max(self.liquid_top * 0.45, 0.06)
        cv.ax.plot([self.cx, self.cx], [bottom, y_end], color=cv.s["line"],
                   lw=BASE["lw"] * 0.5 * cv.k, zorder=4)


class Box(Beaker):
    """네모 용기(입구 말림 없음, 모서리 각짐)."""
    def __init__(self, bottom, w=2.0, h=2.0, level=0.3, liquid=LIQUID, closed=False):
        super().__init__(bottom, w, h, level, lip=0, r=0.0001, liquid=liquid); self.closed = closed

    def _outline(self, n=2):
        x0, x1 = self.inner; y0, top = self.y0, self.y0 + self.h
        L = np.array([[x0, top], [x0, top], [x0, y0], [x1, y0], [x1, top], [x1, top]])
        return np.r_[L, [[x0, top]]] if self.closed else L


class PistonVessel(_Vessel):
    def __init__(self, bottom, w=2.2, h=2.6, piston=2.2, thick=0.07, label="피스톤"):
        self.cx, self.y0 = bottom; self.w, self.h = w, h
        self.piston, self.thick, self.label_text = piston, thick, label
        self.piston_patch = None

    def draw(self, cv, z=3, show_label=True):
        x0, x1 = self.cx - self.w / 2, self.cx + self.w / 2; y0 = self.y0
        L = np.array([[x0, y0 + self.h], [x0, y0], [x1, y0], [x1, y0 + self.h]])
        cv.ax.plot(L[:, 0], L[:, 1], color=cv.s["line"], lw=WALL_LW * cv.k, zorder=z, solid_joinstyle="miter")
        self.piston_patch = Rectangle((x0, y0 + self.piston), self.w, self.thick, fc=PISTON,
                                      ec=cv.s["line"], lw=BASE["lw"] * 0.5 * cv.k, zorder=z + 0.1)
        # 기준: bottom y0=0일 때 get_y() == piston
        self.piston_patch.set_y(y0 + self.piston)
        cv.ax.add_patch(self.piston_patch); cv.add_obstacle(L)
        if show_label and self.label_text:
            p = (self.cx - self.w * 0.2, y0 + self.piston + self.thick / 2)
            q = (self.cx - self.w * 0.05, y0 + self.piston + 0.3)
            cv.ax.plot([p[0], q[0]], [p[1], q[1]], color=cv.s["line"], lw=BASE["lw"] * 0.5 * cv.k, zorder=z + 0.2)
            cv.text((q[0] + 0.03, q[1] + 0.02), self.label_text, ha="left", va="bottom",
                    size=BASE["fontsize"] * 0.85)
        return self

    def text(self, cv, lines, y=None, dy=0.42, size=None, x=None):
        y = (self.y0 + self.piston - 0.35) if y is None else y
        return super().text(cv, lines, y=y, dy=dy, size=size, x=x)


def round_vessel(cv, c, r=0.9, lines=(), dy=0.33, z=3):
    """원형 용기(굵은 원 + 가운데 글자 줄)."""
    cv.ax.add_patch(Circle(c, r, fc="white", ec=cv.s["line"], lw=WALL_LW * 1.3 * cv.k, zorder=z))
    y = c[1] + (len(lines) - 1) * dy / 2
    for i, s in enumerate(lines):
        cv.text((c[0], y - i * dy), s)

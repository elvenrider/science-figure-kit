"""근육 원섬유 마디(근절) — Z선 사이 액틴(가는 선)·마이오신(굵은 선)·M선, 길이 X 치수, 구간 ㉠㉡㉢.

근거(확인): 학평 2022 3월·4월 생명과학Ⅰ (굵은 Z선 두 개, 위·아래 가는 테두리, 가운데 M선, 마이오신은
가운데 굵은 막대 줄, 액틴은 양쪽 Z선에서 가운데로 뻗은 가는 선, 위에 X 치수선, 아래 구간 괄호).

    from sarcomere import Sarcomere
    s = Sarcomere((0, 0), length=4.0, A=1.6, H=0.4, rows=3)   # A: 마이오신 길이(A대), H: H대
    s.draw(cv); s.dim(cv, "X")                                  # 위 치수선
    s.bracket(cv, -2.0, -0.8, "㉠")                             # 아래 구간 표시
"""
import numpy as np

from core import BASE


class Sarcomere:
    def __init__(self, center, length=4.0, A=1.6, H=0.4, rows=3, height=0.8, m_line=True):
        if not (0 <= H <= A <= length):
            raise ValueError("0 ≤ H ≤ A ≤ length 이어야 함")
        if (length - H) / 2 < (length - A) / 2:
            raise ValueError("액틴이 마이오신과 겹치지 않음")
        self.c = np.asarray(center, float); self.L, self.A, self.H = length, A, H
        self.rows, self.height, self.m_line = rows, height, m_line
        x0 = self.c[0] - length / 2
        self.z_lines = [x0, x0 + length]
        self.actin, self.myosin = [], []
        yb = self.c[1] - height / 2
        n = 2 * rows + 1
        ys = yb + height * (np.arange(n) + 0.5) / n
        aL = (length - H) / 2
        for i, y in enumerate(ys):
            if i % 2 == 1:
                self.myosin.append(((self.c[0] - A / 2, y), (self.c[0] + A / 2, y)))
            else:
                self.actin.append(((x0, y), (x0 + aL, y)))
                self.actin.append(((x0 + length - aL, y), (x0 + length, y)))

    def draw(self, cv, z=4):
        lw = BASE["lw"] * cv.k; x0, x1 = self.z_lines
        y0, y1 = self.c[1] - self.height / 2, self.c[1] + self.height / 2
        for y in (y0, y1):
            cv.ax.plot([x0, x1], [y, y], color=cv.s["line"], lw=lw * 0.6, zorder=z)
        for x in self.z_lines:
            cv.ax.plot([x, x], [y0, y1], color=cv.s["line"], lw=lw * 2.2, zorder=z + 0.1, solid_capstyle="butt")
        if self.m_line:
            cv.ax.plot([self.c[0]] * 2, [y0, y1], color=cv.s["line"], lw=lw * 0.7, zorder=z)
        for (a, b) in self.actin:
            cv.ax.plot([a[0], b[0]], [a[1], b[1]], color=cv.s["line"], lw=lw * 0.6, zorder=z, solid_capstyle="butt")
        for (a, b) in self.myosin:
            cv.ax.plot([a[0], b[0]], [a[1], b[1]], color=cv.s["line"], lw=lw * 2.6, zorder=z, solid_capstyle="butt")
        cv.add_obstacle([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
        return self

    def dim(self, cv, s="X", gap=0.18):
        x0, x1 = self.z_lines; y = self.c[1] + self.height / 2 + gap
        cv.arrow(((x0 + x1) / 2, y), (x0, y), color=cv.s["line"], lw=BASE["lw"] * 0.6, head=0.1)
        cv.arrow(((x0 + x1) / 2, y), (x1, y), color=cv.s["line"], lw=BASE["lw"] * 0.6, head=0.1)
        cv.text(((x0 + x1) / 2, y + 0.04), rf"$\mathrm{{{s}}}$", va="bottom")

    def bracket(self, cv, xa, xb, s, gap=0.2, tick=0.08):
        y = self.c[1] - self.height / 2 - gap; lw = BASE["lw"] * 0.6 * cv.k
        for x in (xa, xb):
            cv.ax.plot([x, x], [y - tick, y + tick], color=cv.s["line"], lw=lw, zorder=4)
        cv.arrow(((xa + xb) / 2, y), (xa, y), color=cv.s["line"], lw=BASE["lw"] * 0.5, head=0.07)
        cv.arrow(((xa + xb) / 2, y), (xb, y), color=cv.s["line"], lw=BASE["lw"] * 0.5, head=0.07)
        cv.text(((xa + xb) / 2, y - 0.2), s, size=BASE["fontsize"] * 0.85)

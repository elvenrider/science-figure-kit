r"""생식세포 형성 과정 계통 — 세포(원)를 단계별로 늘어놓고 화살표로 잇는다(정자 형성이면 끝에 정자).

근거(확인): 학평 2021 10월·평가원 생명과학Ⅰ (Ⅰ→Ⅱ→Ⅲ→Ⅳ 원, 아래로 가는 짧은 화살표, 단계 이름은
지시선 + 로마 숫자, 마지막에 올챙이 꼴 정자).

    from division import Tree
    t = Tree((0, 0), levels=[1, 1, 2, 4], dy=0.9, r=[0.3, 0.3, 0.22, 0.15], sperm=True)
    t.draw(cv); t.label(cv, 0, r"$\mathrm{I}$", side="left")
"""
import numpy as np
from matplotlib.patches import Circle, Ellipse

from core import BASE


class Tree:
    def __init__(self, top, levels=(1, 1, 2, 4), dy=0.9, r=(0.3, 0.3, 0.22, 0.15), spread=0.55, sperm=False):
        self.top = np.asarray(top, float); self.levels = list(levels)
        self.r = list(r) if np.ndim(r) else [r] * len(levels)
        self.dy, self.sperm = dy, sperm
        w_last = spread * levels[-1]
        self.cells = []
        for i, n in enumerate(levels):
            w = w_last * (n - 1) / max(levels[-1] - 1, 1)
            xs = self.top[0] + (np.linspace(-w / 2, w / 2, n) if n > 1 else [0.0])
            self.cells.append([(x, self.top[1] - i * dy) for x in xs])
        self.arrows = []

    def draw(self, cv, z=4):
        lw = BASE["lw"] * 0.7 * cv.k
        for i, row in enumerate(self.cells):
            for c in row:
                cv.ax.add_patch(Circle(c, self.r[i], fc="white", ec=cv.s["line"], lw=lw, zorder=z))
                cv.add_obstacle(np.asarray(c) + self.r[i] * np.c_[np.cos(np.linspace(0, 6.3, 20)), np.sin(np.linspace(0, 6.3, 20))])
        for i in range(len(self.cells) - 1):
            a, b = self.cells[i], self.cells[i + 1]; k = len(b) // len(a)
            for j, cb in enumerate(b):
                ca = np.asarray(a[j // k]); cb = np.asarray(cb)
                d = (cb - ca) / np.linalg.norm(cb - ca)
                p0, p1 = ca + d * (self.r[i] + 0.04), cb - d * (self.r[i + 1] + 0.04)
                cv.arrow(p0, p1, color=cv.s["line"], lw=BASE["lw"] * 0.6, head=0.08)
                self.arrows.append((p0, p1))
        if self.sperm:
            rl = self.r[-1]
            for c in self.cells[-1]:
                c = np.asarray(c); p0 = c - (0, rl + 0.04); p1 = c - (0, rl + 0.3)
                cv.arrow(p0, p1, color=cv.s["line"], lw=BASE["lw"] * 0.6, head=0.07)
                self.arrows.append((p0, p1))
                self._sperm(cv, c - (0, rl + 0.42), z)
        return self

    def _sperm(self, cv, head, z):
        lw = BASE["lw"] * 0.6 * cv.k
        cv.ax.add_patch(Ellipse(head, 0.07, 0.1, angle=-30, fc="white", ec=cv.s["line"], lw=lw, zorder=z))
        t = np.linspace(0, 1, 30)
        x = head[0] - 0.03 - 0.12 * t + 0.025 * np.sin(t * 3 * np.pi)
        y = head[1] - 0.05 - 0.2 * t
        cv.ax.plot(x, y, color=cv.s["line"], lw=lw, zorder=z)

    def label(self, cv, level, s, side="left", cell=None, length=0.35):
        row = self.cells[level]
        c = np.asarray(row[0] if side == "left" else row[-1]) if cell is None else np.asarray(row[cell])
        sg = -1 if side == "left" else 1; r = self.r[level]
        p0 = c + (sg * r * 0.9, r * 0.35); p1 = p0 + (sg * length, length * 0.25)
        cv.ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=cv.s["line"], lw=BASE["lw"] * 0.6 * cv.k, zorder=4)
        cv.text(p1 + (sg * 0.05, 0), s, ha="right" if sg < 0 else "left")

"""가계도 — 남자 네모, 여자 원, 부부선·자녀선, 기호 아래 번호, 형질별 무늬, 오른쪽 범례.

근거(확인): 학평 2021 10월·2022 3월 생명과학Ⅰ 가계도(흰색·회색·빗금·격자 무늬, 번호는 기호 아래,
부부선은 기호 가운데 높이, 자녀는 부부선 가운데에서 내린 선 → 형제선 → 각 자녀 위로).

    from pedigree import Pedigree
    pd = Pedigree(size=0.3, dx=0.6, dy=0.8)          # 격자 칸(dx, dy) cm
    pd.person("1", "M", (0, 0)); pd.person("2", "F", (1, 0), fill="gray")
    pd.person("5", "F", (0, -1), fill="hatch"); pd.person("6", "M", (1, -1))
    pd.couple("1", "2", children=["5", "6"])
    pd.draw(cv); pd.legend(cv, [("M", "white", "정상 남자"), ("F", "hatch", "(가) 발현 여자")], origin=(3, 0))
"""
import numpy as np
from matplotlib.patches import Circle, Rectangle

from core import BASE

FILLS = ("white", "gray", "dark", "black", "hatch", "cross", "dot")
_FC = {"white": "white", "gray": "#cccccc", "dark": "#808080", "black": "black",
       "hatch": "white", "cross": "white", "dot": "white"}
_HATCH = {"hatch": "//////", "cross": "+++", "dot": "...."}


class Pedigree:
    def __init__(self, size=0.3, dx=0.6, dy=0.8, origin=(0, 0)):
        self.size, self.dx, self.dy, self.o = size, dx, dy, np.asarray(origin, float)
        self.people, self.kinds, self.fills, self.lines = {}, {}, {}, []
        self.couples = []

    def person(self, pid, sex, cell, fill="white", number=True):
        if fill not in FILLS:
            raise ValueError(f"fill은 {FILLS} 중 하나")
        if sex not in ("M", "F"):
            raise ValueError("sex는 'M' 또는 'F'")
        self.people[pid] = self.o + np.array([cell[0] * self.dx, cell[1] * self.dy])
        self.kinds[pid] = "square" if sex == "M" else "circle"
        self.fills[pid] = (fill, number)
        return self.people[pid]

    def couple(self, a, b, children=()):
        self.couples.append((a, b, list(children)))

    def _lines(self):
        h = self.size / 2
        for a, b, ch in self.couples:
            pa, pb = sorted([self.people[a], self.people[b]], key=lambda p: p[0])
            self.lines.append(((pa[0] + h, pa[1]), (pb[0] - h, pb[1])))
            if not ch:
                continue
            mx = (pa[0] + pb[0]) / 2; ys = self.people[ch[0]][1] + h
            cx = [self.people[c][0] for c in ch]
            ymid = ys + 0.25 * (pa[1] - ys)          # 형제선은 자녀 쪽에 가깝게(부모 번호 아래)
            if len(ch) == 1 and abs(cx[0] - mx) < 1e-9:
                self.lines.append(((mx, pa[1]), (mx, ys))); continue
            self.lines.append(((mx, pa[1]), (mx, ymid)))
            self.lines.append(((min(cx + [mx]), ymid), (max(cx + [mx]), ymid)))
            for x in cx:
                self.lines.append(((x, ymid), (x, ys)))

    def _symbol(self, cv, p, kind, fill, z=4):
        h = self.size / 2; lw = BASE["lw"] * 0.7 * cv.k
        kw = dict(fc=_FC[fill], ec=cv.s["line"], lw=lw, zorder=z)
        if fill in _HATCH:
            kw["hatch"] = _HATCH[fill]
        P = Rectangle(p - h, 2 * h, 2 * h, **kw) if kind == "square" else Circle(p, h, **kw)
        cv.ax.add_patch(P); cv.add_obstacle([p - h, p + h, p + (h, -h), p + (-h, h)])

    def draw(self, cv, z=4):
        import matplotlib as mpl
        mpl.rcParams["hatch.linewidth"] = 0.4 * cv.k
        self._lines()
        lw = BASE["lw"] * 0.7 * cv.k
        for (x0, y0), (x1, y1) in self.lines:
            cv.ax.plot([x0, x1], [y0, y1], color=cv.s["line"], lw=lw, zorder=z - 0.1)
        for pid, p in self.people.items():
            fill, num = self.fills[pid]
            self._symbol(cv, p, self.kinds[pid], fill, z)
            if num:
                cv.text(p - (0, self.size / 2 + 0.13), pid, size=BASE["fontsize"] * 0.75)
        return self

    def legend(self, cv, items, origin, row=0.36):
        x, y = origin
        for sex, fill, s in items:
            self._symbol(cv, np.array([x, y]), "square" if sex == "M" else "circle", fill)
            cv.text((x + self.size / 2 + 0.08, y), s, ha="left", size=BASE["fontsize"] * 0.8)
            y -= row

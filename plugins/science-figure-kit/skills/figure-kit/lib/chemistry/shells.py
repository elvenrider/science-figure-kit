"""전자 껍질 모형(보어 모형식) — 원자·이온·공유 결합 분자.

근거(확인): 평가원 2021 6월 화학Ⅰ(물 분자 모형), 2021~2027 평가원·학평 화학Ⅰ 이온 모형([ ]와 전하),
공유 결합 모형(바깥 껍질 원이 겹치고 공유 전자는 겹친 곳에). 원자핵은 회색 음영 구,
전자 껍질은 가는 원, 전자는 검은 점. 껍질 사이 간격은 같다.

    from shells import Atom, Molecule
    na = Atom((0, 0), [2, 8], charge="+")          # Na⁺ 이온: [ ]와 오른쪽 위 전하
    na.draw(cv)
    o = Atom((0, 0), [2, 4]); h1 = Atom((-0.55, -0.4), [0]); h2 = Atom((0.55, -0.4), [0])
    Molecule([o, h1, h2], bonds=[(0, 1, 1), (0, 2, 1)]).draw(cv)   # 공유 전자는 Molecule이 그림
    # 분자에서 Atom의 껍질 수는 '공유하지 않는' 전자만 센다(위 O: 바깥 비공유 4개).
"""
import numpy as np
from matplotlib.patches import Circle

import shade
from core import BASE, unit

E_R = 0.036           # 전자 점 반지름(cm) — 기출 실측 근사
SHELL_LW = 0.5        # pt
PAIR = 18             # 쌍 전자의 벌어짐(도)


def _slots(n, start=90):
    """바깥 껍질 n개 전자의 각도: 4방향(위·오른·아래·왼)에 홀전자 먼저, 그다음 짝(전자점식과 같은 순서)."""
    base = [start, start - 90, start - 180, start - 270]
    out = []
    singles = min(n, 4); pairs = max(0, n - 4)
    for i, a in enumerate(base):
        if i < pairs:
            out += [a + PAIR, a - PAIR]
        elif i < singles:
            out.append(a)
    return out


def name_tex(s):
    """'A^{2+}' → 로마체 이름 + 붙인 위첨자."""
    if "^" in s:
        a, b = s.split("^", 1); b = b.strip("{}")
        return rf"$\mathrm{{{a}}}^{{{b.replace('+', '{+}').replace('-', '{-}')}}}$"
    return rf"$\mathrm{{{s}}}$"


def charge_tex(q):
    """'2+' → 붙여 쓴 위첨자용 수식 문자열(기호 앞뒤 간격 없이)."""
    return "$" + str(q).replace("+", "{+}").replace("-", "{-}") + "$"


class Atom:
    def __init__(self, center, shells, r0=0.11, dr=0.2, charge=None, name=None, start=90,
                 angles=None, tone="light", bracket=None):
        self.c = np.asarray(center, float); self.shells = list(shells)
        self.r0, self.dr, self.charge, self.name, self.tone = r0, dr, charge, name, tone
        r1 = r0 + dr
        self.radii = [r1 + k * dr for k in range(len(self.shells))]
        self.bracket = charge is not None if bracket is None else bracket
        self.electrons, self.shell_of = [], []
        self._start, self._angles = start, angles
        self._place()
        self.bracket_box = None

    def _place(self, free=None):
        self.electrons, self.shell_of = [], []
        for k, n in enumerate(self.shells):
            last = k == len(self.shells) - 1
            if free is not None and last:
                angs = free(n)
            elif self._angles is not None and last:
                angs = list(self._angles)
            elif k == 0 or n <= 2 and not last:
                angs = [self._start, self._start - 180][:n] if n <= 2 else _slots(n, self._start)
            else:
                angs = _slots(n, self._start)
            for a in angs:
                self.electrons.append(tuple(self.c + self.radii[k] * unit(a))); self.shell_of.append(k)

    @property
    def R(self):
        return self.radii[-1] if self.radii else self.r0

    def draw(self, cv, z=4):
        lw = SHELL_LW * cv.k
        shade.sphere(cv, self.c, self.r0, tone=self.tone, z=z + 0.2)
        for r in self.radii:
            cv.ax.add_patch(Circle(self.c, r, fc="none", ec=cv.s["line"], lw=lw, zorder=z))
            cv.add_obstacle(self.c + r * np.c_[np.cos(np.linspace(0, 2 * np.pi, 40)),
                                               np.sin(np.linspace(0, 2 * np.pi, 40))])
        for p in self.electrons:
            cv.ax.add_patch(Circle(p, E_R, fc=cv.s["line"], ec="none", zorder=z + 0.3))
        if self.bracket:
            self._bracket(cv, self.c - self.R - 0.07, self.c + self.R + 0.07, z)
        if self.name:
            cv.label(name_tex(self.name), near=self.c - (0, self.R + (0.07 if self.bracket else 0)),
                     dirs=[(0, -1)], gap=0.12)
        return self

    def _bracket(self, cv, lo, hi, z):
        (x0, y0), (x1, y1) = lo, hi; t = 0.06; lw = SHELL_LW * 1.2 * cv.k
        cv.ax.plot([x0 + t, x0, x0, x0 + t], [y0, y0, y1, y1], color=cv.s["line"], lw=lw, zorder=z)
        cv.ax.plot([x1 - t, x1, x1, x1 - t], [y0, y0, y1, y1], color=cv.s["line"], lw=lw, zorder=z)
        self.bracket_box = ((x0, y0), (x1, y1))
        if self.charge:
            cv.text((x1 + 0.03, y1), charge_tex(self.charge), ha="left", va="center",
                    size=BASE["fontsize"] * 0.8)


class Molecule:
    """원자들의 바깥 껍질 원을 겹쳐 공유 전자를 겹친 곳에 둔다. bonds: [(i, j, 결합 차수)]."""

    def __init__(self, atoms, bonds=(), charge=None):
        self.atoms, self.bonds, self.charge = list(atoms), [tuple(b) + (1,) * (3 - len(b)) for b in bonds], charge
        for i, a in enumerate(self.atoms):            # 비공유 전자는 결합 방향을 피해서
            dirs = [np.degrees(np.arctan2(*(self.atoms[j if k == i else k].c - a.c)[::-1]))
                    for k, j, _ in self.bonds if i in (k, j)]
            if dirs:
                a._place(free=lambda n, d=dirs: self._free(d, n))
        self.bracket_box = None

    @staticmethod
    def _free(dirs, n):
        cand = [dirs[0] + 90 * k for k in range(4)]
        used = set()
        for d in dirs:
            used.add(min(range(4), key=lambda k: abs((cand[k] - d + 180) % 360 - 180)))
        free = [cand[k] for k in range(4) if k not in used]
        out = []
        for i, a in enumerate(free):
            m = 2 if n - len(out) >= 2 * (len(free) - i) or n - len(out) >= 2 else 1
            out += [a + PAIR, a - PAIR] if m == 2 else [a]
            if len(out) >= n:
                break
        return out[:n]

    def shared_points(self, i, j, order=1):
        a, b = self.atoms[i], self.atoms[j]
        d = np.hypot(*(b.c - a.c)); R1, R2 = a.R, b.R
        if d >= R1 + R2:
            raise ValueError("두 원자의 바깥 껍질이 겹치지 않음 — 더 가깝게")
        x = (d * d + R1 * R1 - R2 * R2) / (2 * d); h = np.sqrt(max(R1 * R1 - x * x, 0))
        e = (b.c - a.c) / d; n = np.array([-e[1], e[0]]); m = a.c + x * e
        ts = np.linspace(-1, 1, 2 * order) if order > 1 else np.array([-1, 1])
        h_eff = h      # 공유 전자는 두 껍질이 만나는 점(기출 물 분자 모형) — 다중 결합은 그 사이를 고르게
        return [m + t * h_eff * n for t in ts]

    def draw(self, cv, z=4):
        for a in self.atoms:
            a.bracket = False; a.draw(cv, z)
        for i, j, k in self.bonds:
            for p in self.shared_points(i, j, k):
                cv.ax.add_patch(Circle(p, E_R, fc=cv.s["line"], ec="none", zorder=z + 0.3))
        if self.charge:
            lo = np.min([a.c - a.R for a in self.atoms], axis=0) - 0.07
            hi = np.max([a.c + a.R for a in self.atoms], axis=0) + 0.07
            tmp = Atom((0, 0), [], charge=self.charge); tmp._bracket(cv, lo, hi, z)
            self.bracket_box = tmp.bracket_box
        return self

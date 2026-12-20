"""그래프 부품: 시험지식 좌표축(화살표 축, 원점 0, 눈금 라벨), 곡선, 넓이 라벨.
그래프 좌표(물리량)를 캔버스 cm로 사상한다: Graph(cv, origin, w_cm, h_cm, xmax, ymax)."""
import numpy as np
from core import BASE
_trap = getattr(np, "trapezoid", None) or getattr(np, "trapz")


class Graph:
    def __init__(self, cv, origin=(0, 0), w=4.5, h=2.8, xmax=3.0, ymax=1.0,
                 xlabel="시간", ylabel="힘", origin_label=r"$0$", yunit=None):
        """수능 관례: 세로축 이름은 축 위 끝 왼쪽(단위는 다음 줄 괄호), 가로축 이름은 축 끝 오른쪽 아래."""
        self.cv, self.O = cv, np.asarray(origin, float)
        self.w, self.h, self.xmax, self.ymax = w, h, xmax, ymax
        O = self.O
        cv.arrow(O, O + np.array([w + 0.25, 0]), color=cv.s["line"], lw=BASE["lw"], head=0.14)
        cv.arrow(O, O + np.array([0, h + 0.25]), color=cv.s["line"], lw=BASE["lw"], head=0.14)
        cv.add_obstacle([O, O + np.array([w, 0])]); cv.add_obstacle([O, O + np.array([0, h])])
        if xlabel:
            cv.text(O + np.array([w + 0.12, -0.1]), xlabel, ha="left", va="top", size=8)
        if ylabel:
            s = ylabel + (f"\n({yunit})" if yunit else "")
            # 아래 끝을 최상단 눈금(ymax) 라벨보다 위에 두어 겹치지 않게
            cv.text(O + np.array([-0.08, h + 0.22]), s, ha="right", va="bottom", size=8,
                    multialignment="center")
        if origin_label:
            cv.text(O + np.array([-0.08, -0.1]), origin_label, ha="right", va="top")

    def P(self, x, y):
        return self.O + np.c_[np.asarray(x) / self.xmax * self.w, np.asarray(y) / self.ymax * self.h]

    def xtick(self, x, label, tick=0.06):
        p = self.P([x], [0])[0]
        self.cv.line([p, p + np.array([0, tick])], lw=0.6)
        self.cv.text(p + np.array([0, -0.1]), label, va="top")

    def ytick(self, y, label, tick=0.06):
        p = self.P([0], [y])[0]
        self.cv.line([p, p + np.array([tick, 0])], lw=0.6)
        self.cv.text(p + np.array([-0.1, 0]), label, ha="right")

    def guide(self, x, y, lw=0.5):
        """점 (x, y)에서 두 축까지 가는 점선 보조선 (값 읽기용)"""
        p = self.P([x], [y])[0]
        for q in ((p[0], self.O[1]), (self.O[0], p[1])):
            self.cv.ax.plot([p[0], q[0]], [p[1], q[1]], color=self.cv.s["line"], lw=lw * self.cv.k,
                            ls=(0, (3, 2)), zorder=2)

    def curve(self, x, y, color=None, lw=1.0, ls="-", label=None, label_at=None, label_off=(0.12, 0.12)):
        pts = self.P(x, y)
        self.cv.ax.plot(pts[:, 0], pts[:, 1], color=color or self.cv.s["line"], lw=lw * self.cv.k,
                        ls=ls, zorder=4, solid_capstyle="round")
        self.cv.add_obstacle(pts)
        if label:
            if label_at is None:                      # 기본: 최고점 오른쪽 위
                i = int(np.argmax(y)); q = pts[i]
            else:
                q = self.P([label_at[0]], [label_at[1]])[0]
            self.cv.text(q + np.array(label_off), label, ha="left", va="bottom")
        return pts

    def area_label(self, x, y, label, others=()):
        """곡선 아래 넓이 안쪽에서 다른 곡선·라벨과 안 겹치는 자리에 라벨.
        후보: 무게중심 → 곡선 아래 여러 점."""
        x, y = np.asarray(x), np.asarray(y)
        A = _trap(y, x); xc = _trap(x * y, x) / A; yc = _trap(y * y / 2, x) / A
        cands = [(self.P([xc], [yc])[0], "center", "center")]
        for fx in (0.35, 0.3, 0.4, 0.25, 0.45, 0.5, 0.55, 0.6):
            i = int(fx * (len(x) - 1))
            for fy in (0.3, 0.2, 0.4, 0.5):
                cands.append((self.P([x[i]], [y[i] * fy])[0], "center", "center"))
        self.cv.text_avoid(cands, label)


def bump(t0, T, area, n=200):
    """[t0, t0+T]에서 sin² 모양 펄스, 넓이(충격량) = area. (x, y) 반환"""
    x = np.linspace(t0, t0 + T, n)
    A = 2 * area / T
    return x, A * np.sin(np.pi * (x - t0) / T) ** 2

"""일기 기호 — 관측소 원(운량 채움), 바람 깃대(풍향 쪽으로 뻗고 끝에 깃), 현재 일기(비·소나기).

근거(확인): 학평 2025 3월 지구과학Ⅰ 9번 (원: 맑음 흰 원·흐림 검은 원, 깃대는 바람이 불어오는 쪽으로,
깃은 깃대 끝에서 시계 방향 쪽으로 비스듬히, 긴 깃·짧은 깃, 원 왼쪽 ●(비)·▽ 위 ●(소나기)).
깃 하나가 나타내는 풍속(m/s)은 문항 조건으로 주어지므로 이 원소는 깃 '개수'만 받는다.
그림 왼쪽 아래 네모 안 숫자(기온 등) 배치는 기출 1장뿐이라 넣지 않았다(추측 금지).

    from weather import Station
    Station((0, 0), cover=8, wind_from=315, long=2, short=1, weather="shower").draw(cv)
"""
import numpy as np
from matplotlib.patches import Circle, Polygon, Wedge

from core import BASE


def _dir(from_deg):
    """방위각(북 0°, 시계 방향) → 그림 단위 벡터(원에서 바람이 오는 쪽)."""
    a = np.radians(from_deg)
    return np.array([np.sin(a), np.cos(a)])


class Station:
    def __init__(self, center, r=0.15, cover=0, wind_from=None, long=0, short=0, length=0.9,
                 weather=None):
        if not 0 <= cover <= 8:
            raise ValueError("운량 cover는 0~8(8분위)")
        if weather not in (None, "rain", "shower"):
            raise ValueError("weather는 None·'rain'·'shower'")
        self.c, self.r, self.cover = np.asarray(center, float), r, cover
        self.wind_from, self.long, self.short, self.length = wind_from, long, short, length
        self.weather = weather
        self.fill_frac = cover / 8
        self.shaft, self.barbs = None, []

    def draw(self, cv, z=4):
        lw = BASE["lw"] * 0.9 * cv.k
        cv.ax.add_patch(Circle(self.c, self.r, fc="white", ec=cv.s["line"], lw=lw, zorder=z))
        if self.cover:
            th = 360 * self.fill_frac
            cv.ax.add_patch(Wedge(self.c, self.r, 90 - th, 90, fc=cv.s["line"], ec="none", zorder=z + 0.1))
        if self.wind_from is not None:
            d = _dir(self.wind_from); n = np.array([d[1], -d[0]])        # 시계 방향 쪽
            p0 = self.c + d * self.r; p1 = self.c + d * (self.r + self.length)
            self.shaft = (tuple(p0), tuple(p1))
            cv.ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=cv.s["line"], lw=lw, zorder=z)
            step = 0.11; pos = 0.0
            for kind in ["long"] * self.long + ["short"] * self.short:
                base = p1 - d * pos
                L = 0.32 if kind == "long" else 0.17
                tip = base + L * (0.87 * n + 0.5 * d)
                cv.ax.plot([base[0], tip[0]], [base[1], tip[1]], color=cv.s["line"], lw=lw, zorder=z)
                self.barbs.append((tuple(base), tuple(tip))); pos += step
            cv.add_obstacle([p0, p1])
        if self.weather:
            w = self.c - (self.r + 0.18, 0) - (0, self.r * 0.4)
            if self.weather == "rain":
                cv.ax.add_patch(Circle(w + (0, 0.05), 0.045, fc=cv.s["line"], zorder=z))
            else:
                cv.ax.add_patch(Polygon([w + (-0.07, 0.0), w + (0.07, 0.0), w + (0, -0.12)], fc="white",
                                        ec=cv.s["line"], lw=lw * 0.8, zorder=z))
                cv.ax.add_patch(Circle(w + (0, 0.08), 0.04, fc=cv.s["line"], zorder=z))
        return self

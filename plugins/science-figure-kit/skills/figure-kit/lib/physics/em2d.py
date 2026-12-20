"""평면 전자기 표기 (수능 관례, CONVENTIONS.md 5장)
- 직선·원형 도선: 회색 원통(가운데 밝은 하이라이트) + 얇은 검은 외곽
- 종이면에 수직인 도선: 작은 회색 원
- 자기장 방향: ⊙(나옴: 원 + 가운데 점), ⊗(들어감: 원 + X)
- 자기장 영역: 회색 농도 + 점선 경계 + 로마 숫자 라벨
3D(사투상) 그림은 em3d.py."""
import numpy as np
from matplotlib.patches import Circle, Polygon
from core import PT

# 원통 단면: (폭 비율, 색)  바깥 → 안쪽
_TUBE = ((1.00, "black"), (0.82, "#8c8c8c"), (0.50, "#c8c8c8"), (0.20, "white"))


def _tube(cv, pts, width, z):
    """도선마다 z를 조금씩 올려, 나중에 그린 도선이 통째로 위를 지나가게 한다.
    (같은 z면 두 도선의 외곽·회색·하이라이트 층이 섞여 '십자 접합'처럼 보임 — 평가원은 한 도선이 위로 지나감)"""
    n = getattr(cv, "_tube_n", 0)
    cv._tube_n = n + 1
    z = z + 0.01 * n
    pts = np.asarray(pts, float)
    for f, col in _TUBE:
        cv.ax.plot(pts[:, 0], pts[:, 1], color=col, lw=width * f / PT * cv.k,
                   solid_capstyle="butt", solid_joinstyle="round", zorder=z)
        z += 0.001
    cv.add_obstacle(pts)


def wire(cv, p0, p1, width=0.12, z=6):
    """직선 도선 (원통 모양). width: 굵기(cm)"""
    _tube(cv, [p0, p1], width, z)


def ring_wire(cv, c, R, width=0.12, z=6):
    """원형 도선 (원통 모양), 중심 c, 반지름 R(cm)"""
    ph = np.linspace(0, 2 * np.pi, 181)
    ph[-1] = 0.0
    pts = np.asarray(c, float) + R * np.c_[np.cos(ph), np.sin(ph)]
    _tube(cv, pts, width, z)


def wire_perp(cv, p, r=0.08, z=4):
    """종이면에 수직인 도선(단면): 회색 원. 반환: Circle"""
    c = Circle(p, r, fc=cv.s["gray_dark"], ec=cv.s["line"], lw=0.5 * cv.k, zorder=z)
    cv.ax.add_patch(c)
    cv.add_obstacle([p])
    return c


def field_mark(cv, p, sense, r=0.11, z=5):
    """sense: "out"(⊙, 종이면에서 나옴) / "in"(⊗, 들어감). 반환: 그린 artist 목록"""
    if sense not in ("out", "in"):
        raise ValueError("sense는 'out' 또는 'in'")
    p = np.asarray(p, float)
    ring = Circle(p, r, fc="white", ec=cv.s["line"], lw=0.6 * cv.k, zorder=z)
    cv.ax.add_patch(ring)
    arts = [ring]
    if sense == "out":
        dot = Circle(p, r * 0.32, fc="black", ec="none", zorder=z + 0.01)
        cv.ax.add_patch(dot)
        arts.append(dot)
    else:
        a = r * np.sqrt(0.5)
        for s in (+1, -1):
            l, = cv.ax.plot([p[0] - a, p[0] + a], [p[1] - s * a, p[1] + s * a],
                            color=cv.s["line"], lw=0.6 * cv.k, zorder=z + 0.01)
            arts.append(l)
    cv.add_obstacle(p + r * np.c_[np.cos(np.linspace(0, 2 * np.pi, 16)), np.sin(np.linspace(0, 2 * np.pi, 16))])
    return arts


def field_region(cv, x0, y0, x1, y1, shade="light", label=None, label_pad=0.12, z=0.4):
    """자기장 영역: 회색 채움(light=gray, dark=gray_dark) + 점선 경계 + 왼쪽 위 라벨(Ⅰ, Ⅱ …)"""
    if shade not in ("light", "dark"):
        raise ValueError("shade는 'light' 또는 'dark'")
    fc = cv.s["gray"] if shade == "light" else cv.s["gray_dark"]
    poly = Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], closed=True, fc=fc,
                   ec=cv.s["line"], lw=0.5 * cv.k, ls=(0, (3, 2)), zorder=z)
    cv.ax.add_patch(poly)
    if label:
        cv.text((x0 + label_pad, y1 - label_pad), label, ha="left", va="top")
    return poly

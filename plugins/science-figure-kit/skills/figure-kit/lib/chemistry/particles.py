"""입자 모형 — 네모 상자 안에 ●▲■★ 등 모양·회색으로 구별한 입자(이온·분자 수 비율 그림).

근거(확인): 평가원·학평 화학Ⅰ 2020~2027 (상자: 굵은 네모 틀, 입자: 검은 원·회색 세모·회색 네모(검은 윤곽)·
회색 별, 아래 범례 '● A²⁺  ▲ Bⁿ⁻'). 입자끼리·틀과 겹치지 않게 흩뿌린다.

    import particles as P
    pos = P.box(cv, (0, 0, 2.4, 2.4), [("circle", 3, "black"), ("triangle", 6, "gray")], seed=1)
    P.legend(cv, [("circle", "black", "A^{2+}"), ("triangle", "gray", "B^{n-}")], origin=(0, -0.4))
"""
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from core import BASE

FILLS = {"black": "black", "gray": "#a6a6a6", "light": "#d9d9d9", "white": "white"}
KINDS = ("circle", "triangle", "square", "star")


def scatter(box, n, r=0.1, seed=0, gap=1.5, tries=20000):
    """상자 (x0, y0, x1, y1) 안에 반지름 r 입자 n개 — 중심 사이 ≥ 2r·gap, 틀에서 ≥ r."""
    x0, y0, x1, y1 = box; rng = np.random.default_rng(seed); out = []
    for _ in range(tries):
        if len(out) == n:
            break
        p = rng.uniform((x0 + r, y0 + r), (x1 - r, y1 - r))
        if all(np.hypot(*(p - q)) >= 2 * r * gap for q in out):
            out.append(p)
    if len(out) < n:
        raise ValueError("상자가 좁음 — r이나 n을 줄일 것")
    return [tuple(p) for p in out]


def marker(cv, p, kind="circle", r=0.1, fill="black", z=5):
    if kind not in KINDS:
        raise ValueError(f"kind는 {KINDS} 중 하나")
    fc = FILLS.get(fill, fill); x, y = p
    ec = cv.s["line"] if fill not in ("black",) else "none"
    lw = BASE["lw"] * 0.5 * cv.k
    if kind == "circle":
        P = Circle(p, r, fc=fc, ec=ec, lw=lw, zorder=z)
    elif kind == "triangle":
        a = np.radians([90, 210, 330]); s = r * 1.25
        P = Polygon(np.c_[x + s * np.cos(a), y - 0.15 * r + s * np.sin(a)], fc=fc, ec="none", zorder=z)
    elif kind == "square":
        s = r * 0.9
        P = Rectangle((x - s, y - s), 2 * s, 2 * s, fc=fc, ec=cv.s["line"], lw=lw, zorder=z)
    else:
        a = np.radians(90 + 36 * np.arange(10)); rr = np.where(np.arange(10) % 2 == 0, r * 1.25, r * 0.5)
        P = Polygon(np.c_[x + rr * np.cos(a), y + rr * np.sin(a)], fc=fc, ec="none", zorder=z)
    cv.ax.add_patch(P); cv.add_obstacle([(x - r, y - r), (x + r, y + r), (x - r, y + r), (x + r, y - r)])
    return P


def box(cv, rect, items, r=0.1, seed=0, frame=True, gap=1.5):
    """rect 틀 안에 items=[(kind, 개수, fill)] 입자. 반환: {(kind, fill): [위치...]}."""
    n = sum(k[1] for k in items)
    pts = scatter(rect, n, r=r, seed=seed, gap=gap)
    rng = np.random.default_rng(seed + 1); rng.shuffle(pts)
    out, i = {}, 0
    for kind, cnt, fill in items:
        out[(kind, fill)] = pts[i:i + cnt]
        for p in pts[i:i + cnt]:
            marker(cv, p, kind, r, fill)
        i += cnt
    if frame:
        x0, y0, x1, y1 = rect
        cv.ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec=cv.s["line"],
                                  lw=BASE["lw"] * 1.3 * cv.k, zorder=4))
    return out


def legend(cv, items, origin=(0, 0), step=1.1, r=0.1):
    """[(kind, fill, 글자)] 가로 범례."""
    x, y = origin
    for kind, fill, s in items:
        marker(cv, (x, y), kind, r, fill)
        if "$" not in s:
            from shells import name_tex
            s = name_tex(s)                    # "A^{2+}" → 로마체 + 붙인 위첨자
        cv.text((x + r + 0.07, y), s, ha="left")
        x += step

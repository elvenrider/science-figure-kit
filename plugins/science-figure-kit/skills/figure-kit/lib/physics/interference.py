"""물결파 간섭: 두 파원의 마루(실선)·골(점선) 동심원, 점선 격자, 범례, 보강/상쇄 판정
근거(확인): 평가원 2027 6월 물리학I 6번(반대 위상, 검은 점선 격자) / 교육청 2026 10월 15번(회색 점선 격자)
표기
- 마루: 실선 원, 골: 점선 원. 그림 영역(사각형) 안에서만 보이게 자름.
- 파원: 채운 점 + S1, S2 (S 로마체, 아래첨자 숫자). 점: 채운 점 + P, Q, R.
- 격자: 가는 점선(평가원은 검정, 교육청은 회색 — gray=True).
- 범례: "— 마루  - - - 골" (그림 아래).
물리: kind(점, S1, S2, λ, opposite) → "보강"/"상쇄"/None (경로차가 λ의 정수배·반정수배인지)."""
import numpy as np
from matplotlib.patches import Rectangle

_DASH = (0, (4, 2.5))
_DOT = (0, (1, 1.6))


def kind(p, s1, s2, lam, opposite=False, tol=1e-9):
    """점 p에서 두 파원(같은 진폭·진동수)의 간섭. opposite: 두 파원이 반대 위상"""
    p, s1, s2 = (np.asarray(v, float) for v in (p, s1, s2))
    dl = abs(np.linalg.norm(p - s1) - np.linalg.norm(p - s2)) / lam
    if opposite:
        dl += 0.5
    f = dl - np.floor(dl)
    if min(f, 1 - f) < tol:
        return "보강"
    if abs(f - 0.5) < tol:
        return "상쇄"
    return None


def intersect(s1, r1, s2, r2, upper=True):
    """두 원(중심 s1 반지름 r1, s2 반지름 r2)의 교점. upper: S1→S2 방향의 왼쪽(위) 교점"""
    s1, s2 = np.asarray(s1, float), np.asarray(s2, float)
    D = np.linalg.norm(s2 - s1)
    a = (r1 ** 2 - r2 ** 2 + D ** 2) / (2 * D)
    h2 = r1 ** 2 - a ** 2
    if h2 < -1e-12:
        raise ValueError("두 원이 만나지 않음")
    u = (s2 - s1) / D; n = np.array([-u[1], u[0]])
    return s1 + a * u + (1 if upper else -1) * np.sqrt(max(h2, 0)) * n


def _clip_patch(cv, rect):
    x0, y0, x1, y1 = rect
    r = Rectangle((x0, y0), x1 - x0, y1 - y0, transform=cv.ax.transData, fc="none", ec="none")
    return r


def ripple(cv, src, lam, r0, rect, opposite=False, lw=0.7, n_max=40):
    """파원 src 둘레 동심원. r0: 첫 마루 반지름(cm), lam: 파장. opposite=True면 마루·골이 반 파장 밀림.
    rect=(x0, y0, x1, y1) 밖은 잘라냄. 반환: dict(crest=[반지름…], trough=[반지름…])"""
    src = np.asarray(src, float)
    x0, y0, x1, y1 = rect
    rmax = max(np.hypot(x - src[0], y - src[1]) for x in (x0, x1) for y in (y0, y1))
    c0 = r0 + (lam / 2 if opposite else 0.0)
    t0 = r0 + (0.0 if opposite else lam / 2)
    crest = [c0 + k * lam for k in range(n_max) if c0 + k * lam <= rmax + 1e-9]
    trough = [t0 + k * lam for k in range(n_max) if t0 + k * lam <= rmax + 1e-9]
    ph = np.linspace(0, 2 * np.pi, 361)
    clip = _clip_patch(cv, rect)
    for radii, ls in ((crest, "-"), (trough, _DASH)):
        for r in radii:
            P = src + r * np.c_[np.cos(ph), np.sin(ph)]
            l, = cv.ax.plot(P[:, 0], P[:, 1], color=cv.s["line"], lw=lw * cv.k, ls=ls, zorder=2)
            l.set_clip_path(clip)
            inside = (P[:, 0] >= x0) & (P[:, 0] <= x1) & (P[:, 1] >= y0) & (P[:, 1] <= y1)
            if inside.any():
                cv.add_obstacle(P[inside][::4], step=10)
    return dict(crest=crest, trough=trough)


def grid(cv, rect, d, gray=False, lw=0.5):
    """점선 격자 (간격 d)"""
    x0, y0, x1, y1 = rect
    col = cv.s["gray_dark"] if gray else cv.s["line"]
    for x in np.arange(x0, x1 + 1e-9, d):
        cv.ax.plot([x, x], [y0, y1], color=col, lw=lw * cv.k, ls=_DOT, zorder=0.6)
    for y in np.arange(y0, y1 + 1e-9, d):
        cv.ax.plot([x0, x1], [y, y], color=col, lw=lw * cv.k, ls=_DOT, zorder=0.6)


def source(cv, p, name=None, r=0.07, dirs=None):
    """파원·점: 채운 점 + 이름(요청, 둘레 빈 곳). 반환: 이름 요청"""
    p = np.asarray(p, float)
    cv.dot(p, r=r)
    if not name:
        return None
    dirs = dirs or [(-1, 0), (1, 0), (0, 1), (0, -1), (-1, 1), (1, 1), (-1, -1), (1, -1)]
    return cv.label(name, near=p, dirs=dirs, gap=r + 0.04, halo=True)


def legend(cv, p, w=0.45, gap=0.5):
    """범례 "— 마루  - - - 골" 가운데가 p"""
    p = np.asarray(p, float)
    x = p[0] - (2 * w + gap + 0.8) / 2
    cv.line([(x, p[1]), (x + w, p[1])], lw=0.7)
    cv.text((x + w + 0.06, p[1]), "마루", ha="left", size=8)
    x2 = x + w + gap + 0.4
    cv.ax.plot([x2, x2 + w], [p[1], p[1]], color=cv.s["line"], lw=0.7 * cv.k, ls=_DASH)
    cv.text((x2 + w + 0.06, p[1]), "골", ha="left", size=8)

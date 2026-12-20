"""매질 경계와 광선·파면 (수능 관례)
근거(확인): 평가원 2027 6월 물리학I 4번(파면), 9번(전반사), 9월 4번(파면), 13번(반원 매질)
            교육청 2026 3월 16번, 5월 13번, 7월 13번, 10월 12번(광선·법선·직각·각)
표기
- 매질: 흰색 / 옅은 회색(gray) / 짙은 회색(gray_dark) 영역, 이름(A, B, C)은 영역 안 로마체.
- 광선: 굵은 실선, 구간 가운데 채운 화살촉. 진행 방향 표시(파면 그림)는 점선 화살표.
- 법선: 점선, 입사점 양쪽. 경계면과 직각 표시(motion2d.right_angle).  각: annot.angle(호 + 라벨).
- 파면(마루): 가는 평행선, 매질 영역 안에서만. 경계에서 두 매질의 파면이 만난다.
물리
- refract(d, 법선, n1, n2) → (새 방향, 전반사 여부). 스넬 n1 sinθ1 = n2 sinθ2, 전반사면 반사.
- trace(매질들, 시작점, 방향, ...) → 꺾이는 점들과 사건(입사각·굴절각·전반사) — 그림의 각을 계산으로 맞춘다.
좌표 cm."""
import numpy as np
from matplotlib.path import Path

LW_RAY = 1.3
_DASH = (0, (3, 2))


def _u(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ---------------------------------------------------------------- 물리
def critical_angle(n1, n2):
    """임계각(도). n1 > n2 일 때만 존재"""
    if n1 <= n2:
        raise ValueError("임계각은 n1 > n2일 때만 있음")
    return float(np.degrees(np.arcsin(n2 / n1)))


def refract(d, nrm, n1, n2):
    """진행 방향 d가 법선 nrm인 경계에서 매질1(n1)→매질2(n2)로 굴절. 반환 (새 방향, 전반사 여부)"""
    d = _u(d); nh = _u(nrm)
    if nh @ d > 0:
        nh = -nh                                   # 입사 쪽을 향하는 법선
    cos_i = -nh @ d
    eta = n1 / n2
    k = 1 - eta ** 2 * (1 - cos_i ** 2)
    if k < 0:
        return d + 2 * cos_i * nh, True
    return _u(eta * d + (eta * cos_i - np.sqrt(k)) * nh), False


class Medium:
    """다각형 매질. poly: 꼭짓점들(cm), n: 굴절률, shade: "white"|"light"|"dark", name: 이름"""
    def __init__(self, poly, n=1.0, shade="white", name=None):
        self.poly = np.asarray(poly, float)
        self.n, self.shade, self.name = float(n), shade, name
        self._path = Path(self.poly)

    def contains(self, p):
        return self._path.contains_point(p)

    def edges(self):
        P = self.poly
        return list(zip(P, np.roll(P, -1, axis=0)))

    def draw(self, cv, outline=False, z=0.3):
        return medium(cv, self.poly, shade=self.shade, name=self.name, outline=outline, z=z)


def _medium_at(media, p, n_out):
    for m in reversed(media):                      # 나중 매질이 위
        if m.contains(p):
            return m
    return None


def trace(media, p0, d0, n_out=1.0, length=10.0, start_inside=None, max_events=12, eps=1e-7):
    """광선 추적. media: Medium 목록(뒤쪽이 위). 반환 (점 목록, 사건 목록)
    사건: dict(point, theta_in, theta_out(전반사면 반사각), tir, n1, n2, normal)"""
    p = np.asarray(p0, float); d = _u(d0)
    cur = start_inside if start_inside is not None else _medium_at(media, p + d * eps, n_out)
    pts, ev = [p.copy()], []
    left = float(length)
    for _ in range(max_events):
        best = None
        for m in media:
            for a, b in m.edges():
                e = b - a
                M = np.array([d, -e]).T
                if abs(np.linalg.det(M)) < 1e-14:
                    continue
                t, s = np.linalg.solve(M, a - p)
                if t > eps and -1e-12 <= s <= 1 + 1e-12 and (best is None or t < best[0]):
                    best = (t, e)
        if best is None or best[0] >= left:
            pts.append(p + d * left); break
        t, e = best
        X = p + d * t
        left -= t
        nrm = _u([-e[1], e[0]])
        if nrm @ d > 0:
            nrm = -nrm                                # 입사 쪽을 향함
        n1 = cur.n if cur is not None else n_out
        nxt = _medium_at(media, X - nrm * 1e-6, n_out)
        n2 = nxt.n if nxt is not None else n_out
        pts.append(X)
        th_in = float(np.degrees(np.arccos(np.clip(-nrm @ d, -1, 1))))
        if np.isclose(n1, n2):
            p = X; cur = nxt; continue
        d2, tir = refract(d, nrm, n1, n2)
        th_out = float(np.degrees(np.arccos(np.clip(abs(nrm @ d2), -1, 1))))
        ev.append(dict(point=X, theta_in=th_in, theta_out=th_out, tir=tir, n1=n1, n2=n2, normal=nrm))
        if not tir:
            cur = nxt
        d = d2; p = X
    return pts, ev


# ---------------------------------------------------------------- 그리기
def medium(cv, poly, shade="white", name=None, outline=False, z=0.3, name_spots=None):
    """매질 영역 채우기 + 이름(영역 안, 요청으로 등록 → 빈 모서리 쪽). 반환: 이름 요청 또는 None.
    outline=True면 외곽 실선(교육청 그림의 바깥 테두리 등). 경계선은 boundary()로 따로 그린다."""
    P = np.asarray(poly, float)
    fc = {"white": "white", "light": cv.s["gray"], "dark": cv.s["gray_dark"]}[shade]
    cv.poly(P, fc=fc, ec=cv.s["line"] if outline else None, lw=0.6, z=z)
    if not name:
        return None
    if name_spots is None:
        x0, y0 = P.min(axis=0); x1, y1 = P.max(axis=0)
        m = min(0.3, 0.25 * (x1 - x0), 0.25 * (y1 - y0))
        c = P.mean(axis=0)
        cand = [(x0 + m, y1 - m), (x0 + m, y0 + m), (x1 - m, y0 + m), (x1 - m, y1 - m), tuple(c)]
        for fy in np.linspace(0.15, 0.85, 8):                        # 촘촘한 파면 사이 빈틈을 찾도록 격자 후보
            for fx in np.linspace(0.1, 0.4, 4):
                cand.append((x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)))
        path = Path(P)
        name_spots = [q for q in cand if path.contains_point(q)] or [tuple(c)]
    roman = len(name) == 1 and name.isascii() and name.isalpha()
    s = rf"$\mathrm{{{name}}}$" if roman else name
    return cv.label(s, spots=[(q, "center", "center") for q in name_spots], mode="best", room=0.3,
                    narrow_ok=True)    # 파면 사이에 들어가는 것이 관례(평가원 9월 4번)


def boundary(cv, p0, p1, lw=0.6, z=1.2):
    """매질 경계선 (가는 실선)"""
    cv.line([p0, p1], lw=lw, z=z)


def ray(cv, pts, arrows=True, ls="-", lw=LW_RAY, head=0.15, at=0.5, skip=(), z=5):
    """광선: 꺾인 실선 + 구간마다 가운데(at) 채운 화살촉. ls="--"면 점선(진행 방향 표시).
    skip: 화살촉을 빼는 구간 번호."""
    P = np.asarray(pts, float)
    c = cv.s["line"]
    if ls == "-":
        cv.line(P, lw=lw, z=z)
    else:
        cv.ax.plot(P[:, 0], P[:, 1], color=c, lw=0.8 * cv.k, ls=_DASH, zorder=z)
    if arrows:
        for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
            if i in skip or np.linalg.norm(b - a) < 2 * head:
                continue
            d = _u(b - a); n = np.array([-d[1], d[0]])
            tip = a + (b - a) * at + d * head / 2
            base = tip - d * head
            cv.poly([tip, base + n * head * 0.36, base - n * head * 0.36], fc=c, z=z + 0.1)
    cv.add_obstacle(P)


def normal(cv, p, nrm, L=0.45, both=True, lw=0.6, z=4):
    """법선 점선: 입사점 p에서 nrm 방향 양쪽(both) 또는 한쪽으로 L"""
    p = np.asarray(p, float); n = _u(nrm)
    a = p - n * L if both else p
    cv.ax.plot([a[0], (p + n * L)[0]], [a[1], (p + n * L)[1]], color=cv.s["line"], lw=lw * cv.k,
               ls=_DASH, zorder=z)
    cv.add_obstacle([a, p + n * L])


# ---------------------------------------------------------------- 파면
def _clip_convex(P, p, e):
    """볼록 다각형 P와 직선 p + t e 의 교차 구간 [t0, t1] (없으면 None)"""
    P = np.asarray(P, float)
    c = P.mean(axis=0)
    t0, t1 = -np.inf, np.inf
    for a, b in zip(P, np.roll(P, -1, axis=0)):
        ed = b - a
        nin = np.array([-ed[1], ed[0]])
        if nin @ (c - a) < 0:
            nin = -nin                               # 안쪽 법선
        num = nin @ (p - a); den = nin @ e
        if abs(den) < 1e-14:
            if num < 0:
                return None
            continue
        t = -num / den
        if den > 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    return (t0, t1) if t1 > t0 + 1e-9 else None


def wavefronts(cv, poly, k, lam, through, lw=0.7, z=1.5):
    """볼록 영역 poly 안의 파면(마루) 평행선. k: 진행 방향, lam: 파장(cm), through: 한 파면이 지나는 점.
    반환: Line2D 목록"""
    k = _u(k); e = np.array([-k[1], k[0]])
    P = np.asarray(poly, float)
    s0 = np.asarray(through, float) @ k
    proj = P @ k
    j0 = int(np.floor((proj.min() - s0) / lam)) - 1
    j1 = int(np.ceil((proj.max() - s0) / lam)) + 1
    out = []
    for j in range(j0, j1 + 1):
        p = k * (s0 + j * lam)
        tt = _clip_convex(P, p, e)
        if tt is None:
            continue
        a, b = p + e * tt[0], p + e * tt[1]
        l, = cv.ax.plot([a[0], b[0]], [a[1], b[1]], color=cv.s["line"], lw=lw * cv.k, zorder=z,
                        solid_capstyle="butt")
        out.append(l)
    return out


def refracted_wavefronts(cv, poly1, poly2, b0, bdir, k1, lam1, n1, n2, lw=0.7):
    """매질1(poly1)에서 매질2(poly2)로 굴절하는 파면. 경계: b0를 지나고 방향 bdir.
    k1: 매질1에서 진행 방향(경계 쪽으로), lam1: 매질1 파장. 두 매질 파면은 경계 위 같은 점에서 만난다
    (경계 방향 간격 λ1/sinθ1 = λ2/sinθ2 ⇔ 스넬 법칙).
    반환: dict(k2, lam2, theta1, theta2, boundary_x1, boundary_x2)  — boundary_x: 경계 위 파면 끝점(b0 기준 bdir 좌표)"""
    b0 = np.asarray(b0, float); t = _u(bdir)
    nb = np.array([-t[1], t[0]])
    if nb @ (np.asarray(poly1, float).mean(axis=0) - b0) < 0:
        nb = -nb                                     # 매질1 쪽 법선
    k1 = _u(k1)
    k2, tir = refract(k1, nb, n1, n2)
    if tir:
        raise ValueError("전반사 조건: 굴절 파면 없음")
    lam2 = lam1 * n1 / n2
    L1 = wavefronts(cv, poly1, k1, lam1, through=b0, lw=lw)
    L2 = wavefronts(cv, poly2, k2, lam2, through=b0, lw=lw)

    def on_b(lines):
        xs = []
        for l in lines:
            for q in l.get_xydata():
                if abs((q - b0) @ nb) < 1e-7:
                    xs.append(float((q - b0) @ t))
        return xs

    th1 = float(np.degrees(np.arccos(abs(k1 @ nb))))
    th2 = float(np.degrees(np.arccos(abs(k2 @ nb))))
    return dict(k2=k2, lam2=lam2, theta1=th1, theta2=th2, boundary_x1=on_b(L1), boundary_x2=on_b(L2),
                lines1=L1, lines2=L2)

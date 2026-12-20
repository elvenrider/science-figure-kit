"""전자기 3D 부품 (사투상 투영). 좌표: x = 오른쪽(축), z = 위, y = 지면 안쪽.
투영: X = x + k·y·cosα, Y = z + k·y·sinα  → 깊이(작을수록 앞) = y.
포함: 좌표축, 고리(원형 도선)와 둘레 방향 화살표(ⓐ/ⓑ), 막대자석(상자), 렌츠 법칙 검산."""
import numpy as np
from matplotlib.patches import Polygon, Circle

K, ALPHA = 0.5, np.deg2rad(38)


def set_view(k=0.5, alpha_deg=38):
    """투영 방향 변경 (그림마다). 코일(솔레노이드)은 alpha를 작게(≈15°) 하면 단면이 거의 똑바른 타원이 되어
    감긴 방향(도선의 기울기)이 잘 보인다. 반환: 이전 값"""
    global K, ALPHA
    old = (K, np.rad2deg(ALPHA))
    K, ALPHA = k, np.deg2rad(alpha_deg)
    return old


def proj(p):
    p = np.atleast_2d(np.asarray(p, float))
    return np.c_[p[:, 0] + K * p[:, 1] * np.cos(ALPHA), p[:, 2] + K * p[:, 1] * np.sin(ALPHA)]


# ---------------- 원형 고리 (x = x0 평면, 축 = x축) ----------------
class Ring:
    """중심 (x0, 0, 0), 반지름 R, 고리면 ⟂ x축.
    둘레각 φ: 점 = (x0, R cosφ, R sinφ).  φ 증가 방향 = +x축에 대해 오른손 회전
    (+x 쪽에서 −x 방향으로 바라보면 반시계).  depth = y = R cosφ > 0 이면 뒤쪽."""
    def __init__(self, x0=0.0, R=1.2):
        self.x0, self.R = x0, R

    def pt(self, phi_deg, r=None):
        a = np.deg2rad(phi_deg); r = self.R if r is None else r
        return np.array([self.x0, r * np.cos(a), r * np.sin(a)])

    def arc2d(self, a0, a1, r=None, n=80):
        return proj(np.array([self.pt(a, r) for a in np.linspace(a0, a1, n)]))

    def draw_half(self, cv, front, lw=2.2, halo=True, z=None):
        """front=True: 앞쪽 반(y<0, φ∈(90°,270°)), False: 뒤쪽 반"""
        P = self.arc2d(90, 270) if front else self.arc2d(-90, 90)
        zz = z if z is not None else (6 if front else 2)
        if halo:
            cv.ax.plot(P[:, 0], P[:, 1], color="white", lw=(lw + 2.4) * cv.k, zorder=zz - 0.01,
                       solid_capstyle="butt")
        if cv.style == "color":
            cv.ax.plot(P[:, 0], P[:, 1], color="#6b3a14", lw=(lw + 1.0) * cv.k, zorder=zz, solid_capstyle="butt")
            cv.ax.plot(P[:, 0], P[:, 1], color="#d98c4a", lw=lw * cv.k, zorder=zz + 0.001, solid_capstyle="butt")
        else:   # 흑백: 이중선(관 모양)
            cv.ax.plot(P[:, 0], P[:, 1], color="black", lw=(lw + 0.9) * cv.k, zorder=zz, solid_capstyle="butt")
            cv.ax.plot(P[:, 0], P[:, 1], color="white", lw=(lw - 0.9) * cv.k, zorder=zz + 0.001, solid_capstyle="butt")
        cv.add_obstacle(P)

    def circ_arrow(self, cv, a_from, a_to, label=None, offset=0.22, z=7, label_gap=0.14):
        """고리 바깥 offset에 고리와 나란한 화살표. a_from → a_to 방향(φ, 도).
        a_to > a_from 이면 +φ(= +x에 대해 오른손 회전) 방향."""
        P = self.arc2d(a_from, a_to, r=self.R + offset, n=30)
        cv.ax.plot(P[:-2, 0], P[:-2, 1], color=cv.s["line"], lw=0.8 * cv.k, zorder=z)
        cv.arrow(P[-4], P[-1], lw=0.8, head=0.12, color=cv.s["line"], z=z)
        cv.add_obstacle(P)
        if label:       # 화살표 중간, 고리 바깥쪽에 라벨
            am = 0.5 * (a_from + a_to)
            q = proj(self.pt(am, self.R + offset + 0.22))[0]
            cv.text(q, label, size=8)
        return +1 if a_to > a_from else -1          # 회전 부호 (+1: +x 방향 오른손)


# ---------------- 막대자석 (x축 방향 상자) ----------------
def magnet_box(cv, xc, L=1.2, w=0.5, h=0.5, dashed=False, split=True, poles=None,
               label="자석", fc=None, z=4, label_size=8):
    """중심 (xc,0,0), x 길이 L, 깊이 w(y), 높이 h(z). poles=("S","N")이면 (왼쪽, 오른쪽) 극 표시."""
    x0, x1 = xc - L / 2, xc + L / 2
    y0, y1 = -w / 2, w / 2; z0, z1 = -h / 2, h / 2
    V = lambda x, y, zz: proj([x, y, zz])[0]
    front = [V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1)]
    top = [V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1)]
    right = [V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), V(x1, y0, z1)]
    ls = (0, (2, 1.6)) if dashed else "-"
    face = "white" if dashed else (fc or "white")
    for poly, shade in ((top, 0.93), (right, 0.85), (front, 1.0)):
        cv.ax.add_patch(Polygon(poly, closed=True, fc=face, ec=cv.s["line"], lw=0.6 * cv.k,
                                ls=ls, zorder=z, joinstyle="round"))
    xm = xc
    if split:
        cv.line([V(xm, y0, z0), V(xm, y0, z1), V(xm, y1, z1)], lw=0.6, ls=ls, z=z + 0.01)
    if poles:
        cv.text(0.5 * (V(x0, y0, z0) + V(xm, y0, z1)), poles[0], size=8, z=z + 0.02)
        cv.text(0.5 * (V(xm, y0, z0) + V(x1, y0, z1)), poles[1], size=8, z=z + 0.02)
    if label:
        cv.text(V(xc, 0, z1) + np.array([0, 0.28]), label, size=label_size)
    allp = np.array(front + top + right)
    cv.add_obstacle(allp)
    return allp


# ---------------- 렌츠 법칙 검산 ----------------
def induced_sense(magnet_x, velocity, north_right=True, ring_x=0.0):
    """축 위 자기 쌍극자(자석)가 ring 고리를 지날 때 유도 전류의 회전 부호.
    반환 +1: +x에 대해 오른손 방향(= Ring의 +φ, 고리 자기모멘트 +x), −1: 반대, 0: 순간적으로 0.
    자석 모멘트 m = ±x (N쪽을 향함). 축 위 쌍극자장 B_x ∝ m / |d|³ (부호는 m과 같음, 양쪽 모두)
    Φ ∝ m·f(d), f = 1/|d|³ (d = ring_x − magnet_x) → dΦ/dt = m f'(d)·(−v)."""
    m = 1.0 if north_right else -1.0
    d = ring_x - magnet_x
    if abs(d) < 1e-9:
        return 0
    dfdd = -3 * np.sign(d) / abs(d) ** 4
    dPhi_dt = m * dfdd * (-velocity)
    return int(-np.sign(dPhi_dt))          # 유도 기전력 ∝ −dΦ/dt


# ---------------- 원통(유리관) ----------------
def tube(cv, x0, x1, r=0.32, cap=0.12, z=1):
    """x축 방향 투명 원통. 끝은 마개(짙은 원판). 윤곽선은 투영된 원의 위·아래 접선."""
    ph = np.linspace(0, 2 * np.pi, 80)
    ring = lambda x: proj(np.c_[np.full_like(ph, x), r * np.cos(ph), r * np.sin(ph)])
    # 윤곽 접선: 투영 원의 최상단/최하단 점
    E = ring(0.0); top = E[np.argmax(E[:, 1])]; bot = E[np.argmin(E[:, 1])]
    c = cv.s["line"]
    for q in (top, bot):
        cv.line([(x0 + q[0], q[1]), (x1 + q[0], q[1])], lw=0.6, z=z)
    for x, sgn in ((x0, -1), (x1, 1)):
        P0 = ring(x); P1 = ring(x + sgn * cap)
        fc = "#555555" if cv.style == "color" else "#9a9a9a"
        cv.ax.add_patch(Polygon(P1, closed=True, fc=fc, ec=c, lw=0.6 * cv.k, zorder=z + 0.2))
        cv.ax.add_patch(Polygon(P0, closed=True, fc="#dddddd" if cv.style == "color" else "#eeeeee",
                                ec=c, lw=0.6 * cv.k, zorder=z + 0.3))
        for q in (np.argmax(P0[:, 1]), np.argmin(P0[:, 1])):
            cv.line([P0[q], P1[q]], lw=0.6, z=z + 0.25)


# ---------------- 솔레노이드(코일) ----------------
class Solenoid:
    """x축을 따라 x0~x1에 n회 감긴 코일, 반지름 r.
    hand="right": 오른나사 방향으로 감김 — 도선을 +x 쪽으로 따라가면 +φ(+x에 대해 오른손) 방향으로 돈다.
    hand="left" : 왼나사 방향 — +x 쪽으로 따라가면 −φ 방향.
    (φ: 점 = (x, r cosφ, r sinφ). 깊이 y = r cosφ < 0 이면 앞쪽)"""
    def __init__(self, x0, x1, n=8, r=0.42, hand="right", phi0=90.0):
        self.x0, self.x1, self.n, self.r, self.hand, self.phi0 = x0, x1, n, r, hand, phi0

    def points(self, m=900):
        t = np.linspace(0, 1, m)
        x = self.x0 + (self.x1 - self.x0) * t
        sgn = 1 if self.hand == "right" else -1
        ph = np.deg2rad(self.phi0) + sgn * 2 * np.pi * self.n * t
        return np.c_[x, self.r * np.cos(ph), self.r * np.sin(ph)]

    def draw(self, cv, lw=1.4, z_back=1.5, z_front=6):
        P3 = self.points(); P2 = proj(P3)
        front = P3[:, 1] < 0
        col = "#c87533" if cv.style == "color" else "black"
        # 뒤쪽 반: 가늘고 흐리게 (관 뒤로 비침)
        segs_b = np.ma.masked_where(np.c_[front, front], P2)
        cv.ax.plot(segs_b[:, 0], segs_b[:, 1], color=col, lw=lw * 0.55 * cv.k, alpha=0.55, zorder=z_back)
        # 앞쪽 반: 흰 halo + 진한 선
        segs_f = np.ma.masked_where(np.c_[~front, ~front], P2)
        cv.ax.plot(segs_f[:, 0], segs_f[:, 1], color="white", lw=(lw + 1.6) * cv.k, zorder=z_front - 0.01,
                   solid_capstyle="butt")
        cv.ax.plot(segs_f[:, 0], segs_f[:, 1], color=col, lw=lw * cv.k, zorder=z_front, solid_capstyle="round")
        cv.add_obstacle(P2[::5])
        return P3[0], P3[-1]          # 왼쪽 끝, 오른쪽 끝 (3D)

    def current_path(self, circ_sign):
        """고리 회전 부호 circ_sign(+1: +φ)이 주어질 때, 도선 안에서 전류가 흐르는 방향.
        반환: "left→right" 또는 "right→left" (코일 왼쪽 끝 ↔ 오른쪽 끝)"""
        sgn = 1 if self.hand == "right" else -1
        return "left→right" if circ_sign * sgn > 0 else "right→left"


# ---------------- 검류계 ----------------
def galvanometer(cv, center, w=1.3, h=0.9, depth=0.25, z=7):
    """정면 상자 + 눈금 호 + 0점 바늘 + 아래 단자 2개. 반환: (왼쪽 단자, 오른쪽 단자) 2D 좌표"""
    cx, cy = center
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    off = np.array([K * depth * np.cos(ALPHA), K * depth * np.sin(ALPHA)])
    c = cv.s["line"]
    top = [(x0, y1), (x1, y1), (x1 + off[0], y1 + off[1]), (x0 + off[0], y1 + off[1])]
    side = [(x1, y0), (x1 + off[0], y0 + off[1]), (x1 + off[0], y1 + off[1]), (x1, y1)]
    face = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for P, fc in ((top, "#d9d9d9"), (side, "#bfbfbf"), (face, "#f2f2f2")):
        cv.ax.add_patch(Polygon(P, closed=True, fc=fc, ec=c, lw=0.6 * cv.k, zorder=z, joinstyle="round"))
    # 창 + 눈금
    win = [(x0 + 0.12, y0 + 0.28), (x1 - 0.12, y0 + 0.28), (x1 - 0.12, y1 - 0.1), (x0 + 0.12, y1 - 0.1)]
    cv.ax.add_patch(Polygon(win, closed=True, fc="white", ec=c, lw=0.5 * cv.k, zorder=z + 0.1))
    piv = np.array([cx, y0 + 0.33]); Rr = h * 0.42
    a = np.deg2rad(np.linspace(55, 125, 30))
    cv.line(piv + Rr * np.c_[np.cos(a), np.sin(a)], lw=0.5, z=z + 0.2)
    for ang in np.linspace(55, 125, 7):
        u = np.array([np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang))])
        L = 0.07 if abs(ang - 90) > 1 else 0.11
        cv.line([piv + u * Rr, piv + u * (Rr - L)], lw=0.5, z=z + 0.2)
    cv.line([piv, piv + np.array([0, Rr * 0.95])], lw=0.8, z=z + 0.3)      # 바늘(0점)
    cv.dot(piv, r=0.03, color=c)
    # 단자
    tl, tr = np.array([cx - w * 0.28, y0 + 0.13]), np.array([cx + w * 0.28, y0 + 0.13])
    for t in (tl, tr):
        cv.ax.add_patch(Circle(t, 0.055, fc="#888888", ec=c, lw=0.5 * cv.k, zorder=z + 0.2))
    return tl, tr

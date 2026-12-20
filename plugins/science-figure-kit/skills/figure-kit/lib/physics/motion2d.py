"""운동 부품: 물체(공), 지면, 직각 표시, 치수 화살표, 포물선 운동, 등속 원운동.
위치·속도는 운동방정식으로 계산한다 (그림 좌표 = cm)."""
import numpy as np
from matplotlib.patches import Circle
from core import unit


# ---------------- 공용 부품 ----------------
def ball(cv, p, r=0.16, fc=None, ec=None, z=6):
    fc = fc or cv.s["ball"]; ec = ec or cv.s["ball_edge"]
    cv.ax.add_patch(Circle(p, r, fc=fc, ec=ec, lw=0.7 * cv.k, zorder=z))
    if cv.s.get("ball_hi"):                          # 컬러: 하이라이트
        cv.ax.add_patch(Circle(np.asarray(p) + r * np.array([-0.35, 0.35]), r * 0.35,
                               fc=cv.s["ball_hi"], ec="none", zorder=z + 0.01))


def ground(cv, x0, x1, y=0.0, depth=0.3, band=True):
    """지면: 기본은 실선 + 아래 회색 띠(2026-11-02 결정, surfaces.floor와 같은 모양). band=False면 실선만."""
    if band:
        cv.poly([(x0, y), (x1, y), (x1, y - depth), (x0, y - depth)], fc=cv.s["gray"], z=0.5)
    cv.line([(x0, y), (x1, y)], z=1)


def right_angle(cv, corner, d1, d2, size=0.13, lw=0.5):
    d1 = np.asarray(d1, float) / np.linalg.norm(d1)
    d2 = np.asarray(d2, float) / np.linalg.norm(d2)
    c = np.asarray(corner, float)
    cv.line([c + d1 * size, c + (d1 + d2) * size, c + d2 * size], lw=lw, z=4)


def dim_arrow(cv, p0, p1, label, side=1, gap=0.15, lw=0.6, head=0.13):
    """치수 표시(예: 반지름 r): p0→p1 가는 화살표 + 가운데 라벨"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    cv.arrow(p0, p1, lw=lw, head=head, color=cv.s["line"])
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    n = np.array([-d[1], d[0]]) * side
    cv.text(0.5 * (p0 + p1) + n * gap, label)


def angle_mark(cv, center, a0, a1, r, label=None, lab_r=None):
    lo, hi = min(a0, a1), max(a0, a1)
    cv.arc(center, r, lo, hi, z=4)
    if label:
        mid = np.deg2rad(0.5 * (lo + hi))
        cv.text(np.asarray(center) + (lab_r or r + 0.2) * np.array([np.cos(mid), np.sin(mid)]), label)


# ---------------- 포물선 운동 ----------------
class Projectile:
    """지면에서 각 theta로 던진 물체. 시간은 무차원: 체공시간 T를 n등분.
    width = 수평 도달거리(cm). 높이는 theta로 결정: H = (R/4) tanθ.
    pos(t), vel(t)는 cm, cm/(단위시간) — 속도 화살표 길이는 v_scale로 조정."""
    def __init__(self, theta_deg, width=6.0, origin=(0.0, 0.0), n=8):
        self.th = np.deg2rad(theta_deg)
        self.R, self.n = width, n
        self.O = np.asarray(origin, float)
        # T = 1로 두면 vx = R, vy0 = R tanθ, g = 2 vy0
        self.vx = self.R
        self.vy0 = self.R * np.tan(self.th)
        self.g = 2 * self.vy0
        self.ts = np.linspace(0, 1, n + 1)

    def pos(self, t):
        return self.O + np.array([self.vx * t, self.vy0 * t - 0.5 * self.g * t * t])

    def vel(self, t):
        return np.array([self.vx, self.vy0 - self.g * t])

    @property
    def H(self):
        return self.vy0 ** 2 / (2 * self.g)

    def draw(self, cv, ball_r=0.11, path=True, balls=True, skip=(),
             gravity=True, g_len=0.5, g_label="중력", g_label_size=7.5,
             velocity=None, v0_cm=0.9, v_labels=None, v_components=False,
             v0=True, v0_label=r"$\vec{v}_0$", theta_label=r"$\theta$",
             last_ball_fc=None):
        """velocity: None(처음 속도 v0만), "all"(모든 점), 또는 인덱스 리스트
        v0_cm: 처음 속력 |v0|를 몇 cm 화살표로 그릴지 (다른 속도는 같은 비율로 계산)
        v_components=True면 속도의 수평·연직 성분을 점선으로
        중력 라벨은 올라가는 구간은 오른쪽, 내려가는 구간은 왼쪽(궤적과 겹치지 않게)"""
        vs = v0_cm / np.linalg.norm(self.vel(0))
        if path:
            tt = np.linspace(0, 1, 200)
            P = np.array([self.pos(t) for t in tt])
            cv.ax.plot(P[:, 0], P[:, 1], color=cv.s["path"], lw=0.7 * cv.k,
                       ls=(0, (3, 2.5)), zorder=2)
        idx = [i for i in range(self.n + 1) if i not in skip]
        if path:
            cv.add_obstacle(P)
        if gravity:
            tips = []
            for i in idx:
                p = self.pos(self.ts[i])
                tip = p + np.array([0, -(ball_r + g_len)])
                cv.arrow(p, tip); tips.append((self.ts[i], p, tip))
                cv.add_obstacle([p, tip])
            for i in idx:
                cv.add_obstacle([self.pos(self.ts[i])])
            if g_label:
                for t, p, tip in tips:
                    up = t <= 0.5 + 1e-9          # 올라가는 구간은 오른쪽 먼저
                    R = (tip + np.array([0.06, 0.12]), "left", "center")
                    Lf = (tip + np.array([-0.06, 0.12]), "right", "center")
                    B = (tip + np.array([0, -0.05]), "center", "top")
                    cv.text_avoid([R, Lf, B] if up else [Lf, R, B], g_label, size=g_label_size)
        if velocity == "all":
            vidx = idx
        elif velocity is None:
            vidx = []
        else:
            vidx = list(velocity)
        for i in vidx:
            p, v = self.pos(self.ts[i]), self.vel(self.ts[i]) * vs
            cv.arrow(p, p + v, color=cv.s["vel"])
            if v_components:
                cv.arrow(p, p + np.array([v[0], 0]), color=cv.s["vel"], ls="--")
                if abs(v[1]) > 0.05:
                    cv.arrow(p, p + np.array([0, v[1]]), color=cv.s["vel"], ls="--")
            if v_labels and i in v_labels:
                cv.label_at(p + v, v, v_labels[i])
        if v0 and 0 not in vidx:
            p = self.pos(0)
            d = unit(np.rad2deg(self.th))
            cv.arrow(p, p + d * v0_cm, color=cv.s["vel"])
            if v0_label:
                nl = np.array([-d[1], d[0]])            # 화살표 왼쪽
                cv.text(p + d * v0_cm * 0.75 + nl * 0.22, v0_label)
        if theta_label and v0:
            p = self.pos(0); r = 0.38
            cv.line([p, p + np.array([r + 0.4, 0])], lw=0.5, ls=(0, (2, 2)), z=3)
            angle_mark(cv, p, 0, np.rad2deg(self.th), r, theta_label, lab_r=r + 0.2)
        if balls:                                       # 공은 마지막에 (화살표 시작점을 덮음)
            for i in idx:
                fc = last_ball_fc if (i == self.n and last_ball_fc) else None
                ball(cv, self.pos(self.ts[i]), ball_r, fc=fc)


# ---------------- 등속 원운동 ----------------
class CircularMotion:
    """중심 C, 반지름 r(cm), 반시계(+1)/시계(-1) 방향 등속 원운동.
    각도는 도(°), x축 기준 반시계."""
    def __init__(self, r=2.0, center=(0.0, 0.0), sense=+1):
        self.r, self.C, self.sense = r, np.asarray(center, float), sense

    def pos(self, ang):
        return self.C + self.r * unit(ang)

    def vdir(self, ang):
        return self.sense * unit(ang + 90)

    def draw_circle(self, cv, center_dot=True, dashed=True, center_label=None):
        ph = np.linspace(0, 2 * np.pi, 300)
        P = self.C + self.r * np.c_[np.cos(ph), np.sin(ph)]
        cv.add_obstacle(P)
        if center_label:
            cv.text(self.C + np.array([0.12, -0.17]), center_label)
        cv.ax.plot(P[:, 0], P[:, 1], color=cv.s["path"], lw=0.8 * cv.k,
                   ls=(0, (1.5, 2.2)) if dashed else "-", zorder=1)
        if center_dot:
            cv.dot(self.C, r=0.045)

    def radius_line(self, cv, ang, lw=0.7, label=None, at=0.5):
        """반지름선. label(예 r"$3r$")을 주면 선의 at 지점 옆 빈 자리에 표시."""
        p = self.pos(ang)
        cv.line([self.C, p], lw=lw, z=2)
        cv.add_obstacle([self.C, p])
        if label:
            d = unit(ang); n = np.array([-d[1], d[0]])
            m = self.C + d * self.r * at
            cv.text_avoid([(m + n * 0.17, "center", "center"),
                           (m - n * 0.17, "center", "center")], label)

    def radius_dim(self, cv, ang=-55, label=r"$r$"):
        dim_arrow(cv, self.C, self.pos(ang), label, side=-1)

    def body(self, cv, ang, ball_r=0.13, v_len=0.75, v_label=r"$v$", right_mark=False,
             accel=False, a_len=0.55, a_label=r"$a$", name=None):
        """name: 물체 이름(예 "A"). v 라벨과 이름은 빈 자리를 찾아 자동 배치."""
        p, d = self.pos(ang), self.vdir(ang)
        out = (p - self.C) / self.r                   # 바깥 방향
        # 장애물 등록: 공, 반지름선, 속도 화살표
        ph = np.linspace(0, 2 * np.pi, 24)
        cv.add_obstacle(p + (ball_r + 0.02) * np.c_[np.cos(ph), np.sin(ph)])
        cv.add_obstacle([self.C, p])
        if v_len:
            tip = p + d * v_len
            cv.arrow(p, tip, color=cv.s["vel"])
            cv.add_obstacle([p, tip])
            if right_mark:
                ra = min(0.2, 0.3 * v_len)
                right_angle(cv, p, d, -out, size=ra)
                cv.add_obstacle([p + d * ra, p + (d - out) * ra, p - out * ra])
        if accel:
            cv.arrow(p, p - out * a_len)
            cv.add_obstacle([p, p - out * a_len])
        if v_len and v_label:
            cv.add_obstacle(tip + 0.08 * np.c_[np.cos(ph), np.sin(ph)])   # 화살촉
            ha = "left" if d[0] > 0.35 else ("right" if d[0] < -0.35 else "center")
            va = "bottom" if d[1] > 0.35 else ("top" if d[1] < -0.35 else "center")
            cv.text_avoid([(tip + d * 0.1, ha, va),
                           (tip + out * 0.2, "center", "center"),
                           (tip - out * 0.2, "center", "center"),
                           (p + d * v_len * 0.6 + out * 0.2, "center", "center"),
                           (p + d * v_len * 0.6 - out * 0.2, "center", "center")], v_label)
        if accel and a_label:
            side = np.array([-out[1], out[0]])
            m = p - out * a_len * 0.6
            cv.text_avoid([(m + side * 0.17, "center", "center"),
                           (m - side * 0.17, "center", "center")], a_label)
        if name:
            g = ball_r + 0.2
            cv.text_avoid([(p - d * g, "center", "center"),
                           (p + out * g, "center", "center"),
                           (p + (out - d) / np.sqrt(2) * g, "center", "center"),
                           (p - out * g, "center", "center")], name)
        ball(cv, p, ball_r)

    def delta_theta(self, cv, a0, a1, r=0.5, label=r"$\Delta\theta$"):
        angle_mark(cv, self.C, a0, a1, r, label, lab_r=r + 0.3)


# ---------------- 추가 공용 부품 ----------------
def ceiling(cv, x0, x1, y, depth=0.14, label=None):
    """(호환용) surfaces.ceiling_band와 같음"""
    from surfaces import ceiling_band
    ceiling_band(cv, x0, x1, y, depth=depth, label=label)


def dim_line(cv, p0, p1, label, side=+1, gap=0.16, tick=0.13, lw=0.6, head=0.12):
    """양쪽 화살표 치수선(예: 수평 도달거리 R). side=+1이면 라벨을 선의 왼쪽 법선 쪽(수평선이면 위)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-d[1], d[0]])
    m = 0.5 * (p0 + p1)
    cv.arrow(m, p0, lw=lw, head=head, color=cv.s["line"])
    cv.arrow(m, p1, lw=lw, head=head, color=cv.s["line"])
    for q in (p0, p1):
        cv.line([q - n * tick, q + n * tick], lw=lw, z=3)
    if label:
        cv.text(m + n * gap * side, label)


def path_arrowhead(cv, P, frac=0.5, size=0.13, color=None):
    """폴리라인 P 위 frac 위치에 진행 방향 화살촉"""
    P = np.asarray(P, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.r_[0, np.cumsum(seg)]
    s0 = frac * cum[-1]; i = min(np.searchsorted(cum, s0), len(P) - 1)
    d = P[i] - P[i - 1]; d = d / np.linalg.norm(d)
    n = np.array([-d[1], d[0]]); tip = P[i]
    c = color or cv.s["path"]
    cv.line([tip - d * size + n * size * 0.45, tip, tip - d * size - n * size * 0.45], color=c, lw=0.7, z=3)


# ---------------- 진자 ----------------
class Pendulum:
    """고정점 O(pivot), 줄 길이 L(cm), 진폭 theta(°)로 정지 상태에서 놓은 진자.
    phi: 연직선에서 잰 각(°), 오른쪽 +.
    힘(단위 mg): 중력 1, 장력 T = 3cosφ − 2cosθ, 복원력(접선) F = sinφ (연직 쪽으로)."""
    def __init__(self, L=3.2, theta=35, pivot=(0.0, 0.0)):
        self.L, self.th, self.O = L, theta, np.asarray(pivot, float)

    def pos(self, phi):
        a = np.deg2rad(phi)
        return self.O + self.L * np.array([np.sin(a), -np.cos(a)])

    def tension(self, phi):          # 단위 mg
        return 3 * np.cos(np.deg2rad(phi)) - 2 * np.cos(np.deg2rad(self.th))

    def draw(self, cv, phis=None, names=("A", "B", "C", "D", "E"), ball_r=0.14,
             mg_len=0.6, forces=("gravity", "tension", "restoring"),
             guides=True, string_ls="--", solid_index=None, path=True,
             vertical=True, theta_label=r"$\theta$", theta_at="ends",
             labels=None, name_size=None):
        """phis: 그릴 위치 각도 목록(기본 −θ, −θ/2, 0, θ/2, θ)
        forces: "gravity"(mg), "tension"(T), "restoring"(F = mg sinφ, 접선)
        guides: 중력 분해 보조 점선. solid_index: 실선 줄로 그릴 위치 번호.
        labels: {"gravity": r"$mg$", "tension": r"$T_{{{n}}}$", "restoring": r"$F_{{{n}}}$"}"""
        th = self.th
        if phis is None:
            phis = [-th, -th / 2, 0, th / 2, th]
        Lb = {"gravity": r"$mg$", "tension": r"$T_\mathrm{{{n}}}$", "restoring": r"$F_\mathrm{{{n}}}$"}
        Lb.update(labels or {})
        O = self.O
        cv.dot(O, r=0.04)
        if vertical:
            cv.line([O, O + np.array([0, -self.L - 0.15])], lw=0.5, ls=(0, (3, 2)), z=1)
        if path:
            ph = np.linspace(-th, th, 120)
            P = np.array([self.pos(a) for a in ph])
            cv.ax.plot(P[:, 0], P[:, 1], color=cv.s["path"], lw=0.6 * cv.k, ls=(0, (1, 2)), zorder=1)
            cv.add_obstacle(P)
        theta_marks = []
        if theta_label:
            angs = [-th, th] if theta_at == "ends" else [phis[0]]
            for a in angs:
                lo, hi = sorted([-90, -90 + a])
                r = 0.55
                cv.arc(O, r, lo, hi, z=3)
                theta_marks.append((lo, hi, r))
        items = []
        for i, a in enumerate(phis):
            p = self.pos(a)
            u_in = (O - p) / self.L                      # 고정점 쪽
            t_dir = np.array([-u_in[1], u_in[0]])         # 접선
            if np.dot(t_dir, np.array([np.sign(-a) if a != 0 else 1, 0])) < 0:
                t_dir = -t_dir                            # 연직 쪽(복원 방향)
            ls = "-" if (solid_index is not None and i == solid_index) else (0, (3, 2))
            cv.ax.plot([O[0], p[0]], [O[1], p[1]], color=cv.s["string"], lw=0.7 * cv.k,
                       ls=ls, zorder=1.5)
            cv.add_obstacle([O, p])
            items.append((i, a, p, u_in, t_dir))
        for i, a, p, u_in, t_dir in items:
            g_tip = p + np.array([0, -mg_len])
            F = np.sin(np.deg2rad(abs(a))) * mg_len
            radial = np.cos(np.deg2rad(a)) * mg_len
            if "gravity" in forces:
                cv.arrow(p, g_tip); cv.add_obstacle([p, g_tip])
            if "tension" in forces:
                tt = p + u_in * self.tension(a) * mg_len
                cv.arrow(p, tt, color=cv.s["tension"]); cv.add_obstacle([p, tt])
            if "restoring" in forces and F > 1e-3:
                ft = p + t_dir * F
                cv.arrow(p, ft, color=cv.s["aux"]); cv.add_obstacle([p, ft])
                if guides and "gravity" in forces:
                    rp = p - u_in * radial
                    for q0, q1 in ((p, rp), (rp, g_tip), (ft, g_tip)):
                        cv.line([q0, q1], lw=0.45, ls=(0, (1.5, 1.5)), z=2)
                        cv.add_obstacle([q0, q1])
            ph = np.linspace(0, 2 * np.pi, 24)
            cv.add_obstacle(p + (ball_r + 0.02) * np.c_[np.cos(ph), np.sin(ph)])
        # 라벨 (장애물 등록 후): 이름 → 힘 라벨 → θ
        for i, a, p, u_in, t_dir in items:
            n = names[i] if names and i < len(names) else ""
            if n:
                g = ball_r + 0.2
                sx = -1 if a <= 0 else 1
                cv.text_avoid([(p + np.array([sx * g, 0]), "center", "center"),
                               (p + np.array([sx * g * 0.8, -g * 0.7]), "center", "center"),
                               (p + np.array([-sx * g, 0]), "center", "center")], n, size=name_size)
        for i, a, p, u_in, t_dir in items:
            n = names[i] if names and i < len(names) else ""
            g_tip = p + np.array([0, -mg_len])
            if "gravity" in forces and Lb["gravity"]:
                cv.text_avoid([(g_tip + np.array([0, -0.08]), "center", "top"),
                               (g_tip + np.array([0.08, 0.1]), "left", "center"),
                               (g_tip + np.array([-0.08, 0.1]), "right", "center")], Lb["gravity"])
            if "tension" in forces and Lb["tension"]:
                tt = p + u_in * self.tension(a) * mg_len
                side = np.array([-u_in[1], u_in[0]])
                cv.text_avoid([(tt + u_in * 0.05 + side * 0.18, "center", "center"),
                               (tt + u_in * 0.05 - side * 0.18, "center", "center"),
                               (tt + u_in * 0.2, "center", "center")], Lb["tension"].format(n=n))
            F = np.sin(np.deg2rad(abs(a))) * mg_len
            if "restoring" in forces and F > 1e-3 and Lb["restoring"]:
                ft = p + t_dir * F
                cv.text_avoid([(ft + np.array([0, -0.2]), "center", "center"),
                               (ft + np.array([0, 0.2]), "center", "center"),
                               (ft + t_dir * 0.12, "left" if t_dir[0] > 0 else "right", "center")],
                              Lb["restoring"].format(n=n))
        for lo, hi, r in theta_marks:
            cands = []
            for f in (0.3, 0.7, 0.5):
                m = np.deg2rad(lo + f * (hi - lo))
                cands.append((O + (r + 0.2) * np.array([np.cos(m), np.sin(m)]), "center", "center"))
            cv.text_avoid(cands, theta_label)
        for i, a, p, u_in, t_dir in items:
            ball(cv, p, ball_r)


# ---------------- 수평/비스듬히 던진 운동 (높이 h에서 지면 y=0) ----------------
class Launch:
    """높이 h(cm)에서 속력 v, 각 angle(°)로 던짐. g는 임의 단위(패널끼리 같으면 비교 가능).
    수평 던지기: angle=0.  x_land, t_land는 운동방정식으로 계산."""
    def __init__(self, h, v, angle=0.0, g=1.0, x0=0.0):
        self.h, self.v, self.g, self.x0 = h, v, g, x0
        a = np.deg2rad(angle)
        self.vx, self.vy = v * np.cos(a), v * np.sin(a)
        self.t_land = (self.vy + np.sqrt(self.vy ** 2 + 2 * g * h)) / g
        self.x_land = x0 + self.vx * self.t_land

    def pos(self, t):
        return np.array([self.x0 + self.vx * t, self.h + self.vy * t - 0.5 * self.g * t * t])

    def draw(self, cv, ball_r=0.1, v_cm=None, v_label=None, arrow_frac=0.55,
             drop_line=True, right_mark=True, R_label=None, ground_label="수평면",
             ground_ext=(0.35, 0.9), band=True, depth=0.3):
        """v_cm: 처음 속도 화살표 길이(cm). None이면 화살표 생략.
        R_label: 수평 도달거리 치수선 라벨(예 r"$R_1$")."""
        tt = np.linspace(0, self.t_land, 150)
        P = np.array([self.pos(t) for t in tt])
        cv.ax.plot(P[:, 0], P[:, 1], color=cv.s["path"], lw=0.7 * cv.k, ls=(0, (3, 2.5)), zorder=2)
        if arrow_frac:
            path_arrowhead(cv, P, arrow_frac)
        x0 = self.x0
        gx0, gx1 = x0 - ground_ext[0], self.x_land + ground_ext[1]
        if band:                                       # 수평면 띠 (2026-11-02 결정)
            cv.poly([(gx0, 0), (gx1, 0), (gx1, -depth), (gx0, -depth)], fc=cv.s["gray"], z=0.5)
        cv.line([(gx0, 0), (gx1, 0)], z=1)
        if ground_label:
            if band:
                cv.text((gx1 - 0.06, -depth / 2), ground_label, ha="right", va="center", size=8)
            else:
                cv.text((gx1 + 0.05, 0), ground_label, ha="left", va="center", size=8)
        if drop_line:
            cv.line([(x0, 0), (x0, self.h)], lw=0.5, ls=(0, (3, 2)), z=1)
            if right_mark:
                right_angle(cv, (x0, 0), (1, 0), (0, 1), size=0.13)
        if R_label:
            from annot import dim_gap        # 수능 관례: 치수선 가운데를 끊고 라벨 (CONVENTIONS 4장)
            dim_gap(cv, (x0, -depth if band else 0), (self.x_land, -depth if band else 0), R_label, offset=-0.42)
        if v_cm:
            p = self.pos(0); d = np.array([self.vx, self.vy]); d = d / np.linalg.norm(d)
            cv.arrow(p, p + d * v_cm, color=cv.s["force"])
            if v_label:
                cv.label_at(p + d * v_cm, d, v_label)
        ball(cv, self.pos(0), ball_r)


# ---------------- 낙하 실험 (처음 위치 → 바닥에 정지) ----------------
def drop_column(cv, x, h, name=None, mass_label=r"$m$", ball_r=0.19, ground_y=0.0,
                stop_label="정지", arrow_frac=0.55, start_dashed=True, fc=None):
    """높이 h에서 자유 낙하해 바닥에 정지한 물체. 처음 위치는 점선 원, 바닥 위치는 실선 공.
    mass_label은 공 안에 표시."""
    top = np.array([x, ground_y + h + ball_r])
    bot = np.array([x, ground_y + ball_r])
    cv.ax.add_patch(Circle(top, ball_r, fc="white", ec=cv.s["line"], lw=0.7 * cv.k,
                           ls=(0, (2, 1.5)) if start_dashed else "-", zorder=5))
    cv.line([top - np.array([0, ball_r]), bot + np.array([0, ball_r])], lw=0.5, ls=(0, (3, 2)), z=2)
    P = np.array([top - np.array([0, ball_r]), bot + np.array([0, ball_r])])
    path_arrowhead(cv, P, arrow_frac, size=0.11)
    cv.ax.add_patch(Circle(bot, ball_r, fc=fc or cv.s["ball"], ec=cv.s["ball_edge"],
                           lw=0.7 * cv.k, zorder=6))          # 글자를 넣으므로 하이라이트 없음
    if mass_label:
        n = len(mass_label.replace("$", ""))
        sz = 7.5 if n <= 1 else 6.3
        cv.text(top, mass_label, size=sz, z=12)
        cv.text(bot, mass_label, size=sz, z=12)
    if name:
        cv.text(top + np.array([0, ball_r + 0.17]), name)
    if stop_label:
        cv.text(bot + np.array([ball_r + 0.06, 0.12]), stop_label, ha="left", size=7.5)
    return top, bot

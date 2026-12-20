"""
발전기 모식도: 3D 좌표 -> 사투상(oblique) 2D 투영, 코일만 회전.
(원래 파일명: generator_발전기.py)

좌표계
  x : 자기장 방향 (N -> S, 오른쪽)
  z : 위쪽
  y : 회전축 방향 (지면 안쪽, 그림에서는 오른쪽 위로 비스듬히)
투영
  X = x + k*y*cos(alpha),  Y = z + k*y*sin(alpha)
  -> 시선 방향 d = (-k cos a, 1, -k sin a); 깊이 = y (작을수록 관찰자에 가까움)
코일 각 theta
  코일 폭방향 단위벡터 u = (cos theta, 0, sin theta)
  theta = 0 : 코일 면이 자기장과 나란함 (자속 0, 유도기전력 최대)
  theta 증가 = 슬립링 쪽(앞)에서 보았을 때 시계 반대 방향 회전
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
from matplotlib import font_manager as fm

# ---- 한글 폰트 ----
for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f or "NotoSansCJK-Medium" in f:
        fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["axes.unicode_minus"] = False

# ---- 기하 파라미터 ----
K, ALPHA = 0.5, np.deg2rad(38)
CA, SA = np.cos(ALPHA), np.sin(ALPHA)
DVIEW = np.array([-K * CA, 1.0, -K * SA])

R = 1.40      # 자극면(오목면) 반지름
H = 1.00      # 자석 높이의 절반
LX = 4.5      # 자석 바깥 끝 (그림에서 잘림)
D = 1.20      # 자석 깊이의 절반 (y: -D..D)
W = 1.10      # 코일 폭의 절반 (회전 반지름)
L = 1.25      # 코일 길이의 절반 (y: -L..L)
DELTA = 0.13  # 도선 인출부 간격의 절반
RHO = 0.25    # 슬립링 반지름
RING_W = 0.20
RING_A = (-2.20, -2.02)   # (앞면 y, 뒷면 y)  코일 쪽 링
RING_B = (-2.95, -2.77)   # 관찰자 쪽 링

STYLES = {
    "color": dict(N_front="#d23a32", N_top="#b52a25", N_face="#8e1c1c",
                  S_front="#2f6fc0", S_top="#1f5aa6",
                  edge="#222222", field="#2fa84a", coil="#c87533",
                  coil_edge="#6b3a14", ring="#c87533", ring_light="#e3a878",
                  ring_dark="#6b3a14", brush="#9aa3ad", axis="#222222",
                  arrow_rot="#111111", pole_txt="white", bg="white"),
    "mono": dict(N_front="#9a9a9a", N_top="#7d7d7d", N_face="#5e5e5e",
                 S_front="#d6d6d6", S_top="#bdbdbd",
                 edge="#000000", field="#000000", coil="#ffffff",
                 coil_edge="#000000", ring="#dddddd", ring_light="#ffffff",
                 ring_dark="#777777", brush="#bbbbbb", axis="#000000",
                 arrow_rot="#000000", pole_txt="black", bg="white"),
}


def proj(p):
    p = np.atleast_2d(p)
    return np.c_[p[:, 0] + K * p[:, 1] * CA, p[:, 2] + K * p[:, 1] * SA]


def inside_magnets(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    base = (np.abs(y) <= D) & (np.abs(z) <= H)
    r = np.sqrt(np.clip(R**2 - z**2, 0, None))
    inN = base & (x >= -LX) & (x <= -r)
    inS = base & (x <= LX) & (x >= r)
    return inN | inS


def hidden(mid):
    """중점에서 관찰자 쪽(-d)으로 광선을 쏘아 자석에 막히는지."""
    t = np.linspace(0.02, 4.5, 450)
    pts = mid[:, None, :] - t[None, :, None] * DVIEW[None, None, :]
    return inside_magnets(pts).any(axis=1)


def densify(pts, step=0.03):
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / step)))
        for i in range(1, n + 1):
            out.append(a + (b - a) * i / n)
    return np.array(out)


# ---------------- 자석 ----------------
def draw_magnets(ax, s):
    zs = np.linspace(-H, H, 60)
    # N 오목 자극면 (보이는 띠만)
    for z0, z1 in zip(zs[:-1], zs[1:]):
        zm = 0.5 * (z0 + z1)
        n = np.array([np.sqrt(R**2 - zm**2), 0, -zm]) / R
        if n @ DVIEW >= 0:
            continue
        x0, x1 = -np.sqrt(R**2 - z0**2), -np.sqrt(R**2 - z1**2)
        q = np.array([[x0, -D, z0], [x1, -D, z1], [x1, D, z1], [x0, D, z0]])
        shade = 0.55 + 0.45 * (-(n @ DVIEW) / np.linalg.norm(DVIEW))
        c = np.array(matplotlib.colors.to_rgb(s["N_face"])) * shade
        ax.add_patch(Polygon(proj(q), closed=True, fc=np.clip(c, 0, 1),
                             ec=np.clip(c, 0, 1), lw=0.3, zorder=1))
    # 자극면 가장자리(뒤쪽 호)
    arc_back = np.array([[-np.sqrt(R**2 - z**2), D, z] for z in zs])
    ax.plot(*proj(arc_back).T, color=s["edge"], lw=1.0, zorder=1.5)

    for sign, fk, tk in ((-1, "N_front", "N_top"), (1, "S_front", "S_top")):
        xa = lambda z: sign * np.sqrt(R**2 - z**2)
        # 윗면
        top = np.array([[xa(H), -D, H], [sign * LX, -D, H],
                        [sign * LX, D, H], [xa(H), D, H]])
        ax.add_patch(Polygon(proj(top), closed=True, fc=s[tk], ec=s["edge"],
                             lw=1.2, zorder=2, joinstyle="round"))
        # 앞면 (오목한 호 포함)
        arc = np.array([[xa(z), -D, z] for z in zs])
        front = np.vstack([[[sign * LX, -D, -H]], arc, [[sign * LX, -D, H]]])
        ax.add_patch(Polygon(proj(front), closed=True, fc=s[fk], ec=s["edge"],
                             lw=1.2, zorder=2, joinstyle="round"))
    # 극 표시
    for sign, txt in ((-1, "N"), (1, "S")):
        c = proj(np.array([sign * 2.35, -D, 0.0]))[0]
        ax.text(*c, txt, fontsize=34, fontweight="bold", style="italic",
                color=s["pole_txt"], ha="center", va="center", zorder=3,
                family="DejaVu Sans")


# -------------- 깊이 정렬되는 선 요소 --------------
class Scene:
    def __init__(self):
        self.segs = []   # (depth, p0_2d, p1_2d, style_key)
        self.extra = []  # (depth, callable)

    def add_line(self, pts3, style, dash=None, occlude=False):
        pts3 = densify(np.asarray(pts3, float))
        mid = 0.5 * (pts3[:-1] + pts3[1:])
        hid = hidden(mid) if occlude else np.zeros(len(mid), bool)
        p2 = proj(pts3)
        s_len = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p2, axis=0), axis=1))]
        for i in range(len(mid)):
            if hid[i]:
                continue
            if dash is not None:
                on, off = dash
                if (0.5 * (s_len[i] + s_len[i + 1])) % (on + off) > on:
                    continue
            self.segs.append((mid[i, 1], p2[i], p2[i + 1], style))
        return pts3, hid

    def add_extra(self, depth, fn):
        self.extra.append((depth, fn))

    def render(self, ax, linestyles, band=0.25):
        items = [(d, "seg", (a, b, st)) for d, a, b, st in self.segs]
        items += [(d, "fn", fn) for d, fn in self.extra]
        items.sort(key=lambda it: -it[0])
        # 깊이 띠 단위로 묶어서: halo -> outline -> core
        i, z = 0, 10
        while i < len(items):
            d0 = items[i][0]
            j = i
            group = []
            while j < len(items) and d0 - items[j][0] < band and items[j][1] == "seg":
                group.append(items[j]); j += 1
            if not group:            # 함수형 요소 (링, 화살촉 등)
                items[i][2](ax, z); z += 0.01; i += 1; continue
            for layer in ("halo", "outline", "core"):
                for _, _, (a, b, st) in group:
                    ls = linestyles[st].get(layer)
                    if ls is None:
                        continue
                    ax.plot([a[0], b[0]], [a[1], b[1]], color=ls[0], lw=ls[1],
                            solid_capstyle=ls[2], zorder=z)
                z += 0.01
            i = j


def arrowhead(ax, z, tip, direction, color, size=0.16, width=0.09):
    d = direction / np.linalg.norm(direction)
    nrm = np.array([-d[1], d[0]])
    base = tip - d * size
    tri = np.array([tip, base + nrm * width, base - nrm * width])
    ax.add_patch(Polygon(tri, closed=True, fc=color, ec="white", lw=0.8, zorder=z))


def ring_fn(y_front, y_back, s):
    def fn(ax, z):
        cf, cb = proj(np.array([0, y_front, 0]))[0], proj(np.array([0, y_back, 0]))[0]
        o = cb - cf
        phi0 = np.arctan2(o[1], o[0])
        a1 = np.linspace(phi0 + np.pi / 2, phi0 + 3 * np.pi / 2, 60)
        a2 = np.linspace(phi0 - np.pi / 2, phi0 + np.pi / 2, 60)
        sil = np.vstack([cf + RHO * np.c_[np.cos(a1), np.sin(a1)],
                         cb + RHO * np.c_[np.cos(a2), np.sin(a2)]])
        ax.add_patch(Polygon(sil, closed=True, fc=s["ring"], ec=s["edge"], lw=1.1, zorder=z))
        ax.add_patch(Circle(cf, RHO, fc=s["ring_light"], ec=s["edge"], lw=1.1, zorder=z + 0.001))
        ax.add_patch(Circle(cf, RHO * 0.62, fc=s["ring_dark"], ec=s["edge"], lw=0.9, zorder=z + 0.002))
    return fn


def brush_fn(y_front, y_back, s):
    def fn(ax, z):
        bw, bh = 0.10, 0.30
        box = np.array([[-bw, y_front, -RHO - bh], [bw, y_front, -RHO - bh],
                        [bw, y_front, -RHO], [-bw, y_front, -RHO]])
        side = np.array([[bw, y_front, -RHO - bh], [bw, y_back, -RHO - bh],
                         [bw, y_back, -RHO], [bw, y_front, -RHO]])
        ax.add_patch(Polygon(proj(side), closed=True, fc=s["brush"], ec=s["edge"], lw=0.9, zorder=z))
        ax.add_patch(Polygon(proj(box), closed=True, fc=s["brush"], ec=s["edge"], lw=0.9, zorder=z + 0.001))
    return fn


# ---------------- 한 장면 그리기 ----------------
def draw(theta_deg, style="color", fname=None, show_theta=False, ax=None):
    s = STYLES[style]
    th = np.deg2rad(theta_deg)
    u = np.array([np.cos(th), 0, np.sin(th)])       # 코일 폭 방향
    ey = np.array([0, 1.0, 0])
    C = lambda uu, yy: uu * u + yy * ey

    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(10.2, 6.0), dpi=100)
        fig.patch.set_facecolor(s["bg"])
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-3.45, 3.75); ax.set_ylim(-2.0, 2.25)

    draw_magnets(ax, s)
    sc = Scene()
    lst = {
        "coil": dict(halo=("white", 7.5, "butt"), outline=(s["coil_edge"], 5.0, "butt"),
                     core=(s["coil"], 2.8, "round")),
        "field": dict(core=(s["field"], 2.6, "round")),
        "axis": dict(core=(s["axis"], 1.1, "butt")),
        "rot": dict(core=(s["arrow_rot"], 2.0, "round")),
    }

    # 자기장 화살표 (고정)
    for zf in (-0.72, -0.24, 0.24, 0.72):
        yf = 0.0
        xa = np.sqrt(R**2 - zf**2)
        p0, p1 = np.array([-xa, yf, zf]), np.array([xa - 0.02, yf, zf])
        sc.add_line([p0, p1 - np.array([0.28, 0, 0])], "field")
        tip2 = proj(p1)[0]
        dir2 = tip2 - proj(p1 - np.array([0.3, 0, 0]))[0]
        sc.add_extra(yf - 1e-3, lambda ax_, z, t=tip2, d=dir2:
                     arrowhead(ax_, z, t, d, s["field"], 0.24, 0.09))

    # 회전축 (점선)
    sc.add_line([[0, RING_B[0] - 0.75, 0], [0, D + 2.35, 0]], "axis", dash=(0.10, 0.07))

    # 코일 + 인출선
    coil = [C(DELTA, -L), C(W, -L), C(W, L), C(-W, L), C(-W, -L), C(-DELTA, -L)]
    sc.add_line(coil, "coil")
    sc.add_line([C(DELTA, -L), C(DELTA, RING_A[1] + 0.02)], "coil")
    sc.add_line([C(-DELTA, -L), C(-DELTA, RING_B[1] + 0.02)], "coil")

    # 슬립링과 브러시 (링은 회전해도 모양이 같음)
    for rf, rb in (RING_A, RING_B):
        sc.add_extra(rf + 0.001, brush_fn(rf, rb, s))
        sc.add_extra(rf, ring_fn(rf, rb, s))

    # 회전 방향 화살표 (theta 증가 방향 = 앞에서 보아 반시계)
    yr, rr = D + 1.95, 0.30
    ph = np.deg2rad(np.linspace(110, 400, 80))
    arc = np.c_[rr * np.cos(ph), np.full_like(ph, yr), rr * np.sin(ph)]
    sc.add_line(arc, "rot")
    tip = proj(arc[-1])[0]; dirr = tip - proj(arc[-4])[0]
    sc.add_extra(yr - 0.01, lambda ax_, z: arrowhead(ax_, z, tip, dirr, s["arrow_rot"], 0.17, 0.08))

    # 점 P : 코일 앞쪽 오른편 모서리 (theta=0일 때 원본과 같은 위치)
    Pp = C(W, -L)
    P2 = proj(Pp)[0]
    sc.add_extra(-L - 0.01, lambda ax_, z: ax_.add_patch(
        Circle(P2, 0.055, fc="black", ec="white", lw=0.8, zorder=z)))
    sc.render(ax, lst)

    # ---- 글자 (가림 없음) ----
    # P에서 뻗은 두 도선 방향과 가장 멀리 떨어진 방향에 라벨 배치
    e1 = proj(C(0, -L))[0] - P2; e2 = proj(C(W, L))[0] - P2
    e1, e2 = e1 / np.linalg.norm(e1), e2 / np.linalg.norm(e2)
    cands = [np.array([np.cos(a), np.sin(a)]) for a in np.deg2rad(np.arange(0, 360, 15))]
    v = max(cands, key=lambda c: min(np.arccos(np.clip(c @ e1, -1, 1)),
                                     np.arccos(np.clip(c @ e2, -1, 1)))
            + 0.15 * (c @ np.array([0, -1])))
    ax.text(P2[0] + 0.22 * v[0], P2[1] + 0.22 * v[1], "P", fontsize=20, ha="center", va="center",
            zorder=50, family="DejaVu Sans")
    ax.text(-0.95, 1.55, "코일", fontsize=19, ha="center", va="center", zorder=50)
    lab = proj(np.array([0, yr, 0]))[0]
    ax.text(lab[0] + 0.50, lab[1] + 0.05, "코일의 회전 방향", fontsize=17,
            ha="left", va="center", zorder=50)
    if show_theta:
        ax.text(-3.35, -1.9, f"θ = {theta_deg:.0f}°", fontsize=14, zorder=50,
                family="DejaVu Sans")

    if own:
        fig.tight_layout(pad=0.2)
        if fname:
            fig.savefig(fname, dpi=300, facecolor=s["bg"])
            plt.close(fig)
        return fig, ax


if __name__ == "__main__":
    import sys
    th = float(sys.argv[1]) if len(sys.argv) > 1 else 0
    st = sys.argv[2] if len(sys.argv) > 2 else "color"
    draw(th, st, f"gen_{st}_{int(th)}.png")

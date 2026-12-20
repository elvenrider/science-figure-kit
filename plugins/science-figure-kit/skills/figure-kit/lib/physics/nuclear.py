"""핵반응 모식도 부품: 원자핵(양성자·중성자 구 뭉치), 자유 핵자, 섬광(반응 지점), 광자(물결 화살표), 범례.
핵자 수는 모식적으로 줄여 그릴 수 있다(예: 우라늄 235개 대신 40개, 양성자:중성자 비율만 유지)."""
import numpy as np
from matplotlib.patches import Circle, Polygon

GOLD = np.deg2rad(137.508)


def nucleon(cv, p, kind, r=0.075, z=6):
    fc = cv.s["proton"] if kind == "p" else cv.s["neutron"]
    cv.ax.add_patch(Circle(p, r, fc=fc, ec=cv.s["nucleon_edge"], lw=0.45 * cv.k, zorder=z))
    if cv.style == "color":
        cv.ax.add_patch(Circle(np.asarray(p) + r * np.array([-0.32, 0.32]), r * 0.3,
                               fc="white", ec="none", alpha=0.7, zorder=z + 0.001))


def nucleus(cv, center, Z, N, r=0.075, seed=0, z=6):
    """Z개 양성자 + N개 중성자를 해바라기(phyllotaxis) 배치로 뭉쳐 그림. 앞뒤 느낌을 위해
    바깥→안쪽 순서로 그려 가운데가 앞에 오게 한다. 반환: 핵의 대략적 반지름(cm)."""
    A = Z + N
    rng = np.random.default_rng(seed)
    kinds = np.array(["p"] * Z + ["n"] * N); rng.shuffle(kinds)
    c = r * 1.05
    idx = np.arange(A)
    pts = np.c_[c * np.sqrt(idx + 0.5) * np.cos(idx * GOLD), c * np.sqrt(idx + 0.5) * np.sin(idx * GOLD)]
    pts += rng.normal(0, r * 0.08, pts.shape)
    order = np.argsort(-np.linalg.norm(pts, axis=1))
    C = np.asarray(center, float)
    for k, i in enumerate(order):
        nucleon(cv, C + pts[i], kinds[i], r, z=z + k * 0.001)
    R = c * np.sqrt(A) + r
    cv.add_obstacle(C + R * np.c_[np.cos(np.linspace(0, 2 * np.pi, 30)), np.sin(np.linspace(0, 2 * np.pi, 30))])
    return R


def flash(cv, p, R=0.28, n=10, z=5):
    """반응 지점 섬광(별 모양)"""
    a = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False)
    rr = np.where(np.arange(2 * n) % 2 == 0, R, R * 0.55)
    pts = np.asarray(p) + np.c_[rr * np.cos(a + 0.2), rr * np.sin(a + 0.2)]
    cv.ax.add_patch(Polygon(pts, closed=True, fc=cv.s["flash"], ec=cv.s["flash_edge"],
                            lw=0.5 * cv.k, zorder=z))


def photon(cv, p0, p1, waves=3.5, amp=0.05, label=None, z=7):
    """물결 화살표(감마선/에너지)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0; L = np.linalg.norm(d); u = d / L; n = np.array([-u[1], u[0]])
    s = np.linspace(0, L - 0.1, 120)
    pts = p0 + np.outer(s, u) + np.outer(amp * np.sin(2 * np.pi * waves * s / (L - 0.1)), n)
    cv.ax.plot(pts[:, 0], pts[:, 1], color=cv.s["photon"], lw=0.8 * cv.k, zorder=z)
    cv.arrow(pts[-1] - u * 0.02, p1, color=cv.s["photon"], lw=0.8, head=0.11, z=z)
    cv.add_obstacle(pts)
    if label:
        cv.label_at(p1, u, label, size=7.5)


def path(cv, p0, p1, gap0=0.0, gap1=0.0, head=0.1, lw=0.6):
    """입자 이동 경로 화살표 (양 끝 입자 반지름만큼 띄움)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    u = (p1 - p0) / np.linalg.norm(p1 - p0)
    a, b = p0 + u * gap0, p1 - u * gap1
    cv.arrow(a, b, color=cv.s["line"], lw=lw, head=head, z=3)
    cv.add_obstacle([a, b])


def legend(cv, p, items, r=0.075, dy=0.0, dx=1.3, size=7.5):
    """items: [("p", "양성자"), ("n", "중성자"), ("e", "양전자")] 가로로 배치"""
    x = np.asarray(p, float)
    for kind, text in items:
        if kind in ("p", "n"):
            nucleon(cv, x, kind, r)
        elif kind == "e":
            cv.ax.add_patch(Circle(x, r * 0.5, fc=cv.s["positron"], ec="none", zorder=6))
        cv.text(x + np.array([r + 0.08, 0]), text, ha="left", size=size)
        x = x + np.array([dx, dy])


def simple_nucleus(cv, center, radius, z=6, fc=None):
    """자세한 핵자 없이 원 하나로 그린 원자핵 (컬러: 은은한 하이라이트)"""
    C = np.asarray(center, float)
    cv.ax.add_patch(Circle(C, radius, fc=fc or cv.s.get("nucleus", cv.s["proton"]),
                           ec=cv.s["nucleon_edge"], lw=0.6 * cv.k, zorder=z))
    if cv.style == "color":
        cv.ax.add_patch(Circle(C + radius * np.array([-0.35, 0.35]), radius * 0.28,
                               fc="white", ec="none", alpha=0.45, zorder=z + 0.001))
    cv.add_obstacle(C + radius * np.c_[np.cos(np.linspace(0, 2 * np.pi, 30)), np.sin(np.linspace(0, 2 * np.pi, 30))])
    return radius

"""평가원 2027 9월 물리학I 4번 재현: 매질 A→B로 굴절하는 물결파 파면, 진행 방향(점선), θ1·θ2.
파면 기울기·간격은 스넬 법칙으로 계산 (θ1 < θ2 → B에서 더 빠름)."""
import _path  # noqa: F401
import numpy as np
from core import Canvas, unit
from optics import medium, refracted_wavefronts, ray
from motion2d import right_angle
from annot import angle


def draw(fname="재현_9월_I4.png", th1=25, th2=45, lam1=0.55, W=4.8, H=2.1):
    cv = Canvas((-0.1, W + 0.1), (-H - 0.1, H + 0.1))
    A = [(0, 0), (W, 0), (W, H), (0, H)]; B = [(0, -H), (W, -H), (W, 0), (0, 0)]
    medium(cv, A, shade="dark", name="A"); medium(cv, B, shade="light", name="B")
    n2 = np.sin(np.radians(th1)) / np.sin(np.radians(th2))     # n1 = 1
    k1 = unit(-90 + th1)                                        # 파면이 경계와 θ1 → 진행 방향은 법선과 θ1
    b0 = np.array([2.3, 0.0])
    sb = lam1 / np.sin(np.radians(th1))                          # 경계 위 파면 끝 간격 (두 매질 같음)
    info = refracted_wavefronts(cv, A, B, b0, (1, 0), k1, lam1, 1.0, n2)
    k2 = info["k2"]
    P0 = b0 - k1 * 2.3; P1 = b0 + k2 * 2.6                       # 진행 방향 점선 (파면 하나를 지나는 점에서 시작)
    ray(cv, [P0, b0, P1], ls="--")
    e1 = np.array([-k1[1], k1[0]]); e2 = np.array([-k2[1], k2[0]])
    right_angle(cv, b0 - k1 * lam1 * 3, e1 if e1[1] > 0 else -e1, -k1, size=0.14)
    right_angle(cv, b0 + k2 * info["lam2"] * 2, e2 if e2[1] < 0 else -e2, -k2, size=0.14)
    anchors = [(b0 - k1 * f, (1, 0)) for f in np.arange(0.6, 2.2, 0.1)] + \
              [(b0 - k1 * f, (-1, 0)) for f in np.arange(0.6, 2.2, 0.1)]
    cv.label("진행 방향", anchors=anchors, gap=0.12, room=0.1, halo=True)
    q1 = b0 + np.array([sb, 0])                                  # θ1: 진행선 오른쪽 파면 끝
    a_front1 = np.degrees(np.arctan2(*(e1 if e1[1] > 0 else -e1)[::-1]))
    angle(cv, q1, 0, a_front1, r"$\theta_1$", r=0.42)
    q2 = b0 - np.array([sb, 0])                                  # θ2: 진행선 왼쪽 파면 끝
    a_front2 = np.degrees(np.arctan2(*(e2 if e2[1] < 0 else -e2)[::-1])) % 360
    angle(cv, q2, a_front2, 360, r"$\theta_2$", r=0.42) if a_front2 > 270 else angle(cv, q2, 180, a_front2, r"$\theta_2$", r=0.42)
    cv.save(fname)

"""평가원 2027 6월 물리학I 9번 재현: A에서 B로 수직 입사 → B·C 경계 전반사 → A·B 경계에 임계각 θc로 입사.
각은 광선 추적(스넬·전반사)으로 계산: 반사 후 윗면 입사각 = 2θ0 = θc."""
import _path  # noqa: F401
import numpy as np
from core import Canvas
from optics import Medium, medium, boundary, trace, ray, normal
from motion2d import right_angle
from annot import angle


def draw(fname="재현_6월_I9.png", th0=30, W=4.2, Ha=1.3):
    D = W * np.tan(np.radians(th0))
    cv = Canvas((-0.1, W + 0.1), (-D - 0.1, Ha + 0.1))
    nB = 1.5
    nA = nB * np.sin(np.radians(2 * th0))                       # 윗면 입사각 2θ0가 임계각
    nC = nB * np.sin(np.radians(th0)) * 0.8                     # 경사면 입사각 θ0에서 전반사
    mA = Medium([(0, 0), (W, 0), (W, Ha), (0, Ha)], n=nA, shade="light", name="A")
    mB = Medium([(0, 0), (W, -D), (W, 0)], n=nB, shade="white", name="B")
    mC = Medium([(0, 0), (0, -D), (W, -D)], n=nC, shade="dark", name="C")
    for m in (mA, mB, mC):
        m.draw(cv)
    boundary(cv, (0, 0), (W, 0)); boundary(cv, (0, 0), (W, -D))
    x0 = 1.45
    pts, ev = trace([mA, mB, mC], (x0, Ha - 0.25), (0, -1), length=20, max_events=3)
    assert ev[1]["tir"] and np.isclose(ev[2]["theta_in"], 2 * th0)
    path = np.array(pts[:4])
    ray(cv, path)
    cv.label("P", near=path[0], roman=True, dirs=[(0, 1), (1, 0)], gap=0.06)
    right_angle(cv, path[1], (-1, 0), (0, 1), size=0.12)
    top = path[3]
    normal(cv, top, (0, 1), L=0.55)
    right_angle(cv, top, (1, 0), (0, 1), size=0.12)
    angle(cv, (0, 0), -th0, 0, r"$\theta_0$", r=0.55)
    back = np.degrees(np.arctan2(*(path[2] - top)[::-1])) % 360
    angle(cv, top, back, 270, r"$\theta_\mathrm{c}$", r=0.42)
    cv.save(fname)

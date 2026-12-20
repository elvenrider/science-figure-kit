"""평가원 2027 9월 물리학I 17번 (가) 재현: 직선 도선 P, Q (수직으로 교차), xy 좌표."""
import _path  # noqa: F401
import numpy as np
from core import Canvas, deg, unit
from em2d import wire
from motion2d import right_angle
from annot import angle


def draw(fname="재현_I17.png", d=1.0):
    cv = Canvas((-4.6, 4.6), (-2.9, 4.3))
    c = cv.s["line"]
    cv.arrow((-4.4, 0), (4.3, 0), color=c, lw=0.6, head=0.14)
    cv.arrow((0, -1.9), (0, 4.0), color=c, lw=0.6, head=0.14)
    cv.text((4.3, -0.25), r"$x$"); cv.text((-0.25, 4.0), r"$y$")
    X = np.array([0.0, np.sqrt(3) * d])                       # 교점 (0, √3 d)
    uQ, uP = unit(30), unit(120)
    wire(cv, X - uP * 4.0, X + uP * 1.9)          # P 먼저 (아래)
    wire(cv, X - uQ * 4.2, X + uQ * 3.3)          # Q가 위로 지나감 (원본과 같음)
    right_angle(cv, X, uP, -uQ, size=0.18)
    for x, lab in ((-3 * d, r"$-3d$"), (d, r"$d$")):
        cv.line([(x, -0.07), (x, 0.07)], lw=0.6)
        cv.label(lab, near=(x, -0.07), dirs=[(0, -1), (0.6, -1), (-0.6, -1)], gap=0.06)
    cv.text((-0.25, -0.3), r"$0$")
    angle(cv, (-3 * d, 0), 0, 30, deg(30), r=0.55)
    angle(cv, (d, 0), 120, 180, deg(60), r=0.4)
    P_end = X + uP * 1.9; Q_end = X + uQ * 3.3
    cv.name(P_end + np.array([-0.35, -0.3]), "P"); cv.text(P_end + np.array([-0.35, 0.25]), r"$I_0$")
    cv.name(Q_end + np.array([0.15, -0.35]), "Q")
    cv.panel((0, -2.65), "(가)")
    cv.save(fname)

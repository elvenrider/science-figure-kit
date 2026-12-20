"""평가원 2027 9월 물리학I 19번 (가) 재현: 빗면-수평면-급경사, 도르래 2개, 상자 A·B·C, 실."""
import _path  # noqa: F401
import numpy as np
from core import Canvas, unit
from parts2d import Incline, Box
from pulley import Pulley


def draw(fname="재현_I19.png"):
    Lc, Rc = np.array([0.0, 0.0]), np.array([3.4, 0.0])
    incA = Incline(40, 3.4, origin=Lc + 3.4 * unit(220), direction=+1)
    incC = Incline(80, 2.6, origin=Rc + 2.6 * unit(-80), direction=-1)
    cv = Canvas((-2.9, 4.4), (-2.9, 0.9))
    for a, b in ((incA.O, Lc), (Lc, Rc), (Rc, incC.O)):
        cv.line([a, b], z=2)
    w, h = 0.5, 0.42
    A = Box.on_incline(incA, 0.8, w, h); A.draw(cv, label="A")
    B = Box(w, h, base=(1.0, 0.0)); B.draw(cv, label="B")
    C = Box.on_incline(incC, 1.9, w, h); C.draw(cv, label="C")
    pL = Pulley.at_corner(Lc, (1, 0), unit(220), h / 2, h / 2, 0.11)
    pR = Pulley.at_corner(Rc, (-1, 0), unit(-80), h / 2, h / 2, 0.11)
    pL.draw(cv); pR.draw(cv)
    pL.strings(cv, B.face("down"), A.face("up"))
    pR.strings(cv, B.face("up"), C.face("up"))
    cv.label("p", near=[(1.3, h / 2), (3.3, h / 2)], roman=True, dirs=[(0, 1)], gap=0.08)
    cv.text((2.35, -0.22), "수평면", size=8)
    a = A.face("top") + incA.n * 0.25 - incA.t * 0.1
    cv.arrow(a, a + incA.t * 0.45)
    b = B.face("up") + np.array([0.08, 0.15]) + np.array([0, 0.15])
    cv.arrow(b, b + np.array([0.5, 0]))
    c = C.face("top") + incC.n * 0.25
    cv.arrow(c, c - incC.t * 0.45)
    cv.panel((0.6, -2.7), "(가)")
    cv.save(fname)

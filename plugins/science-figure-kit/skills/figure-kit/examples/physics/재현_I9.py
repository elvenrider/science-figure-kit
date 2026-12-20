"""평가원 2027 9월 물리학I 9번 재현: 벽, 수평면, 점선(이전 위치) 상자, 점 p·q."""
import _path  # noqa: F401
import numpy as np
from core import Canvas
from parts2d import Box
from surfaces import floor, wall
from annot import point


def row(cv, y, name, mass, v_left, v_right, x_dash=1.0, x_solid=4.6):
    wall(cv, 0.0, y, y + 0.9, side="left", label="벽")
    floor(cv, 0.0, 6.6, y=y)
    w, h = 0.55, 0.45
    Box(w, h, base=(x_dash, y), dashed=True).draw(cv, label=mass)
    Box(w, h, base=(x_solid, y)).draw(cv, label=mass)
    for x in (x_dash, x_solid):
        cv.name((x, y + h + 0.2), name)
    a = np.array([x_dash - w / 2, y + h * 0.55])
    cv.arrow(a, a + np.array([-0.55, 0]))
    cv.label(v_left, near=[a, a + np.array([-0.55, 0])], dirs=[(0, 1), (0, -1)], gap=0.06)
    b = np.array([x_solid + w / 2, y + h * 0.55])
    cv.arrow(b, b + np.array([0.55, 0]))
    if v_right:
        cv.label(v_right, near=[b, b + np.array([0.55, 0])], dirs=[(0, 1), (1, 0)], gap=0.06)
    for x, nm in ((2.15, "p"), (2.75, "q")):
        point(cv, (x, y), nm, offset=(0, -0.2))


def draw(fname="재현_I9.png"):
    cv = Canvas((-0.5, 6.8), (-0.5, 3.0))
    row(cv, 1.7, "A", r"$m$", r"$3v$", r"$v$")
    row(cv, 0.0, "B", r"$2m$", r"$v$", None)
    cv.save(fname)

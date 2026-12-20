"""평가원 2027 9월 물리학I 20번 (가) 재현: x축 위 점전하 A, B(+), C와 B에 작용하는 전기력 F0."""
import _path  # noqa: F401
from core import Canvas
from charges import x_axis, point_charge, charge_force


def draw(fname="재현_9월_I20.png", d=1.2):
    cv = Canvas((-0.6, 4.6), (-0.9, 0.8))
    x_axis(cv, -0.5, 4.3, 0, ticks={0: r"$0$", d: r"$d$", 2 * d: r"$2d$", 3 * d: r"$3d$"}, skip=(0, 2 * d, 3 * d))
    point_charge(cv, (0, 0), "A"); point_charge(cv, (2 * d, 0), "B", sign="+"); point_charge(cv, (3 * d, 0), "C")
    charge_force(cv, (2 * d, 0), +1, 0.75, r"$F_0$")
    cv.panel((1.9, -0.72), "(가)")
    cv.save(fname)

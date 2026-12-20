"""평가원 2027 9월 물리학I 16번 회로 재현: LED D1~D4, 전원 2개, 저항, 스위치 S1(a/b), S2(c/d)."""
import _path  # noqa: F401
from core import Canvas
from circuit import wires, led, terminal, lever, resistor, battery


def draw(fname="재현_9월_I16.png"):
    cv = Canvas((-0.3, 4.4), (-0.3, 4.3))
    for x, (t, b), k in zip((0.4, 1.4, 2.4, 3.4), (("n", "p"), (None, "X"), (None, None), (None, None)), "1234"):
        up, dn = led(cv, (x, 3.3), top=t, bottom=b, name=rf"$\mathrm{{D}}_{k}$")
        wires(cv, [up, (x, 4.0)])
    wires(cv, [(0.4, 4.0), (3.4, 4.0)])
    wires(cv, [(0.4, 2.92), (0.4, 0.6)], [(1.4, 2.92), (1.4, 2.2), (0.4, 2.2)], [(1.4, 2.2), (2.1, 2.2)])
    terminal(cv, (2.15, 2.2), "c"); terminal(cv, (2.75, 2.2), "d")
    wires(cv, [(2.8, 2.2), (3.4, 2.2), (3.4, 2.92)], [(2.4, 2.92), (2.4, 2.6)])
    lever(cv, (2.4, 2.6), (2.4, 2.0))
    cv.label(r"$\mathrm{S}_2$", near=(2.4, 2.6), dirs=[(1, 0.3), (-1, 0.3)], gap=0.08)
    resistor(cv, (0.4, 0.6), (1.4, 0.6))
    wires(cv, [(1.4, 1.25), (1.4, 0.1)])
    battery(cv, (1.4, 1.25), (2.2, 1.25), plus="P0"); battery(cv, (1.4, 0.1), (2.2, 0.1), plus="P0")
    wires(cv, [(2.2, 1.25), (2.2, 1.1)], [(2.2, 0.1), (2.2, 0.25)])
    terminal(cv, (2.25, 1.05), "a", dirs=[(1, -0.3), (1, 0)]); terminal(cv, (2.25, 0.3), "b", dirs=[(1, 0), (1, 0.3)])
    lever(cv, (3.0, 0.65), (2.1, 0.65))
    cv.label(r"$\mathrm{S}_1$", near=(3.0, 0.65), dirs=[(0, -1), (0, 1)], gap=0.1)
    wires(cv, [(3.05, 0.65), (3.4, 0.65), (3.4, 2.2)])
    cv.save(fname)

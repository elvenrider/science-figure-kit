"""평가원 2027 6월 물리학I 10번 (가) 재현: 천장 도르래, 실, 상자, 용수철 S, 길이 표시 d.
글자(상자 바깥 이름, S, d)는 요청으로 등록 → 저장 때 한꺼번에 배치 (CONVENTIONS 7-1)."""
import _path  # noqa: F401
from core import Canvas
from parts2d import Box
from surfaces import floor, ceiling_band
from pulley import Pulley
from spring import spring


def draw(fname="재현_6월_I10.png"):
    cv = Canvas((-0.4, 3.7), (-0.6, 4.6))
    ceiling_band(cv, 0, 3.3, 4.2, label=None)
    floor(cv, 0, 3.3, 0)
    p = Pulley.on_ceiling(1.5, 4.2, 0.32, drop=0.55)
    p.draw(cv)
    A = Box(0.6, 0.4, base=(1.18, 1.1)); B = Box(0.6, 0.4, base=(1.82, 2.55)); C = Box(0.6, 0.4, base=(1.82, 0))
    for box, m, nm, sides in ((A, r"$3m$", "A", ("left", "right")), (B, r"$m_\mathrm{B}$", "B", ("right", "left")),
                              (C, r"$m_\mathrm{C}$", "C", ("right", "left"))):
        box.draw(cv, label=m)
        box.name_label(cv, nm, sides=sides)
    p.rope(cv, A.face("top"), B.face("top"), cw=True)
    cv.label("실", near=[A.face("top"), (A.face("top")[0], 3.65)], dirs=[(-1, 0)], gap=0.08, size=8)
    spring(cv, B.face("bottom"), C.face("top"), n=10, r=0.12, lead=0.25, label="S")
    for y in (2.2, 1.95):                                       # 늘어난 길이 d 보조선
        cv.line([(2.0, y), (2.6, y)], lw=0.5, ls=(0, (3, 2)))
    cv.label(r"$d$", near=[(2.6, 2.2), (2.6, 1.95)], dirs=[(1, 0)], gap=0.06)
    cv.save(fname)

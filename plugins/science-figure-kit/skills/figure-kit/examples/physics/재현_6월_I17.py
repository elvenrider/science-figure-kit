"""평가원 2027 6월 물리학I 17번 재현: 높이 4h 평면(둥근 모서리 레일), 압축 용수철 P·Q, 마찰 구간 Ⅰ·Ⅱ,
점 r·s(높이 h), 높이 치수 H·4h·h. 글자는 모두 요청으로 등록 → 저장 때 한꺼번에 배치."""
import _path  # noqa: F401
import numpy as np
from core import Canvas
from parts2d import Box
from track import Track, level_line, height_dim
from spring import spring


def draw(fname="재현_6월_I17.png", h=0.41):
    H4 = 4 * h
    tr = Track([(0, 0), (1.55, 0), (3.25, H4), (5.6, H4), (6.5, 0), (9.1, 0)], r=0.25)
    cv = Canvas((-0.2, 9.3), (-0.75, H4 + 0.75))
    tr.draw(cv)
    w, bh = 0.46, 0.4
    # 높이 기준 점선 (바닥, 높이 h)
    x_foot_l, x_foot_r = tr.at_x(1.6)[0][0], 6.5
    level_line(cv, 1.55, 6.5, 0.0)
    s_r = tr.s_at_x(1.55 + 1.7 * h / H4)
    s_s = tr.s_at_x(6.5 - 0.9 * h / H4)
    pr, _ = tr.at(s_r); ps, _ = tr.at(s_s)
    level_line(cv, pr[0], ps[0], h)
    # 마찰 구간 Ⅰ (왼쪽 빗면, 높이 H 구간) + H 치수
    yI0, yI1 = 2.2 * h, 3.25 * h
    sI0 = tr.s_at_x(1.55 + 1.7 * yI0 / H4); sI1 = tr.s_at_x(1.55 + 1.7 * yI1 / H4)
    tr.friction(cv, sI0, sI1, label=r"마찰 구간 $\mathrm{I}$")
    xI1 = tr.at(sI1)[0][0]
    level_line(cv, tr.at(sI0)[0][0], xI1 + 0.75, yI0); level_line(cv, xI1, xI1 + 0.75, yI1)
    height_dim(cv, xI1 + 0.6, yI0, yI1, r"$H$")
    # 마찰 구간 Ⅱ (오른쪽 바닥)
    tr.friction(cv, tr.s_at_x(7.0), tr.s_at_x(7.7), label=r"마찰 구간 $\mathrm{II}$")
    # 높이 4h, h
    height_dim(cv, 4.35, 0.0, H4, r"$4h$")
    height_dim(cv, 5.05, 0.0, h, r"$h$")
    # 평면 위: A, P, B (점선 = 처음 위치), 질량은 위에
    xa, xb = 3.95, 5.0
    A0 = Box(w, bh, base=(xa, H4), dashed=True).draw(cv, label="A")
    B0 = Box(w, bh, base=(xb, H4), dashed=True).draw(cv, label="B")
    spring(cv, A0.face("up"), B0.face("down"), n=11, r=0.1, lead=0.0, plates=True, label="P", label_side=+1)
    cv.label(r"$m$", near=A0.corners, dirs=[(0, 1)], gap=0.06)
    cv.label(r"$2m$", near=B0.corners, dirs=[(0, 1)], gap=0.06)
    for box, sgn in ((A0, -1), (B0, +1)):
        a = box.face("down" if sgn < 0 else "up") + np.array([0.12 * sgn, 0])
        cv.arrow(a, a + np.array([0.4 * sgn, 0]))
    # 빗면 위: A(점선, r), B(실선, s)
    tr.box(cv, s_r - 0.12, w, bh, label="A", dashed=True)
    tr.point(cv, s_r, "r")
    tr.box(cv, s_s + 0.1, w, bh, label="B")
    tr.point(cv, s_s, "s")
    # 바닥: 왼쪽 A(←), 오른쪽 B(점선, ←)와 벽에 붙은 Q
    A1 = Box(w, bh, base=(0.65, 0)).draw(cv, label="A")
    a = A1.face("down") + np.array([-0.08, 0]); cv.arrow(a, a + np.array([-0.4, 0]))
    B1 = Box(w, bh, base=(8.15, 0), dashed=True).draw(cv, label="B")
    b = B1.face("down") + np.array([-0.08, 0]); cv.arrow(b, b + np.array([-0.4, 0]))
    cv.line([(9.1, 0), (9.1, 0.5)], z=2)                           # 벽(얇은 선)
    spring(cv, (8.45, bh / 2), (9.1, bh / 2), n=10, r=0.1, lead=0.0, plates=True, label="Q", label_side=+1)
    cv.text((9.1, -0.08), "수평면", ha="right", va="top", size=8)
    cv.save(fname)

"""평가원 2027 9월 물리학I 18번 (가) 재현: 빗면, 마찰 구간, 흰/회색 상자, 점 p·q·r, 끊긴 치수선."""
import _path  # noqa: F401
from core import Canvas
from parts2d import Incline, Box
from surfaces import friction_zone
from annot import dim_gap, point


def draw(fname="재현_I18.png", th=35, L=1.6):
    inc = Incline(th, 6.8, origin=(0, 0), direction=-1)        # 왼쪽 위로 올라감
    top = inc.along(inc.L)
    cv = Canvas((top[0] - 0.4, 0.6), (-0.9, top[1] + 0.6))
    cv.line([inc.O, top], z=2)
    s_p, s_q, s_r = 6.2, 6.2 - 2 * L, 6.2 - 3 * L                # 빗면 따라 잰 위치 (아래로 갈수록 작음)
    friction_zone(cv, inc, 0.3, s_q, label="마찰 구간", label_at=0.25)
    A = Box.on_incline(inc, s_p + 0.05, 0.5, 0.42)
    B = Box.on_incline(inc, s_q + 0.05, 0.5, 0.42, fill="gray")
    A.draw(cv, label="A"); B.draw(cv, label="B")
    down = -inc.t
    for box, s in ((A, s_p), (B, s_q)):
        a = box.face("bottom") + inc.n * 0.7 + down * 0.35
        cv.arrow(a, a + down * 0.45); cv.label_at(a + down * 0.45, inc.n, r"$v$", gap=0.08)
    for s, nm in ((s_p, "p"), (s_q, "q"), (s_r, "r")):
        point(cv, inc.along(s))
        cv.label(nm, near=inc.along(s), roman=True, gap=0.08,
                 dirs=[-inc.n - inc.t * 0.6, -inc.n, -inc.n + inc.t * 0.6, inc.n + inc.t])
    dim_gap(cv, inc.along(s_q), inc.along(s_p), r"$2L$", offset=0.7)
    dim_gap(cv, inc.along(s_r), inc.along(s_q), r"$L$", offset=0.7)
    cv.panel(((top[0] + inc.O[0]) / 2, -0.75), "(가)")
    cv.save(fname)

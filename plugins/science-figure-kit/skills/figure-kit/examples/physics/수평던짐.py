"""수평으로 던진 물체 (가)(나): 같은 높이, 처음 속력만 다름 → 도달거리 ∝ 속력."""
import _path  # noqa: F401
import numpy as np
from core import Canvas
from motion2d import Launch


def draw(style="mono", fname="수평던짐.png", h=2.2, R1=1.6, ratio=2.0,
         v_cm1=0.45, R_labels=(r"$R_1$", r"$R_2$"), panel_labels=("(가)", "(나)"), gap=1.6):
    """ratio = v2/v1 (= R2/R1). 속도 화살표 길이도 같은 비율."""
    t = np.sqrt(2 * h)                 # g = 1
    v1 = R1 / t; v2 = v1 * ratio
    A = Launch(h, v1, x0=0.0)
    xB = A.x_land + 0.9 + gap
    B = Launch(h, v2, x0=xB)
    cv = Canvas(xlim=(-0.6, B.x_land + 1.8), ylim=(-1.75, h + 0.4), style=style)
    A.draw(cv, v_cm=v_cm1, R_label=R_labels[0])
    B.draw(cv, v_cm=v_cm1 * ratio, R_label=R_labels[1])
    for L, x0, x1 in ((panel_labels[0], 0, A.x_land), (panel_labels[1], xB, B.x_land)):
        if L:
            cv.panel((0.5 * (x0 + x1) + 0.3, -1.45), L)
    cv.save(fname)

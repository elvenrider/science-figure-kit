"""평가원 2027 6월 물리학I 6번 재현: 반대 위상의 두 파원 S1, S2의 물결파(마루 실선, 골 점선), 점선 격자, 점 P·Q·R.
격자 간격 d, 파장 λ = 2d. 보강·상쇄는 interference.kind로 확인."""
import _path  # noqa: F401
import numpy as np
from core import Canvas
from interference import ripple, grid, source, legend, kind, intersect
from optics import ray


def draw(fname="재현_6월_I6.png", d=0.5):
    S1, S2 = np.array([0.0, 0.0]), np.array([4 * d, 0.0])
    rect = (-2 * d, -2 * d, 6 * d, 5 * d)
    cv = Canvas((rect[0] - 0.1, rect[2] + 0.1), (rect[1] - 0.6, rect[3] + 0.1))
    grid(cv, rect, d)
    lam = 2 * d
    ripple(cv, S1, lam, r0=d, rect=rect)
    ripple(cv, S2, lam, r0=d, rect=rect, opposite=True)
    # 점은 마루·골 원의 교점 (S1: 마루 d,3d,5d / 골 2d,4d, S2(반대 위상): 마루 2d,4d / 골 d,3d,5d)
    P = intersect(S1, 4 * d, S2, 5 * d)          # 골 + 골
    Q = intersect(S1, 3 * d, S2, 3 * d)          # 마루 + 골
    R = intersect(S1, 4 * d, S2, 1 * d)          # 골 + 골
    assert kind(P, S1, S2, lam, opposite=True) == "보강" and kind(Q, S1, S2, lam, opposite=True) == "상쇄"
    cv.line([P, R], lw=1.4, z=4)
    for p, nm in ((S1, r"$\mathrm{S}_1$"), (S2, r"$\mathrm{S}_2$"), (P, "P"), (Q, "Q"), (R, "R")):
        source(cv, p, nm if nm.startswith("$") else rf"$\mathrm{{{nm}}}$")
    legend(cv, (2 * d, rect[1] - 0.35))
    cv.save(fname)

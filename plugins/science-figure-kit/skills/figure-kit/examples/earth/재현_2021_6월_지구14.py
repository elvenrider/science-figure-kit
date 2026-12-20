"""재현: 평가원 2021 6월 지구과학Ⅰ 14번 (가) — 지질 단면(석회암·셰일·사암·화성암·변성 부분).
배치는 기출을 본뜬 근사(px 좌표 → cm). strata.Section으로 생성 순서대로 쌓는다:
사암 D → 화성암 A 관입 → 화성암 C 관입(A도 뚫음) → (부정합) 셰일 E → 석회암 F → 암상·암맥 B 관입(전부 뚫음).
C 윗면·D 윗면에 변성 띠가 없는 것은 E가 나중에 쌓였기 때문(기출 그대로)."""
import _path  # noqa: F401
import numpy as np
from core import Canvas
import strata as G

S = 6.0 / 1415                     # 기출 이미지 px → cm (인쇄 너비 약 6 cm)
W, H = 1405, 945


def P(pts):
    a = np.atleast_2d(np.asarray(pts, float))
    return np.c_[a[:, 0] * S, (H - a[:, 1]) * S]


def smooth(pts, n=60):
    """px 꺾은선 → 부드러운 곡선(Catmull-Rom)."""
    p = np.asarray(pts, float); p = np.vstack([p[0], p, p[-1]]); out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n // (len(p) - 3), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(p[-2]); return np.array(out)


def draw(fname="재현_2021_6월_지구14.png"):
    cv = Canvas((-0.1, W * S + 0.1), (-1.25, H * S + 0.1))
    X1, Y1 = W * S, H * S
    b1 = G.wavy(P((0, 172))[0], P((W, 172))[0], amp=0.025, seed=1)          # F 아래 경계
    b2 = G.wavy(P((0, 255))[0], P((W, 255))[0], amp=0.025, seed=2)          # 암상 아래 경계
    y_e = P((0, 450))[0, 1]                                                  # 셰일 아래(부정합, 평탄)
    # 암맥 B 양쪽 경계(위 → 아래)
    bl = P(smooth([(595, 255), (650, 420), (700, 625), (760, 800), (805, H)]))
    br = P(smooth([(685, 255), (720, 380), (810, 580), (900, 740), (970, H)]))
    # 화성암 A 윗면(왼→오른쪽; B·C 자리 구간은 나중 관입체가 덮음)
    a_top = P(smooth([(0, 720), (200, 660), (450, 640), (620, 640), (700, 625), (820, 580),
                      (940, 570), (1080, 560), (1215, 555), (1405, 570)]))
    # 화성암 C 왼쪽(D 위 → B에서 끝나고, 아래는 B 안으로 숨김)·오른쪽 경계
    cl = P(smooth([(990, 450), (975, 520), (945, 590), (925, 680), (910, 755), (880, H)]))
    cr = P(smooth([(1210, 450), (1200, 540), (1185, 585), (1205, 660), (1250, 770), (1290, H)]))
    cl = np.vstack([cl[:1], G.wavy(cl[0], cl[len(cl) // 2], amp=0.012, seed=6)[1:-1], cl[len(cl) // 2:]])

    sec = G.Section((0, 0, X1, Y1), edge_lw=0.45)
    sec.unit([(0, 0), (X1, 0), (X1, y_e), (0, y_e)], "sandstone", seed=1)            # D
    sec.intrude(np.vstack([a_top, [(X1, 0), (0, 0)]]))                                # A
    sec.intrude(np.vstack([cl, cr[::-1]]))                                            # C
    sec.unit(np.vstack([b2, [(X1, y_e), (0, y_e)]]), "shale")                         # E
    sec.unit(np.vstack([[(0, Y1), (X1, Y1)], b1[::-1]]), "limestone")                 # F
    i2 = lambda x: np.argmin(abs(b2[:, 0] - x))
    bodyB = np.vstack([b1, b2[::-1][: len(b2) - i2(br[0, 0])], br, bl[::-1], b2[::-1][len(b2) - i2(bl[0, 0]):]])
    sec.intrude(bodyB, dx=0.32, dy=0.32)                                               # 암상 + 암맥 B
    names = {"F": (55, 70), "E": (60, 370), "D": (60, 590), "A": (430, 860),
             "B": (850, 840), "C": (1085, 800)}
    sec.draw(cv, keepout=[(*P(names[k])[0], 0.21) for k in "ABC"])          # 이름 둘레 v 비움
    for s, (x, y) in names.items():
        cv.name(P((x, y))[0], s, bbox=dict(fc="white", ec="none", pad=0.6) if s in "FED" else None)
    G.legend(cv, [("limestone", "석회암"), ("shale", "셰일"), ("sandstone", "사암"),
                  ("igneous", "화성암"), ("band", "변성 부분")],
             origin=(0, -0.5), box=(0.6, 0.3), cols=3, col_w=2.25, row_h=0.5)
    cv.save(fname, dpi=600)
    return cv


if __name__ == "__main__":
    import sys
    draw(sys.argv[1] if len(sys.argv) > 1 else "재현_2021_6월_지구14.png")

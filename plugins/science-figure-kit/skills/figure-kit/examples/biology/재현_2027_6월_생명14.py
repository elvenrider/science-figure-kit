"""재현: 평가원 2027 6월 생명과학Ⅰ 14번 (가) — 세포 안 염색체(복제된 X자, 상동 염색체 색 구별)."""
import _path  # noqa: F401
import numpy as np
from core import Canvas, BASE
from chromosome import Chromosome

S = 2.05 / 483          # 기출 이미지 px → cm (원 지름 약 2.05 cm)


def P(x, y):
    return (x * S, -y * S)


def draw(fname="재현_2027_6월_생명14.png"):
    cv = Canvas((-0.05, 2.1), (-2.1, 0.05))
    t = np.linspace(0, 2 * np.pi, 200)
    ring = np.c_[241.5 + 238 * np.cos(t), -(241.5 + 238 * np.sin(t))] * S
    cv.line(ring, lw=0.5, z=1); cv.add_obstacle(ring)          # 세포막(원)
    spec = [  # 중심(px), 긴 팔 방향, p, q(px), 채움, 띠
        ((198, 175), 137.5, 100, 108, "gray", [("p", 0.55)]),
        ((300, 175), 95, 92, 100, "gray", [("q", 0.78)]),
        ((128, 262), 165, 66, 72, "white", [("q", 0.72)]),
        ((302, 352), 100, 72, 55, "white", [("q", 0.72)]),
        ((200, 372), 140, 50, 50, "dark", [("q", 0.62)]),
        ((388, 300), 65, 48, 50, "dark", [("q", 0.62)]),
    ]
    chs = []
    for c, ang, p, q, fill, bands in spec:
        ch = Chromosome(P(*c), angle=ang, p=p * S, q=q * S, width=0.085, spread=38, fill=fill)
        for b in bands:
            ch.band(*b)
        chs.append(ch.draw(cv))
    # 글자는 가리키는 띠 바로 옆 바깥에(기출처럼 어느 염색체·띠인지 보이게)
    cv.label("D", anchors=chs[1].anchors("q", 0.78, chromatid=0), roman=True, gap=0.04)
    cv.label("a", anchors=chs[3].anchors("q", 0.72, chromatid=1), roman=True, gap=0.04)
    cv.label("B", anchors=chs[4].anchors("q", 0.62, chromatid=1), roman=True, gap=0.04)
    cv.label("㉠", anchors=chs[2].anchors("q", 0.72, chromatid=1), gap=0.04, size=8)
    cv.save(fname, dpi=600)
    return cv


if __name__ == "__main__":
    import sys
    draw(sys.argv[1] if len(sys.argv) > 1 else "재현_2027_6월_생명14.png")

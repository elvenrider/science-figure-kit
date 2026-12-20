"""염색체 — 팔 모양은 평가원 2027학년도 6월 모의평가 생명과학Ⅰ 14번 (가) 그림의
염색체를 추적(potrace)한 베지어 경로(확인된 기출 모양). 시험지에서 원 지름 약 2 cm 안에
염색체 여러 개가 들어가므로 팔 길이 0.3~0.6 cm, 폭 0.1~0.15 cm 정도가 기출 크기다.

    from chromosome import Chromosome
    ch = Chromosome((x, y), angle=60, p=0.3, q=0.5, fill="gray")   # 복제된 X자 염색체
    ch.band("q", 0.7)            # q팔 길이의 70% 지점에 검은 띠(두 염색 분체 모두)
    ch.draw(cv)
    cv.label("A", anchors=ch.anchors("q", 0.7), roman=True, gap=0.04)   # 띠 바로 옆 바깥에 글자

- replicated=True: 염색 분체 2개가 중심절에서 spread(도)만큼 벌어져 X자(기출: 약 40°),
  긴 팔(q) 둘이 angle 쪽, 짧은 팔(p) 둘이 반대쪽. False: 팔 2개가 일직선(복제 전).
- fill: "white"(기본) · "gray"(#d9d9d9) · "dark"(#7f7f7f) — 상동 염색체 구별용(기출 실측 밝기).
- 띠(band)는 팔 축을 가로지르는 검은 띠로, 팔 윤곽 안으로 잘라 그린다.
"""
import numpy as np
from matplotlib.patches import PathPatch, Polygon, Circle
from matplotlib.transforms import Affine2D

import svgshape
from core import BASE, unit

# 뿌리(중심절) = 원점, 끝 = (0, -100) (SVG 좌표, y 아래). 기출 추적 결과.
ARM_D = {
    "a": "M -5.8 -3.7 C -4.7 -6.0 -4.4 -6.9 -4.1 -10.1 C -3.0 -24.1 -4.0 -43.6 -6.8 -62.8 C -7.5 -67.2 -7.7 -68.3 -8.4 -72.3 C -9.9 -81.5 -10.1 -84.2 -9.2 -88.4 C -8.0 -93.8 -5.4 -96.9 -0.4 -98.7 C 3.4 -100.1 5.3 -100.0 7.7 -98.5 C 15.3 -93.6 17.4 -77.7 14.0 -50.2 C 13.3 -44.7 12.4 -39.5 10.4 -30.7 C 9.4 -26.0 8.8 -24.2 4.9 -13.4 C 2.4 -6.7 0.3 -1.1 0.0 -0.8 C -0.6 -0.1 -1.7 -0.2 -4.1 -1.2 C -6.3 -2.0 -6.5 -2.3 -5.8 -3.7 Z",
    "b": "M -0.3 -1.2 C -1.4 -3.1 -8.0 -22.1 -8.3 -24.2 C -8.5 -25.4 -8.8 -27.3 -9.1 -28.4 C -15.6 -58.8 -15.4 -86.5 -8.5 -95.5 C -5.0 -100.1 -0.9 -100.9 4.5 -98.0 C 7.8 -96.3 9.8 -94.0 11.1 -90.3 C 12.5 -86.4 12.3 -82.3 10.4 -72.1 C 8.3 -60.4 6.9 -52.1 6.2 -45.9 C 6.0 -43.1 5.4 -37.2 5.2 -34.8 C 4.9 -32.3 4.4 -20.7 4.5 -20.3 C 4.6 -20.1 4.6 -18.1 4.6 -15.8 C 4.6 -9.0 4.9 -6.1 5.7 -4.4 C 6.7 -2.3 6.5 -1.9 3.8 -1.0 C 1.0 -0.0 0.3 -0.0 -0.3 -1.2 Z",
}
_ARM = {k: svgshape.parse_path(d) for k, d in ARM_D.items()}


def _width(path):
    v = np.vstack(path.to_polygons(closed_only=False))
    return v[:, 0].max() - v[:, 0].min()


_W0 = {k: _width(p) for k, p in _ARM.items()}
# 기출 14번 그림 실측 밝기: 연회색 217, 진회색 127 (core의 구별용 회색보다 대비가 크다)
FILLS = {"white": "white", "gray": "#d9d9d9", "dark": "#7f7f7f"}


class Arm:
    def __init__(self, kind, angle, length, shape):
        self.kind, self.angle, self.length, self.shape = kind, angle, length, shape
        self.patch = None


class Chromosome:
    def __init__(self, center, angle=90, p=0.3, q=0.5, width=0.13, spread=40,
                 replicated=True, fill="white", lw=0.3, z=4):
        if fill not in FILLS:
            raise ValueError(f"fill은 {tuple(FILLS)} 중 하나")
        self.c = np.asarray(center, float); self.angle = angle
        self.p, self.q, self.width, self.fill, self.z = p, q, width, fill, z
        self.lw = lw   # pt. 기본 0.3 = 기출 14번 실측(원 지름 2 cm 크기). 크게 그리면 None(core 굵기)
        h = spread / 2 if replicated else 0
        if replicated:
            self.arms = [Arm("q", angle - h, q, "a"), Arm("p", angle + 180 + h, p, "a"),
                         Arm("q", angle + h, q, "b"), Arm("p", angle + 180 - h, p, "b")]
        else:
            self.arms = [Arm("p", angle + 180, p, "a"), Arm("q", angle, q, "a")]
        self.bands = []; self.band_patches = []; self.centromere = None

    def facecolor(self, cv):
        return FILLS[self.fill]

    def band(self, arm, t, thick=0.045):
        """arm("p"|"q") 길이의 비율 t(0=중심절, 1=끝) 위치에 검은 띠."""
        self.bands.append((arm, t, thick)); return self

    def point(self, arm, t, chromatid=0):
        """팔 축 위 점(글자 자리 요청용). 복제 염색체는 chromatid 0/1."""
        a = [x for x in self.arms if x.kind == arm][chromatid]
        return self.c + t * a.length * unit(a.angle)

    def anchors(self, arm, t, chromatid=None):
        """띠(arm, t) 바로 옆 글자 자리 [(점, 바깥 방향), ...] — cv.label(s, anchors=...)에 넘긴다.
        기출처럼 글자가 어느 염색체·어느 띠를 가리키는지 보이게, 짝 염색 분체 반대쪽(바깥)에 붙인다.
        chromatid: 0(angle에서 시계 방향 쪽)·1만 쓰려면 지정. 기본은 둘 다(앞 것 우선)."""
        A = [x for x in self.arms if x.kind == arm]
        P = [self.point(arm, t, i) for i in range(len(A))]
        out = []
        for i, a in enumerate(A):
            d = unit(a.angle); n = np.array([-d[1], d[0]])
            if len(A) > 1 and np.dot(n, P[i] - P[1 - i]) < 0:
                n = -n
            elif len(A) == 1:
                out.append((P[i] - self.width / 2 * n, -n))
            out.append((P[i] + self.width / 2 * n, n))
        for i, a in enumerate(A):          # 차선: 띠 쪽 바깥 비스듬히
            d = unit(a.angle); n = out[i][1]
            v = n + d; v = v / np.linalg.norm(v)
            out.append((P[i] + self.width / 2 * n, v))
        if chromatid is not None and len(A) > 1:
            out = [out[chromatid], out[2 + chromatid]]
        return out

    def _T(self, a):
        k = a.length / 100.0; sx = self.width / _W0[a.shape]
        # SVG 팔(위로 -y) → +y 방향으로 뒤집고 크기 맞춘 뒤 팔 방향으로 회전
        return Affine2D().scale(sx, -k).rotate_deg(a.angle - 90).translate(*self.c)

    def draw(self, cv):
        lw = (self.lw or BASE["lw"]) * cv.k
        fc = self.facecolor(cv)
        for i, a in enumerate(self.arms):
            a.patch = PathPatch(_ARM[a.shape].transformed(self._T(a)), fc=fc, ec=cv.s["line"],
                                lw=lw, zorder=self.z + 0.01 * i, joinstyle="round")
            cv.ax.add_patch(a.patch)
        for arm, t, th in self.bands:
            for a in (x for x in self.arms if x.kind == arm):
                d = unit(a.angle); n = np.array([-d[1], d[0]])
                mid = self.c + t * a.length * d
                w = self.width
                r = Polygon([mid - w * n - th / 2 * d, mid + w * n - th / 2 * d,
                             mid + w * n + th / 2 * d, mid - w * n + th / 2 * d],
                            fc=cv.s["line"], ec="none", zorder=a.patch.get_zorder() + 0.005)
                cv.ax.add_patch(r); r.set_clip_path(a.patch)
                self.band_patches.append(r)
        # 띠 위로 팔 윤곽을 다시 그어 띠 끝이 윤곽을 덮지 않게
        for a in self.arms:
            o = PathPatch(a.patch.get_path(), fc="none", ec=cv.s["line"], lw=lw,
                          zorder=a.patch.get_zorder() + 0.008)
            cv.ax.add_patch(o)
        self.centromere = Circle(self.c, 0.022, fc="white", ec=cv.s["line"], lw=lw * 0.8,
                                 zorder=self.z + 0.5)
        cv.ax.add_patch(self.centromere)
        for a in self.arms:
            cv.add_obstacle(self._poly(a))
        return self

    def _poly(self, a):
        return np.vstack(_ARM[a.shape].transformed(self._T(a)).to_polygons())

    def outline(self, arm, chromatid=0):
        """팔 윤곽 다각형(cm) — cv.label(near=...)에 넘겨 글자를 팔 바깥에 붙일 때."""
        return self._poly([x for x in self.arms if x.kind == arm][chromatid])

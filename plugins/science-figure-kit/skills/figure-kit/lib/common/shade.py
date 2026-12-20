"""음영 구(球) — 왼쪽 위가 밝고 오른쪽 아래가 어두운 회색 그러데이션 원.

근거(확인): 평가원·학평 화학Ⅰ 전자 껍질 모형의 원자핵, s·p 오비탈, 공-막대 분자 모형의 원자 —
모두 같은 방식의 회색 음영 구로 그린다. 지구과학(지구 모형)에도 쓴다.

    import shade
    shade.sphere(cv, (x, y), r)                    # 기본: 밝은 회색 → 중간 회색
    shade.sphere(cv, (x, y), r, tone="dark")       # 탄소처럼 어두운 원자
    shade.sphere(cv, (x, y), r, tone="white")      # 수소처럼 흰 원자(가장자리만 살짝 어둡게)
"""
import numpy as np
from matplotlib.patches import Circle

from core import BASE

# (가장 밝은 곳, 가장자리) 밝기 0~1. 기출 실측 근사: 핵 0.95→0.45, 탄소 0.55→0.12
TONES = {"light": (0.97, 0.50), "mid": (0.90, 0.38), "dark": (0.62, 0.12), "white": (1.0, 0.72)}


def _img(n, tone, hi=(-0.38, 0.38)):
    top, edge = TONES[tone]
    y, x = np.mgrid[1:-1:n * 1j, -1:1:n * 1j]          # 위가 +y
    d = np.hypot(x - hi[0], y - hi[1]) / (1 + np.hypot(*hi))
    v = top + (edge - top) * np.clip(d, 0, 1) ** 1.2
    rgba = np.zeros((n, n, 4)); rgba[..., :3] = v[..., None]
    rgba[..., 3] = (np.hypot(x, y) <= 1.0).astype(float)
    return rgba


def sphere(cv, c, r, tone="light", edge=False, lw=None, z=5, n=160):
    """중심 c, 반지름 r(cm)의 음영 구. edge=True면 검은 윤곽선. 반환: AxesImage."""
    if tone not in TONES:
        raise ValueError(f"tone은 {tuple(TONES)} 중 하나")
    x, y = c
    im = cv.ax.imshow(_img(n, tone), extent=(x - r, x + r, y - r, y + r), origin="upper",
                      zorder=z, interpolation="bilinear")
    clip = Circle(c, r, transform=cv.ax.transData)
    im.set_clip_path(clip)
    if edge:
        cv.ax.add_patch(Circle(c, r, fc="none", ec=cv.s["line"],
                               lw=(lw or BASE["lw"] * 0.6) * cv.k, zorder=z + 0.01))
    cv.add_obstacle(np.c_[x + r * np.cos(np.linspace(0, 2 * np.pi, 24)),
                          y + r * np.sin(np.linspace(0, 2 * np.pi, 24))])
    return im

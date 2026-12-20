"""지구 원소 모음 — 학평·평가원 지구과학Ⅰ 기출 그림 유형: 일기 기호, 섭입대 단면, 습곡·단층·부정합 단면."""
import _path  # noqa: F401
from core import Canvas
from weather import Station
from plate import Subduction
import strata as G


def draw(fname="원소_모음_지구.png"):
    cv = Canvas((0, 18), (0.7, 5.0))
    Station((1.2, 3.5), cover=0, wind_from=200, long=1, short=1).draw(cv)
    Station((3.2, 3.2), cover=8, wind_from=320, long=1, short=1, weather="shower").draw(cv)
    Station((5.2, 3.5), cover=8, wind_from=300, long=2, weather="rain").draw(cv)
    sub = Subduction((7, 1.0), width=5.5, depth=2.6, trench=2.6, dip=35); sub.draw(cv)
    sub.motion(cv, (8.0, 3.85), (1, 0)); sub.motion(cv, (10.8, 2.5), (0.8, -0.6))
    sec = G.Section((13, 1, 17.5, 4.5), edge_lw=0.45)                 # 생성 순서대로
    sec.unit([(13, 1), (17.5, 1), (17.5, 2.2), (13, 2.2)], "sandstone", seed=1)
    sec.unit([(13, 2.2), (17.5, 2.2), (17.5, 3.0), (13, 3.0)], "shale")
    sec.unit([(13, 3.0), (17.5, 3.0), (17.5, 4.5), (13, 4.5)], "limestone")
    sec.fold(amp=0.35, wavelength=4.5, phase=15.2)                     # 습곡
    sec.fault((14.6, 1), (15.8, 4.5), slip=-0.4, moving="right")       # 정단층(오른쪽이 내려감)
    sec.unit([(13, 3.75), (17.5, 3.75), (17.5, 4.5), (13, 4.5)], "sandstone", seed=4)   # 부정합 위 지층
    sec.draw(cv)
    cv.save(fname, dpi=600)
    return cv


if __name__ == "__main__":
    import sys
    draw(sys.argv[1] if len(sys.argv) > 1 else "원소_모음_지구.png")

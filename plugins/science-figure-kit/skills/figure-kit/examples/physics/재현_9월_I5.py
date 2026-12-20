"""평가원 2027 9월 물리학I 5번 재현: (가) 수소 에너지 준위 n=2~5와 전이 a~d, (나) 선 스펙트럼 띠.
준위 간격·선 위치는 수소 E_n = -13.6/n² eV로 계산."""
import _path  # noqa: F401
from core import Canvas
from atom import EnergyLevels, spectrum, wavelength_nm


def draw(fname="재현_9월_I5.png"):
    cv = Canvas((-0.5, 9.8), (-0.75, 3.35))
    lv = EnergyLevels(cv, ns=(2, 3, 4, 5), x0=0.0, x1=3.2, y0=0.0, height=2.8, left_labels=True)
    lv.transition(5, 2, 0.4, "a"); lv.transition(4, 2, 1.05, "b"); lv.transition(3, 2, 1.7, "c")
    lv.transition(5, 3, 2.35, "d")
    lam = {k: wavelength_nm(*k) for k in ((5, 2), (4, 2), (3, 2))}     # 434, 486, 656 nm
    spectrum(cv, x0=5.6, y0=0.85, w=3.0, h=0.42, lines=list(lam.values()), marks={lam[(3, 2)]: "㉠"})
    cv.panel((1.6, -0.55), "(가)"); cv.panel((7.1, -0.55), "(나)")
    cv.save(fname)

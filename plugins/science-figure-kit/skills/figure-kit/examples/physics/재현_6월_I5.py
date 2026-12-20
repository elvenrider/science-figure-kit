"""평가원 2027 6월 물리학I 5번 재현: 보어 수소 원자 궤도 n=1~3 (r ∝ n²), 전이 a(흡수, 1→3)·b(방출, 3→2), 광자 λa·λb."""
import _path  # noqa: F401
from core import Canvas, unit
from atom import BohrOrbits, photon


def draw(fname="재현_6월_I5.png"):
    cv = Canvas((-1.0, 3.2), (-0.55, 3.0))
    bo = BohrOrbits(cv, center=(0, 0), ns=(1, 2, 3), r1=0.3, a0=0, a1=90)
    bo.jump(1, 3, ang=90, name="a")
    bo.jump(3, 2, ang=68, ang_to=56, name="b")
    photon(cv, (-0.8, 0.85), (0.68, 0.0), name=r"$\lambda_\mathrm{a}$")
    p = bo.pt(2, 56) + (bo.pt(3, 68) - bo.pt(2, 56)) * 0.45
    photon(cv, p + unit(-20) * 0.12, unit(-20) * 0.62, name=r"$\lambda_\mathrm{b}$")
    cv.save(fname)

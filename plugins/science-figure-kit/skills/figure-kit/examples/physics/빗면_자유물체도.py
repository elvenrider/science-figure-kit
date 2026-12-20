"""빗면 위 물체의 자유 물체도: 중력·수직항력(·마찰력·분력). 크기는 G(중력 길이)에서 계산."""
import _path  # noqa: F401
from core import Canvas
from parts2d import Incline, BlockOnIncline, fbd


def draw(theta=30, style="mono", fname="빗면_자유물체도.png", s=3.2, G=1.3,
         show=("gravity", "normal"), friction=None, labels=None,
         mark_theta=False, normal_origin="center", friction_origin="center"):
    inc = Incline(theta, length=6.2)
    top = inc.along(inc.L)
    cv = Canvas(xlim=(-0.6, top[0] + 0.6), ylim=(-0.6, top[1] + 1.2), style=style)
    inc.draw(cv)
    b = BlockOnIncline(inc, s=s, w=0.95, h=0.62)
    b.draw(cv)
    fbd(cv, b, G=G, show=show, friction=friction, labels=labels, mark_theta=mark_theta,
        normal_origin=normal_origin, friction_origin=friction_origin)
    cv.save(fname)

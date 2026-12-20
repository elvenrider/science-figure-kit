"""생명 원소 모음 — 학평·평가원 생명과학Ⅰ 기출 그림 유형: 가계도, 근육 원섬유 마디, 생식세포 형성 과정."""
import _path  # noqa: F401
from core import Canvas
from pedigree import Pedigree
from sarcomere import Sarcomere
from division import Tree


def draw(fname="원소_모음_생명.png"):
    cv = Canvas((0, 16.5), (5.3, 10))
    pd = Pedigree(size=0.3, dx=0.6, dy=0.8, origin=(0.5, 9.4))
    for pid, sx, c, f in [("1", "M", (0, 0), "white"), ("2", "F", (1, 0), "gray"), ("3", "M", (3, 0), "hatch"),
                          ("4", "F", (4, 0), "white"), ("5", "F", (0, -1), "hatch"), ("6", "M", (1, -1), "gray"),
                          ("7", "M", (2, -1), "cross"), ("8", "F", (3, -1), "white"), ("9", "M", (4, -1), "cross"),
                          ("10", "F", (2.5, -2), "cross")]:
        pd.person(pid, sx, c, fill=f)
    pd.couple("1", "2", ["5", "6", "7"]); pd.couple("3", "4", ["8", "9"]); pd.couple("7", "8", ["10"])
    pd.draw(cv)
    pd.legend(cv, [("M", "white", "정상 남자"), ("F", "white", "정상 여자"), ("M", "hatch", "(가) 발현 남자"),
                   ("F", "hatch", "(가) 발현 여자"), ("M", "cross", "(나) 발현 남자"), ("F", "gray", "(가), (나) 발현 여자")],
              origin=(3.8, 9.5))
    s = Sarcomere((8.5, 8.6), length=4.0, A=1.6, H=0.4, rows=3); s.draw(cv); s.dim(cv, "X")
    s.bracket(cv, 6.5, 7.3, "㉠"); s.bracket(cv, 7.3, 8.3, "㉡")
    t = Tree((13.5, 9.5), levels=[1, 1, 2, 4], dy=0.85, sperm=True); t.draw(cv)
    for i, r in enumerate(["I", "II", "III"]):
        t.label(cv, i, rf"$\mathrm{{{r}}}$")
    t.label(cv, 3, r"$\mathrm{IV}$", side="right")
    cv.save(fname, dpi=600)
    return cv


if __name__ == "__main__":
    import sys
    draw(sys.argv[1] if len(sys.argv) > 1 else "원소_모음_생명.png")

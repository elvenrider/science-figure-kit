"""화학 원소 모음 — 평가원·학평 화학Ⅰ 기출 그림 유형별 조합 예
(전자 껍질 모형, 전자점식, 오비탈 상자·모양, 비커·피스톤·원형 용기, 입자 모형, 공-막대 모형)."""
import _path  # noqa: F401
import numpy as np
from core import Canvas
from shells import Atom, Molecule
from lewis import Molecule as Lewis
import orbital, vessel, particles as P
from chemtext import chem
from ballstick import Model, tetrahedral


def draw(fname="원소_모음_화학.png"):
    cv = Canvas((0, 16), (0, 9))
    # 물 분자(전자 껍질)
    o = Atom((1.6, 7.4), [2, 4]); h1 = Atom((1.0, 6.95), [0], r0=0.09); h2 = Atom((2.2, 6.95), [0], r0=0.09)
    Molecule([o, h1, h2], bonds=[(0, 1), (0, 2)]).draw(cv)
    # 이온
    Atom((4.2, 7.3), [2, 8], charge="2+", name="A^{2+}").draw(cv)
    Atom((6.0, 7.3), [2, 8], charge="2-").draw(cv)
    # 전자점식/구조식
    Lewis({"N": (0, 0), "H1": (1, 0), "H2": (-1, 0), "H3": (0, -1)}, bonds=[("N", "H1"), ("N", "H2"), ("N", "H3")],
          lone={"N": ["up"]}, origin=(8.3, 7.6), unit=0.55).draw(cv)
    Lewis({"Y": (0, 0), "X": (1, 0), "W": (2, 0)}, bonds=[("Y", "X"), ("X", "W", 2)], lone={"Y": ["up", "down", "left"], "W": ["up", "down"]},
          style="dot", origin=(10.6, 7.5), unit=0.5).draw(cv)
    Lewis({"Y": (0, 0)}, lone={"Y": ["up", "down", "left", "right"]}, origin=(14.3, 7.5), charge="-").draw(cv)
    # 오비탈 상자
    orbital.Boxes(cv, [("1s", 2), ("2s", 1), ("2p", 3)], origin=(1.0, 4.6), row="(가)")
    orbital.Boxes(cv, [("1s", 2), ("2s", 2), ("2p", [2, 0, 0])], origin=(1.0, 3.8), row="(나)", labels=False)
    ax = orbital.Axes3(cv, (6.0, 4.5), L=0.9); orbital.p(cv, ax, "z", size=0.6)
    ax2 = orbital.Axes3(cv, (8.3, 4.5), L=0.9); orbital.p(cv, ax2, "y", size=0.6)
    ax3 = orbital.Axes3(cv, (10.6, 4.5), L=0.9); orbital.s(cv, ax3, size=0.45)
    # 용기
    b = vessel.Beaker((1.6, 0.4), w=2.6, h=2.3, level=0.2); b.draw(cv); b.label(cv, [chem("a M NaOH(aq)"), chem("20 mL")])
    v = vessel.PistonVessel((4.6, 0.4), w=2.2, h=2.8, piston=2.3); v.draw(cv); v.text(cv, [chem("A(g) w g"), chem("B(g)"), chem("15V L")])
    vessel.round_vessel(cv, (7.4, 1.6), 0.9, [r"$^{35}\mathrm{Cl}_2$", r"$^{37}\mathrm{Cl}_2$", chem("1 mol")])
    P.box(cv, (9.0, 0.7, 11.4, 3.1), [("circle", 3, "black"), ("triangle", 6, "gray")], seed=2)
    P.legend(cv, [("circle", "black", "A^{2+}"), ("triangle", "gray", "B^{n-}")], origin=(9.3, 0.35))
    v4 = tetrahedral(0.5)
    Model({"C": (0, 0, 0), **{f"H{i}": v4[i] for i in range(4)}}, bonds=[("C", f"H{i}") for i in range(4)],
          center=(13.0, 4.5), view=(20, 30)).draw(cv)
    Model({"C1": (-0.3, 0, 0), "C2": (0.3, 0.15, 0), "O": (0.75, -0.2, 0.1), "Ho": (1.1, -0.05, 0.2),
           "H1": (-0.55, 0.4, 0.2), "H2": (-0.6, -0.3, 0.25), "H3": (-0.35, -0.1, -0.5),
           "H4": (0.35, 0.6, 0.15), "H5": (0.4, 0.2, -0.5)},
          bonds=[("C1", "C2"), ("C2", "O"), ("O", "Ho"), ("C1", "H1"), ("C1", "H2"), ("C1", "H3"), ("C2", "H4"), ("C2", "H5")],
          kinds={"Ho": "H"}, center=(13.0, 1.8), view=(10, 0)).draw(cv)
    cv.save(fname, dpi=600)
    return cv


if __name__ == "__main__":
    import sys
    draw(sys.argv[1] if len(sys.argv) > 1 else "원소_모음_화학.png")

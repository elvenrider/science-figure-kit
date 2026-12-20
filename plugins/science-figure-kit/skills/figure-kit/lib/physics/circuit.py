"""회로 기호
근거(확인): 평가원 2027 6월 물리학I 16번, 9월 16번 (p-n 접합 LED 회로). 교육청 2026 3·5·7·10월도 같은 기호.
전구는 교육청 2026 5월 17번 근거 (평가원 기출에서는 아직 확인 못 함).
- 도선: 가는 실선 (cv.line).  저항: 지그재그(꼭짓점 3개).
- 전원: 긴 가는 판(+) + 짧은 굵은 판(−), 도선은 판 사이에서 끊김.
- 단자: 작은 흰 원.  스위치: 굵은 막대(레버). 선택 스위치는 두 단자 사이를 가리키는 레버(어느 쪽에도 닿지 않음).
- LED·다이오드: 세로로 붙은 두 칸 직사각형, 칸 안에 n / p / X 또는 빈칸. 이름(D1)은 오른쪽.
- 검류계: 원 + 로마체 G.
좌표 cm. 모든 함수는 도선 끝점(연결점)을 반환한다."""
import numpy as np
from matplotlib.patches import Circle

LW_WIRE = 0.7


def _u(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def wires(cv, *paths):
    """여러 폴리라인 도선. wires(cv, [p0, p1, p2], [q0, q1])"""
    for P in paths:
        cv.line(np.asarray(P, float), lw=LW_WIRE, z=2)
        cv.add_obstacle(P)


def resistor(cv, P0, P1, length=0.5, amp=0.09, peaks=3):
    """P0-P1 가운데에 지그재그 저항. 반환: (P0, P1)"""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    d = _u(P1 - P0); n = np.array([-d[1], d[0]])
    m = 0.5 * (P0 + P1)
    a, b = m - d * length / 2, m + d * length / 2
    k = 2 * peaks
    pts = [a] + [a + d * length * (2 * i + 1) / (2 * k) + n * amp * (1 if i % 2 == 0 else -1)
                 for i in range(k)] + [b]
    cv.line([P0, a], lw=LW_WIRE); cv.line([b, P1], lw=LW_WIRE)
    cv.line(np.array(pts), lw=LW_WIRE, z=2.1)
    cv.add_obstacle(np.array(pts))
    return P0, P1


def battery(cv, P0, P1, plus="P0", gap=0.09, long=0.34, short=0.18, at=0.5):
    """P0-P1 위(at 비율 자리)에 전지 기호. plus: 긴 판(+극)이 P0 쪽인지 "P0"/"P1".
    긴 판: 가는 선, 짧은 판: 굵은 선 (기출 확인)."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    d = _u(P1 - P0); n = np.array([-d[1], d[0]])
    m = P0 + (P1 - P0) * at
    a, b = m - d * gap / 2, m + d * gap / 2
    pl, mi = (a, b) if plus == "P0" else (b, a)
    cv.line([P0, a], lw=LW_WIRE); cv.line([b, P1], lw=LW_WIRE)
    cv.line([pl - n * long / 2, pl + n * long / 2], lw=LW_WIRE, z=2.2)
    cv.line([mi - n * short / 2, mi + n * short / 2], lw=1.6, z=2.2)
    cv.add_obstacle([pl - n * long / 2, pl + n * long / 2])
    return P0, P1


def terminal(cv, p, name=None, dirs=None, r=0.045, z=4):
    """단자(작은 흰 원) + 이름(a, b, c …, 로마체).
    이름은 요청으로 등록 — 글자 배치 때 도선·레버·다른 글자를 피해 단자 둘레의 빈 곳에 놓인다.
    dirs: 후보 방향(앞일수록 우선). 기본은 아래·오른쪽·위·왼쪽 순 + 대각."""
    p = np.asarray(p, float)
    cv.ax.add_patch(Circle(p, r, fc="white", ec=cv.s["line"], lw=0.5 * cv.k, zorder=z))
    cv.add_obstacle([p])
    if name:
        dirs = dirs or [(0, -1), (1, 0), (0, 1), (-1, 0), (1, -1), (1, 1), (-1, 1), (-1, -1)]
        cv.label(name, near=p, roman=True, dirs=dirs, gap=r + 0.06, room=0.1)   # 단자 이름은 단자에 가깝게
    return p


def lever(cv, pivot, tip, lw=1.8, z=3.5):
    """스위치 레버(굵은 막대). pivot 쪽에 단자 원을 함께 그림.
    - 열린 스위치: tip을 다른 단자에서 비스듬히 뜬 곳에
    - 선택 스위치(중립): tip을 두 단자 사이(어느 쪽에도 닿지 않게)"""
    pivot, tip = np.asarray(pivot, float), np.asarray(tip, float)
    cv.line([pivot, tip], lw=lw, z=z)
    terminal(cv, pivot, z=z + 0.5)
    cv.add_obstacle([pivot, tip])
    return pivot, tip


def led(cv, center, w=0.36, h=0.75, top=None, bottom=None, name=None, vertical=True, z=3):
    """LED·다이오드: 두 칸 직사각형. top/bottom: 칸 안 글자("n", "p", "X") 또는 None(빈칸).
    vertical=False면 가로(왼쪽 칸=top, 오른쪽 칸=bottom).
    반환: (위/왼쪽 연결점, 아래/오른쪽 연결점)"""
    c = np.asarray(center, float)
    if vertical:
        hw, hh = w / 2, h / 2
        cv.poly([c + (-hw, -hh), c + (hw, -hh), c + (hw, hh), c + (-hw, hh)],
                fc="white", ec=cv.s["line"], lw=LW_WIRE, z=z)
        cv.line([c - (hw, 0), c + (hw, 0)], lw=LW_WIRE, z=z + 0.1)
        cells = ((top, c + (0, hh / 2)), (bottom, c - (0, hh / 2)))
        ends = (c + (0, hh), c - (0, hh))
        name_pos, ha = c + (hw + 0.06, 0), "left"
    else:
        hw, hh = h / 2, w / 2
        cv.poly([c + (-hw, -hh), c + (hw, -hh), c + (hw, hh), c + (-hw, hh)],
                fc="white", ec=cv.s["line"], lw=LW_WIRE, z=z)
        cv.line([c - (0, hh), c + (0, hh)], lw=LW_WIRE, z=z + 0.1)
        cells = ((top, c - (hw / 2, 0)), (bottom, c + (hw / 2, 0)))
        ends = (c - (hw, 0), c + (hw, 0))
        name_pos, ha = c + (0, hh + 0.06), "center"
    for s, p in cells:
        if s:
            cv.name(p, s, z=z + 0.2)
    if name:
        cv.text(name_pos, name, ha=ha, va="center" if vertical else "bottom")
    cv.add_obstacle([c + (-hw, -hh), c + (hw, -hh), c + (hw, hh), c + (-hw, hh), c + (-hw, -hh)])
    return ends


def bulb(cv, center, r=0.2, horizontal=True, label="전구", z=3):
    """전구 기호: 원 + 안쪽 반원 필라멘트(도선이 원 안으로 들어와 위로 솟았다가 나감). 이름(고딕)은 아래.
    근거(확인): 교육청 2026 5월 17번. 평가원 기출에서는 아직 확인 못 함.
    반환: (왼쪽/위 연결점, 오른쪽/아래 연결점)"""
    c = np.asarray(center, float)
    u = np.array([1.0, 0.0]) if horizontal else np.array([0.0, -1.0])
    n = np.array([-u[1], u[0]])
    cv.ax.add_patch(Circle(c, r, fc="white", ec=cv.s["line"], lw=LW_WIRE * cv.k, zorder=z))
    fr = 0.45 * r
    ph = np.linspace(np.pi, 0, 30)
    fil = c + fr * (np.cos(ph)[:, None] * u + np.sin(ph)[:, None] * n)
    path = np.vstack([c - u * r, c - u * fr, fil, c + u * fr, c + u * r])
    cv.line(path, lw=LW_WIRE, z=z + 0.1)
    if label:
        cv.label(label, near=c, dirs=[-n, n], gap=r + 0.05, size=8)
    ph2 = np.linspace(0, 2 * np.pi, 20)
    cv.add_obstacle(c + r * np.c_[np.cos(ph2), np.sin(ph2)])
    return c - u * r, c + u * r


def galvanometer_symbol(cv, center, r=0.2, label="검류계", z=3):
    """검류계 회로 기호: 원 + G. label은 오른쪽(고딕). 반환: (위 연결점, 아래 연결점)"""
    c = np.asarray(center, float)
    cv.ax.add_patch(Circle(c, r, fc="white", ec=cv.s["line"], lw=LW_WIRE * cv.k, zorder=z))
    cv.name(c, "G", size=8, z=z + 0.1)
    if label:
        cv.text(c + (r + 0.05, 0), label, ha="left", size=8)
    ph = np.linspace(0, 2 * np.pi, 20)
    cv.add_obstacle(c + r * np.c_[np.cos(ph), np.sin(ph)])
    return c + (0, r), c - (0, r)

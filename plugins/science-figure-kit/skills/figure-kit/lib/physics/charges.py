"""점전하·x축
근거(확인): 평가원 2027 6월 물리학I 20번, 9월 20번. 교육청 2026 3월 14번, 7월 20번, 10월 8번도 같음.
- x축: 가는 실선, 오른쪽 끝 채운 화살촉, 끝 아래 이탤릭 x. 눈금은 축 위 짧은 세로선 + 아래 값(0, d, 2d …).
- 점전하: 흰 원 + 검은 테두리. 부호가 '주어진 조건'일 때만 원 안에 +(또는 −). 이름(A, B)은 위, 좌표는 아래.
  전하가 놓인 자리에는 눈금선을 그리지 않는다(원이 대신함).
- 전기력 화살표: 원 가장자리에서 시작하는 굵은 화살표, 크기 라벨(F0)은 화살표 위.
부호를 모르는 전하(문제에서 구해야 하는 것)는 sign=None — 답 암시 금지 원칙."""
import numpy as np
from matplotlib.patches import Circle

R_CHARGE = 0.12


def x_axis(cv, x0, x1, y=0.0, label="x", ticks=None, tick=0.07, head=0.15, skip=()):
    """x축. ticks: {x좌표: 라벨 문자열(수식)}. skip: 눈금선만 생략할 x(전하 자리).
    반환: 라벨 y 위치(눈금값 기준선)"""
    cv.arrow((x0, y), (x1, y), lw=0.6, head=head, color=cv.s["line"])
    cv.add_obstacle([(x0, y), (x1, y)])
    if label:
        cv.text((x1 - 0.05, y - 0.12), rf"${label}$", ha="center", va="top")
    for x, s in (ticks or {}).items():
        if not any(abs(x - k) < 1e-9 for k in skip):
            cv.line([(x, y), (x, y + tick)], lw=0.5, z=2)
        if s is not None:
            cv.text((x, y - R_CHARGE - 0.06), s, va="top")
    return y - R_CHARGE - 0.06


def point_charge(cv, p, name=None, sign=None, r=R_CHARGE, z=5):
    """점전하. sign: None(표시 없음) / "+" / "-". 이름은 원 위(로마체)."""
    p = np.asarray(p, float)
    cv.ax.add_patch(Circle(p, r, fc="white", ec=cv.s["line"], lw=0.6 * cv.k, zorder=z))
    if sign in ("+", "-"):
        a = r * 0.6
        cv.line([p - (a, 0), p + (a, 0)], lw=0.6, z=z + 0.1)
        if sign == "+":
            cv.line([p - (0, a), p + (0, a)], lw=0.6, z=z + 0.1)
    elif sign is not None:
        raise ValueError("sign은 None, '+', '-'")
    if name:
        cv.name(p + (0, r + 0.06), name, va="bottom")
    ph = np.linspace(0, 2 * np.pi, 20)
    cv.add_obstacle(p + (r + 0.02) * np.c_[np.cos(ph), np.sin(ph)])
    return p


def charge_force(cv, p, direction, length, label=None, r=R_CHARGE, label_side="above"):
    """전하 p에 작용하는 전기력 화살표(원 가장자리에서 시작). direction: +1(+x) / -1(−x).
    라벨은 요청으로 등록: 화살표 위(label_side="above") 우선, 막히면 아래 (글자 배치 때 결정)."""
    p = np.asarray(p, float)
    s = 1.0 if direction > 0 else -1.0
    a = p + (s * r, 0.0)
    b = a + (s * length, 0.0)
    cv.arrow(a, b, lw=1.4, head=0.16)
    if label:
        up, dn = (0.0, 1.0), (0.0, -1.0)
        cv.label(label, near=[a, b], dirs=[up, dn] if label_side == "above" else [dn, up], gap=0.06)
    return a, b

"""보어 수소 원자 모형: 에너지 준위 도표, 궤도(원호)와 전이, 광자(물결 화살표), 선 스펙트럼 띠
근거(확인): 평가원 2027 6월 물리학I 5번(궤도·광자), 9월 5번(준위·스펙트럼)
            교육청 2026 3월 12번(궤도 + 준위값), 5월 8번, 7월 1번, 10월 10번
표기
- 준위: 가는 가로선, 오른쪽에 n=2…(n 이탤릭), 왼쪽에 E2…(선택). 세로축 선(9월 5번), 교육청은 위 화살촉 + "에너지".
- 전이: 세로 화살표(방출은 아래로), 이름(a, b, c 로마체)은 화살표 옆.
- 궤도: 원자핵 ⊕(회색 원 + +) 중심의 원호, n 라벨은 원호 끝. 전이는 궤도 사이 곧은 화살표.
- 광자: 물결선 + 화살촉, 라벨 λa(아래첨자 로마체).
- 스펙트럼: 검은 띠 + 흰 선, 위에 파장 눈금(괄호형 축), 아래 지시선 + ㉠.
모든 이름·라벨은 요청으로 등록(글자 배치 때 자리 결정). 좌표 cm."""
import numpy as np
from matplotlib.patches import Circle

E1 = -13.6        # eV
HC = 1239.84      # eV·nm


def E_n(n):
    return E1 / n ** 2


def photon_energy(n_from, n_to):
    return abs(E_n(n_from) - E_n(n_to))


def wavelength_nm(n_from, n_to):
    return HC / photon_energy(n_from, n_to)


def _u(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _nlab(n):
    return rf"$n\!=\!{n}$"


# ---------------------------------------------------------------- 에너지 준위
class EnergyLevels:
    """ns: 그릴 양자수들, x0~x1: 선 범위, y0: 가장 낮은 준위 높이, height: 가장 낮은~높은 준위 거리(cm).
    energies: {n: E} (기본 수소 E_n). 위치는 에너지에 비례.
    left_labels: 왼쪽 E_n 라벨, axis: 왼쪽 세로선, axis_label: 위 화살촉 + 라벨(예 "에너지")"""
    def __init__(self, cv, ns, x0=0.0, x1=4.0, y0=0.0, height=3.0, energies=None, left_labels=False,
                 right_labels=True, axis=True, axis_label=None, lw=0.6):
        self.cv, self.ns, self.x0, self.x1 = cv, tuple(ns), x0, x1
        E = energies or {n: E_n(n) for n in ns}
        lo, hi = min(E[n] for n in ns), max(E[n] for n in ns)
        self._y = {n: y0 + height * (E[n] - lo) / (hi - lo) for n in ns}
        top = max(self._y.values())
        if axis:
            if axis_label:
                cv.arrow((x0, y0 - 0.15), (x0, top + 0.45), lw=0.6, head=0.13, color=cv.s["line"])
                cv.label(axis_label, near=(x0, top + 0.45), dirs=[(1, 0.4), (-1, 0.4)], gap=0.08, size=8)
            else:
                cv.line([(x0, y0 - 0.15), (x0, top + 0.12)], lw=lw)
        for n in ns:
            y = self._y[n]
            cv.line([(x0, y), (x1, y)], lw=lw)
            if right_labels:
                cv.label(_nlab(n), anchors=[((x1, y + dy), (1, 0)) for dy in (0, 0.07, -0.07, 0.14, -0.14)],
                         gap=0.08, mode="first", prio=0)
            if left_labels:
                cv.label(rf"$E_{n}$", anchors=[((x0, y + dy), (-1, 0)) for dy in (0, 0.07, -0.07, 0.14, -0.14)],
                         gap=0.05, mode="first", prio=0)

    def y(self, n):
        return self._y[n]

    def transition(self, n_from, n_to, x, name=None, head=0.13):
        """n_from → n_to 세로 화살표 (x 위치). 이름은 화살표 옆(요청). 반환 (시작점, 끝점)"""
        a = np.array([x, self._y[n_from]]); b = np.array([x, self._y[n_to]])
        self.cv.arrow(a, b, lw=0.7, head=head, color=self.cv.s["line"])
        if name:
            self.cv.label(name, near=[a, b], roman=len(name) == 1, dirs=[(1, 0), (-1, 0)], gap=0.08)
        return a, b


# ---------------------------------------------------------------- 보어 궤도
class BohrOrbits:
    """원자핵 center를 중심으로 한 궤도 원호(a0~a1도). 반지름 기본 r1·n² (radii로 직접 지정 가능).
    n_label: 각 원호의 어느 끝에 n 라벨을 둘지 "a0"|"a1"."""
    def __init__(self, cv, center=(0, 0), ns=(1, 2, 3), r1=0.3, radii=None, a0=0, a1=90,
                 n_label="a0", nucleus=True, nucleus_label="원자핵", lw=0.6):
        self.cv, self.c = cv, np.asarray(center, float)
        self._r = radii or {n: r1 * n ** 2 for n in ns}
        self.a0, self.a1 = a0, a1
        for n in ns:
            cv.arc(self.c, self._r[n], a0, a1, lw=lw)
            if n_label:
                ang = a0 if n_label == "a0" else a1
                end = self.c + self._r[n] * np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
                tan = np.array([-np.sin(np.radians(ang)), np.cos(np.radians(ang))])
                out = -tan if n_label == "a0" else tan                # 원호 바깥(끝 너머) 방향
                cv.label(_nlab(n), near=end, dirs=[out, out + np.array([0.3, 0]), out - np.array([0.3, 0])],
                         gap=0.05, prio=0)
        if nucleus:
            r = 0.085
            cv.ax.add_patch(Circle(self.c, r, fc=cv.s["gray_dark"], ec=cv.s["line"], lw=0.5 * cv.k, zorder=5))
            cv.line([self.c - (r * 0.6, 0), self.c + (r * 0.6, 0)], lw=0.5, z=5.1)
            cv.line([self.c - (0, r * 0.6), self.c + (0, r * 0.6)], lw=0.5, z=5.1)
            if nucleus_label:
                cv.label(nucleus_label, near=self.c, dirs=[(-1, 0), (0, -1), (1, -1)], gap=r + 0.05, size=8)

    def r(self, n):
        return self._r[n]

    def pt(self, n, ang):
        a = np.radians(ang)
        return self.c + self._r[n] * np.array([np.cos(a), np.sin(a)])

    def jump(self, n_from, n_to, ang, ang_to=None, name=None, head=0.13):
        """궤도 n_from(각 ang) → n_to(각 ang_to, 기본 같음) 곧은 화살표. 이름은 옆(요청)"""
        p = self.pt(n_from, ang); q = self.pt(n_to, ang if ang_to is None else ang_to)
        self.cv.arrow(p, q, lw=0.7, head=head, color=self.cv.s["line"])
        if name:
            d = _u(q - p); nrm = np.array([-d[1], d[0]])
            self.cv.label(name, near=[p, q], roman=len(name) == 1, dirs=[nrm, -nrm], gap=0.08)
        return p, q


def photon(cv, p, d, length=None, name=None, amp=0.045, waves=3, head=0.12):
    """광자: p에서 d 방향 물결선 + 화살촉. length 기본 |d|. 이름(λa)은 시작점 쪽(요청). 반환 (시작, 촉 끝)"""
    p = np.asarray(p, float); d = np.asarray(d, float)
    L = float(length if length is not None else np.linalg.norm(d)); u = _u(d)
    n = np.array([-u[1], u[0]])
    Lw = L - head * 1.3
    t = np.linspace(0, Lw * 0.8, 120)
    env = np.minimum(1, np.minimum(t, Lw * 0.8 - t) / 0.06)          # 양끝을 부드럽게
    wav = p + t[:, None] * u + (amp * env * np.sin(2 * np.pi * waves * t / (Lw * 0.8)))[:, None] * n
    cv.line(wav, lw=0.6, z=5)
    tip = p + u * L
    cv.arrow(wav[-1], tip, lw=0.6, head=head, color=cv.s["line"])
    cv.add_obstacle(wav)
    if name:
        cv.label(name, near=wav[:40], dirs=[n, -n, -u], gap=0.06)
    return p, tip


# ---------------------------------------------------------------- 스펙트럼
class _Spec:
    def __init__(self, x0, w, lam):
        self.x0, self.w, self.lam = x0, w, lam

    def x(self, l):
        if not (self.lam[0] - 1e-9 <= l <= self.lam[1] + 1e-9):
            raise ValueError("파장이 띠 범위 밖")
        return self.x0 + self.w * (l - self.lam[0]) / (self.lam[1] - self.lam[0])


def spectrum(cv, x0=0.0, y0=0.0, w=3.0, h=0.3, lam=(400, 700), lines=(), ticks=(400, 500, 600, 700),
             unit="파장(nm)", marks=None, line_lw=1.4):
    """선 스펙트럼 띠: 검은 띠 + 흰 선. 위에 괄호형 파장축(눈금·값), 오른쪽 위 단위.
    marks: {파장: "㉠"} — 선 아래 지시선 + 기호(요청). 반환: 위치 변환 객체(.x(λ))"""
    sp = _Spec(x0, w, lam)
    cv.poly([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], fc="black", z=2)
    for l in lines:
        x = sp.x(l)
        cv.line([(x, y0), (x, y0 + h)], color="white", lw=line_lw, z=2.5)
    ya = y0 + h + 0.18
    if ticks:
        cv.line([(x0, ya), (x0 + w, ya)], lw=0.5)
        for tk in ticks:
            x = sp.x(tk)
            cv.line([(x, ya - 0.07), (x, ya)], lw=0.5)
            t = cv.text((x, ya + 0.05), rf"${tk}$", va="bottom")
            t._narrow_ok = True                  # 눈금값: 축과 단위 사이가 관례 자리
        if unit:
            cv.label(unit, near=(x0 + w, ya + 0.36), dirs=[(0, 1), (1, 0)], gap=0.1, size=8)
    for l, s in (marks or {}).items():
        x = sp.x(l)
        cv.line([(x, y0), (x, y0 - 0.22)], lw=0.5, z=2.6)
        cv.label(s, near=(x, y0 - 0.22), dirs=[(0, -1)], gap=0.04)
    return sp

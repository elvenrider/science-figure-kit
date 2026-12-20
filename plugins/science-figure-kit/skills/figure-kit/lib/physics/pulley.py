"""2D 역학 원소: 고정 도르래

좌표는 cm. 바퀴 모양은 '회색 바퀴 + 축 고리' (교과서·기출 스타일).

배치
  Pulley.at_corner(C, d1, d2, h1, h2, r)
      C      : 두 면이 만나는 꼭짓점 (책상 모서리, 두 빗면의 꼭대기 등)
      d1, d2 : 꼭짓점에서 각 면을 따라 멀어지는 방향 (단위벡터가 아니어도 됨)
               - 책상 모서리(왼쪽 끝): d1=(1,0) 책상 윗면, d2=(0,-1) 줄이 떨어지는 방향
               - 두 빗면 꼭대기: d1=unit(180+θ1), d2=unit(-θ2)
      h1, h2 : 각 면에서 줄까지의 높이. 상자 중심 높이에서 줄을 걸려면 상자 높이의 절반.
               수직 낙하 쪽 h는 '모서리에서 줄까지의 수평 거리'.
      r      : 바퀴 반지름
      중심 c 는 (c-C)·n_i = h_i - r (i=1,2) 의 해. 줄 i 는 접점 T_i = c + r n_i 에서
      면 i 와 평행하게 나간다.
      받침(mount) 자동 선택: 한쪽 면이 연직이면 'bracket'(모서리에서 내민 받침),
      아니면 'post'(꼭짓점에서 올라온 기둥).

  Pulley.on_ceiling(x, y_ceil, r, drop)  : 천장(회색 띠)에 매단 도르래 (줄은 rope(cv, A, B)로)

줄
  p.strings(cv, P1, P2) : at_corner 배치에서 면1 쪽 줄 끝 P1 → 바퀴 → 면2 쪽 줄 끝 P2.
                          P1, P2 는 보통 상자 옆면 중점(Box.face(...)).
  p.rope(cv, A, B, cw)  : 임의의 두 외부점 A, B 를 잇는 감긴 줄 (천장 도르래 등).
  반환값: 바퀴 위 두 접점 — 장력 화살표 시작점으로 쓴다.
"""
import numpy as np
from matplotlib.patches import Circle
from surfaces import ceiling_band

PULLEY_FILL = {"mono": "#cfcfcf", "color": "#b8c4cc"}


def _u(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _perp(v):
    return np.array([-v[1], v[0]])


class Pulley:
    def __init__(self, r, center):
        self.r = float(r)
        self.c = np.asarray(center, float)
        self.mount = None
        self.T1 = self.T2 = None

    # ---------------- 배치 ----------------
    @classmethod
    def at_corner(cls, C, d1, d2, h1, h2, r, mount="auto"):
        C, d1, d2 = np.asarray(C, float), _u(d1), _u(d2)
        n1 = _perp(d1);  n1 = n1 if np.dot(n1, d2) < 0 else -n1   # 면1 바깥 법선
        n2 = _perp(d2);  n2 = n2 if np.dot(n2, d1) < 0 else -n2   # 면2 바깥 법선
        A = np.array([n1, n2])
        off = np.linalg.solve(A, [h1 - r, h2 - r])
        p = cls(r, C + off)
        p.C, p.d1, p.d2, p.n1, p.n2 = C, d1, d2, n1, n2
        p.T1, p.T2 = p.c + r * n1, p.c + r * n2
        if mount == "auto":
            vertical = any(abs(abs(d[1]) - 1) < 1e-9 for d in (d1, d2))
            mount = "bracket" if vertical else "post"
        p.mount = mount
        return p

    @classmethod
    def on_ceiling(cls, x, y_ceil, r, drop=1.0, half=None):
        p = cls(r, (x, y_ceil - drop))
        p.mount = "ceiling"
        p._ceil = (float(y_ceil), half if half is not None else 3 * r)
        return p

    # ---------------- 그리기 ----------------
    def draw(self, cv, z=4):
        k, s, r, c = cv.k, cv.s, self.r, self.c
        edge = s["line"]
        # 받침 (바퀴 뒤)
        if self.mount == "bracket":
            # 꼭짓점 근처 두 면 위의 점과 축을 잇는 삼각 받침
            # 바퀴 축에서 모서리 쪽으로 넓어지는 회색 쐐기 (면1 위, 면2 옆에 붙음)
            a = self.C + self.d1 * max(1.6 * r, 0.35)
            b = self.C + self.d2 * max(0.7 * r, 0.15)
            cv.poly([self.C, a, c + self.n1 * 0.0, b], fc=PULLEY_FILL.get(cv.style, "#cfcfcf"),
                    ec=edge, lw=0.6, z=z - 0.6)
        elif self.mount == "post":
            w = max(0.18 * r, 0.05)
            v = _u(c - self.C) if np.linalg.norm(c - self.C) > 1e-9 else np.array([0, 1.0])
            q = _perp(v) * w
            cv.poly([self.C - q, self.C + q, c + q, c - q], fc="white", ec=edge, lw=0.6, z=z - 0.6)
        elif self.mount == "ceiling":
            y, hw = self._ceil
            x = c[0]
            cv.line([c, (x, y)], lw=0.8, z=z - 0.6)
            ceiling_band(cv, x - hw, x + hw, y, label=None)     # 수능 관례: 회색 띠 (빗금 아님)
        # 바퀴
        cv.ax.add_patch(Circle(c, r, fc=PULLEY_FILL.get(cv.style, "#cfcfcf"),
                               ec=edge, lw=0.8 * k, zorder=z))
        cv.ax.add_patch(Circle(c, 0.5 * r, fc="none", ec=edge, lw=0.6 * k, zorder=z + 0.1))
        cv.ax.add_patch(Circle(c, max(0.16 * r, 0.035), fc="white", ec=edge, lw=0.5 * k, zorder=z + 0.2))
        ph = np.linspace(0, 2 * np.pi, 48)
        cv.add_obstacle(c + r * np.c_[np.cos(ph), np.sin(ph)])
        return self

    def strings(self, cv, P1, P2, z=4.5):
        """at_corner 배치: P1 → T1 → (바깥쪽으로 감김) → T2 → P2"""
        a1 = np.arctan2(self.n1[1], self.n1[0])
        a2 = np.arctan2(self.n2[1], self.n2[0])
        da = (a2 - a1 + np.pi) % (2 * np.pi) - np.pi      # 짧은 호 (바깥쪽)
        ph = a1 + np.linspace(0, da, 40)
        arc = self.c + self.r * np.c_[np.cos(ph), np.sin(ph)]
        path = np.vstack([np.asarray(P1, float), arc, np.asarray(P2, float)])
        cv.line(path, color=cv.s["string"], z=z)
        cv.add_obstacle(path)
        return self.T1, self.T2

    # ---- 임의 배치용 (천장 도르래 등): 외부점 A → 감김 → 외부점 B ----
    def _touch(self, P, cw, incoming):
        v = np.asarray(P, float) - self.c
        d = np.linalg.norm(v)
        if d <= self.r:
            raise ValueError("점이 도르래 안쪽에 있음")
        phi, a = np.arctan2(v[1], v[0]), np.arccos(self.r / d)
        sgn = 1 if cw else -1
        for th in (phi + a, phi - a):
            T = self.c + self.r * np.array([np.cos(th), np.sin(th)])
            move = sgn * np.array([np.sin(th), -np.cos(th)])
            seg = (T - P) if incoming else (P - T)
            if np.dot(seg, move) > 0:
                return T
        raise RuntimeError("접점 계산 실패")

    def rope(self, cv, A, B, cw=True, z=4.5):
        A, B = np.asarray(A, float), np.asarray(B, float)
        T1, T2 = self._touch(A, cw, True), self._touch(B, cw, False)
        t1 = np.arctan2(*(T1 - self.c)[::-1]); t2 = np.arctan2(*(T2 - self.c)[::-1])
        span = ((t1 - t2) if cw else (t2 - t1)) % (2 * np.pi)
        ph = t1 - np.linspace(0, span, 40) if cw else t1 + np.linspace(0, span, 40)
        path = np.vstack([A, self.c + self.r * np.c_[np.cos(ph), np.sin(ph)], B])
        cv.line(path, color=cv.s["string"], z=z)
        cv.add_obstacle(path)
        return T1, T2

"""레일(곡선 궤도): 꺾은선의 모서리를 원호로 둥글린 경로 + 경로 위 상자·점, 아래쪽 마찰 띠, 높이 치수
근거(확인): 평가원 2027 6월 물리학I 17번 / 교육청 2026 3월 18번, 5월 20번, 7월 18번, 10월 19번
표기
- 레일: 실선 하나(빗면처럼 아래 채움 없음), 모서리는 둥글게.
- 마찰 구간: 레일 아래쪽(-n)에 붙은 회색 띠 + 지시선 + "마찰 구간 Ⅰ" (지시선과 글자는 글자 배치 때 자리 결정).
- 높이: 세로 치수선(양끝 화살촉, 라벨은 선 가운데를 끊고), 기준 높이는 가는 점선(level_line).
- 경로 위 점: 채운 점 + 로마체 이름(요청으로 등록).
좌표 cm. 경로는 왼쪽→오른쪽으로 주는 것을 기본으로 한다(n = 진행 방향의 왼쪽 = 레일 위쪽)."""
import numpy as np
from parts2d import Box
from annot import dim_gap

_DASH = (0, (3, 2))


def _u(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


class Track:
    """Track(pts, r): pts 꼭짓점들(cm), r 모서리 반지름(하나 또는 모서리마다). 짧은 구간에서는 자동으로 줄임.
    .path(촘촘한 점) .tangents .length .at(s) .at_x(x) .s_at_x(x) .corners"""
    def __init__(self, pts, r=0.4, step=0.02):
        P = np.asarray(pts, float)
        rs = np.broadcast_to(np.asarray(r, float), (max(len(P) - 2, 0),))
        out = [P[0]]
        self.corners = []
        for i in range(1, len(P) - 1):
            V, a, b = P[i], _u(P[i] - P[i - 1]), _u(P[i + 1] - P[i])
            cr = a[0] * b[1] - a[1] * b[0]
            phi = np.arccos(np.clip(a @ b, -1, 1))
            if phi < 1e-9:
                out.append(V); continue
            t = rs[i - 1] * np.tan(phi / 2)
            tmax = 0.5 * min(np.linalg.norm(V - P[i - 1]), np.linalg.norm(P[i + 1] - V))
            t = min(t, tmax)
            reff = t / np.tan(phi / 2)
            T1, T2 = V - a * t, V + b * t
            n = np.array([-a[1], a[0]]) if cr > 0 else np.array([a[1], -a[0]])
            C = T1 + n * reff
            th1 = np.arctan2(*(T1 - C)[::-1]); th2 = np.arctan2(*(T2 - C)[::-1])
            sweep = (th2 - th1 + np.pi) % (2 * np.pi) - np.pi
            ph = th1 + np.linspace(0, sweep, max(8, int(abs(sweep) / np.radians(2)) + 2))
            arc = C + reff * np.c_[np.cos(ph), np.sin(ph)]
            arc[0], arc[-1] = T1, T2
            self.corners.append(dict(V=V, T1=T1, T2=T2, center=C, r=reff, arc=arc))
            out.extend(arc)
        out.append(P[-1])
        Q = np.array(out)
        keep = np.r_[True, np.linalg.norm(np.diff(Q, axis=0), axis=1) > 1e-12]
        Q = Q[keep]
        dense = [Q[:1]]                                   # 직선 구간을 촘촘히
        for a, b in zip(Q[:-1], Q[1:]):
            k = max(1, int(np.linalg.norm(b - a) / step))
            dense.append(a + (b - a) * (np.arange(1, k + 1)[:, None] / k))
        self.path = np.vstack(dense)
        seg = np.diff(self.path, axis=0)
        L = np.linalg.norm(seg, axis=1)
        self.cum = np.r_[0, np.cumsum(L)]
        self.length = float(self.cum[-1])
        tan = seg / L[:, None]
        self.tangents = np.vstack([tan, tan[-1:]])
        self.pts = P

    # ---------- 경로 위 위치 ----------
    def at(self, s):
        """경로를 따라 거리 s인 점과 접선 단위벡터"""
        s = float(np.clip(s, 0, self.length))
        i = int(np.clip(np.searchsorted(self.cum, s, side="right") - 1, 0, len(self.path) - 2))
        f = (s - self.cum[i]) / (self.cum[i + 1] - self.cum[i])
        p = self.path[i] + f * (self.path[i + 1] - self.path[i])
        return p, self.tangents[i].copy()

    def s_at_x(self, x):
        """경로가 처음으로 x를 지나는 곳의 s (x가 단조인 구간 가정)"""
        X = self.path[:, 0]
        for i in range(len(X) - 1):
            if (X[i] - x) * (X[i + 1] - x) <= 0 and X[i] != X[i + 1]:
                f = (x - X[i]) / (X[i + 1] - X[i])
                return float(self.cum[i] + f * (self.cum[i + 1] - self.cum[i]))
        raise ValueError("경로가 x를 지나지 않음")

    def at_x(self, x):
        return self.at(self.s_at_x(x))

    def normal(self, s):
        _, t = self.at(s)
        return np.array([-t[1], t[0]])

    # ---------- 그리기 ----------
    def draw(self, cv, z=2):
        cv.line(self.path, z=z)
        cv.add_obstacle(self.path[::3])
        return self

    def box(self, cv, s, w, h, label=None, **kw):
        """경로 위 s에 바닥 중점을 둔 상자(접선 방향으로 기울어짐). 곧은 구간에서 쓸 것. 반환: Box"""
        p, t = self.at(s)
        b = Box(w, h, base=p, t=t, **kw)
        b.n = np.array([-t[1], t[0]])
        b.draw(cv, label=label)
        return b

    def point(self, cv, s, name=None, dirs=None, r=0.045):
        """경로 위 점 + 이름(요청). 기본 후보: 레일 아래쪽(-n) 먼저"""
        p, t = self.at(s)
        n = np.array([-t[1], t[0]])
        cv.dot(p, r=r)
        if not name:
            return None
        dirs = dirs or [-n, -n + t, -n - t, n + t, n - t, n]
        return cv.label(name, near=p, roman=True, dirs=dirs, gap=r + 0.06)

    def friction(self, cv, s0, s1, depth=0.12, label="마찰 구간", lead=0.55, dirs=None, size=8):
        """s0~s1 구간 레일 아래쪽(-n)에 회색 띠. label은 지시선과 함께 요청으로 등록.
        반환: 띠 다각형 점들"""
        i0 = int(np.searchsorted(self.cum, s0)); i1 = int(np.searchsorted(self.cum, s1))
        P = np.vstack([self.at(s0)[0], self.path[i0:i1], self.at(s1)[0]])
        T = np.vstack([self.at(s0)[1], self.tangents[i0:i1], self.at(s1)[1]])
        N = np.c_[-T[:, 1], T[:, 0]]
        band = np.vstack([P, (P - N * depth)[::-1]])
        cv.poly(band, fc=cv.s["gray"], z=0.8)
        if label:
            sm = 0.5 * (s0 + s1)
            m, t = self.at(sm)
            n = np.array([-t[1], t[0]])
            dirs = dirs or [_u(-n), _u(n - t), _u(n + t), _u(-n - t), _u(-n + t), _u(n)]
            anchors = []
            for d in dirs:
                start = m - n * depth if d @ n < 0 else m
                L = lead * 0.35 if d @ n < -0.99 else lead            # 띠 바로 아래는 짧은 지시선
                anchors.append((start + d * L, d))

            def on_place(req, m=m, n=n):
                bb = req.bbox
                c = np.array([(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2])
                start = m - n * depth if (c - m) @ n < 0 else m
                q = np.array([np.clip(start[0], bb[0], bb[2]), np.clip(start[1], bb[1], bb[3])])
                v = q - start
                if np.linalg.norm(v) < 1e-9:
                    return
                end = q - _u(v) * 0.04
                cv.line([start, end], lw=0.5, z=1)
                req.own = np.array([start, end])          # 점검 때 자기 지시선은 장애물 아님

            cv.label(label, anchors=anchors, gap=0.03, size=size, on_place=on_place, room=0.2)
        return band


def level_line(cv, x0, x1, y, lw=0.5):
    """기준 높이 점선 (가는 점선)"""
    cv.ax.plot([x0, x1], [y, y], color=cv.s["line"], lw=lw * cv.k, ls=_DASH, zorder=1)
    cv.add_obstacle([(x0, y), (x1, y)])


def height_dim(cv, x, y0, y1, label, **kw):
    """세로 높이 치수선 (양끝 화살촉, 라벨은 가운데를 끊고; 짧으면 옆). 반환: annot.dim_gap 결과"""
    return dim_gap(cv, (x, y0), (x, y1), label, offset=0.0, ext=False, **kw)

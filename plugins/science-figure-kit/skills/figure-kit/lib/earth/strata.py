"""지질 단면 — 암석 무늬, 울퉁불퉁한 경계(부정합·관입 접촉면), 접촉 변성 띠, 범례.

근거(확인): 평가원 2021학년도 6월 모의평가 지구과학Ⅰ 14번 (가) — 석회암(벽돌), 셰일(가로줄),
사암(흩뿌린 점), 화성암(v), 변성 부분(회색 띠, 관입암 둘레의 모암 쪽). 기본 치수는 그 그림
(인쇄 너비 약 6 cm)에서 잰 값: 벽돌 높이 0.11·너비 0.22, 셰일 간격 0.13, v 간격 0.5×0.25,
변성 띠 너비 0.1 cm, 경계 요철 진폭 약 0.03 cm. 역암·이암 등 다른 무늬는 아직 없음(추측 금지).

    import strata as G
    G.fill(cv, 다각형, "limestone")            # "limestone" | "shale" | "sandstone" | "igneous"
    edge = G.wavy((0, 3), (6, 3), amp=0.03)    # 울퉁불퉁한 경계선 (점 배열) → 영역 다각형에 이어 붙임
    G.contact_band(cv, 관입암_경계선, 모암_다각형)   # 모암 쪽에만 회색 변성 띠
    G.legend(cv, [("limestone", "석회암"), ("band", "변성 부분")], origin=(0, -0.5))

단면 전체는 Section으로 생성 순서(오래된 것 먼저)대로 쌓는 것이 기본이다. 나중 관입체가 먼저 생긴
암석(먼저 관입한 화성암 포함)을 덮고, 그 둘레 모든 모암에 변성 띠가 생긴다 — 관입 순서가 그림에 드러남.

    sec = G.Section((0, 0, 6, 4))              # 틀 (x0, y0, x1, y1) cm
    sec.unit(사암_다각형, "sandstone")         # 퇴적층(띠 없음)
    sec.intrude(A_다각형)                      # 화성암 A 관입: 둘레 모암에 띠
    sec.intrude(B_다각형, dx=0.32, dy=0.32)    # 나중 관입 B: A도 뚫고 A 안에도 띠
    sec.draw(cv)

영역 다각형은 cm 좌표 (N, 2). 무늬는 그 영역으로 잘라(clip) 그리며 영역 윤곽선은 그리지 않는다
(경계는 cv.line으로 따로 — 층 경계·관입 경계 굵기를 따로 정하기 위해).
그리는 순서: 무늬 → 변성 띠 → 관입암(흰 바탕 + v) → 경계선 → 글자.
"""
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle
from matplotlib.path import Path

from core import BASE

PATTERN_LW = 0.35          # pt — 무늬 선 (기출: 경계선보다 가늘다)
BAND = "#cbcbcb"           # 기출 실측 밝기 203
KINDS = ("limestone", "shale", "sandstone", "igneous")


def _clip(cv, region):
    return Polygon(np.asarray(region, float), closed=True, transform=cv.ax.transData)


def _add(cv, xs, ys, clip, z, lw=PATTERN_LW, **kw):
    ln = Line2D(xs, ys, color=cv.s["line"], lw=lw * cv.k, zorder=z, solid_capstyle="butt", **kw)
    cv.ax.add_line(ln); ln.set_clip_path(clip); return ln


def fill(cv, region, kind, z=2, seed=0, **p):
    """영역에 암석 무늬. 반환: 추가한 Line2D 목록(모두 영역으로 잘림)."""
    if kind not in KINDS:
        raise ValueError(f"무늬는 {KINDS} 중 하나 (기출 근거가 있는 것만)")
    R = np.asarray(region, float); (x0, y0), (x1, y1) = R.min(0), R.max(0)
    clip = _clip(cv, R); out = []
    if kind == "shale":
        s = p.get("spacing", 0.13)
        for y in np.arange(y0 + s / 2, y1, s):
            out.append(_add(cv, [x0, x1], [y, y], clip, z))
    elif kind == "limestone":
        h, w = p.get("h", 0.11), p.get("w", 0.22)
        for i, y in enumerate(np.arange(y0, y1 + h, h)):
            out.append(_add(cv, [x0, x1], [y, y], clip, z))
            off = (i % 2) * w / 2
            for x in np.arange(np.floor(x0 / w) * w - w + off, x1 + w, w):
                out.append(_add(cv, [x, x], [y, y + h], clip, z))
    elif kind == "sandstone":
        s = p.get("spacing", 0.1); r = 0.8 * s
        rng = np.random.default_rng(seed); poly = Path(R)
        target = int(abs(_area(R)) / s ** 2 * 0.9); pts = np.empty((0, 2)); tries = 0
        while len(pts) < target and tries < target * 60:
            q = rng.uniform((x0, y0), (x1, y1), size=(64, 2)); tries += 64
            q = q[poly.contains_points(q)]
            for c in q:
                if len(pts) == 0 or np.min(np.hypot(*(pts - c).T)) >= r:
                    pts = np.vstack([pts, c])
        ln = Line2D(pts[:, 0], pts[:, 1], ls="none", marker="o", ms=p.get("ms", 1.0) * cv.k,
                    mfc=cv.s["line"], mec="none", zorder=z)
        cv.ax.add_line(ln); ln.set_clip_path(clip); out.append(ln)
    elif kind == "igneous":
        dx, dy, sz = p.get("dx", 0.5), p.get("dy", 0.25), p.get("size", 0.085)
        poly = Path(R)
        xs0 = np.floor(x0 / dx) * dx
        for j, y in enumerate(np.arange(y0 + dy / 2, y1, dy)):
            for x in np.arange(xs0 + dx / 2 + (j % 2) * dx / 2, x1, dx):
                v = np.array([(x - sz / 2, y + sz * 0.55), (x, y - sz * 0.45), (x + sz / 2, y + sz * 0.55)])
                if any(np.hypot(x - kx, y - ky) < kr for kx, ky, kr in p.get("keepout", ())):
                    continue                        # 글자 자리(keepout=[(x, y, 반지름)]) 비움
                if poly.contains_points(v).all():
                    out.append(_add(cv, v[:, 0], v[:, 1], clip, z, lw=PATTERN_LW * 1.3,
                                    solid_joinstyle="miter"))
    return out


def _area(R):
    x, y = R[:, 0], R[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def wavy(p0, p1, amp=0.03, wavelength=0.25, seed=0, step=0.01):
    """p0→p1 직선을 따라 수직 방향으로 부드럽게 울퉁불퉁한 선 (N, 2). 양 끝은 정확히 p0, p1.
    amp: 최대 벗어남(cm), wavelength: 요철의 대략적 길이(cm)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0); d = (p1 - p0) / L; n = np.array([-d[1], d[0]])
    N = max(int(L / step), 8); t = np.linspace(0, 1, N)
    rng = np.random.default_rng(seed)
    sig = max(wavelength / step / 4, 1)
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
    noise = np.convolve(rng.normal(size=N + len(k)), k / k.sum(), "same")[len(k) // 2:len(k) // 2 + N]
    noise *= np.sin(np.pi * t) ** 0.3                    # 끝으로 갈수록 0
    noise -= noise[0] + (noise[-1] - noise[0]) * t
    m = np.abs(noise).max()
    if m > 0: noise *= amp / m
    return p0 + np.outer(t * L, d) + np.outer(noise, n)


def contact_band(cv, line, host, width=0.1, z=2.5):
    """관입 경계선 line을 따라 모암(host 다각형) 쪽에만 회색 변성 띠(너비 width cm)."""
    L = np.asarray(line, float)
    ln = Line2D(L[:, 0], L[:, 1], color=BAND, lw=2 * width / 2.54 * 72 * cv.k, zorder=z,
                solid_capstyle="butt", solid_joinstyle="round")
    cv.ax.add_line(ln); ln.set_clip_path(_clip(cv, host)); return ln


def legend(cv, items, origin=(0, 0), box=(0.6, 0.25), cols=3, col_w=1.8, row_h=0.42, gap=0.12):
    """범례: [(무늬 이름|"band", 글자), ...]. 기출처럼 상자(무늬) + 오른쪽 글자.
    반환: [{"box": ((x0,y0),(x1,y1)), "text": Text}, ...]"""
    out = []; bw, bh = box
    for i, (kind, s) in enumerate(items):
        x0 = origin[0] + (i % cols) * col_w; y0 = origin[1] - (i // cols) * row_h
        R = [(x0, y0), (x0 + bw, y0), (x0 + bw, y0 + bh), (x0, y0 + bh)]
        if kind == "band":
            cv.ax.add_patch(Rectangle((x0, y0), bw, bh, fc=BAND, ec="none", zorder=2))
        else:
            fill(cv, R, kind, **{"sandstone": {"spacing": 0.08}, "igneous": {"dx": 0.3, "dy": 0.15}}.get(kind, {}))   # 기출 범례: v 3개
            cv.poly(R, fc="none", ec=cv.s["line"], lw=BASE["lw"] * 0.8, z=3)
        t = cv.text((x0 + bw + gap, y0 + bh / 2), s, ha="left")
        out.append({"box": ((x0, y0), (x0 + bw, y0 + bh)), "text": t})
    return out


def _signed_area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


class Section:
    """생성 순서대로 쌓는 지질 단면. 모든 다각형은 틀 안(경계 위 포함)에 있어야 한다.
    unit(): 퇴적층 등(변성 띠 없음). intrude(): 관입암 — 그때까지 그려진 모든 암석 위에 덮이고,
    둘레(틀 안, 관입체 바깥)에 너비 width의 회색 변성 띠. 경계선은 각 암체의 윤곽선이며
    나중 암체(띠·바탕)가 먼저 암체의 경계선을 덮는다(기출 14번: B의 띠가 C의 경계를 끊음)."""

    def __init__(self, frame, edge_lw=None):
        x0, y0, x1, y1 = frame
        self.frame = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
        self.box = (x0, y0, x1, y1); self.edge_lw = edge_lw
        self.items = []; self.parts = []

    def _check(self, poly):
        P = np.asarray(poly, float); x0, y0, x1, y1 = self.box; e = 1e-9
        if (P[:, 0] < x0 - e).any() or (P[:, 0] > x1 + e).any() or \
           (P[:, 1] < y0 - e).any() or (P[:, 1] > y1 + e).any():
            raise ValueError("다각형이 틀 밖으로 나감 — 틀 안으로 잘라서 넘길 것")
        return P

    # ---- 변형: 지금까지 쌓은 것에만 적용(그 뒤에 쌓는 것은 변형 안 됨) ----
    def fault(self, p0, p1, slip=0.3, moving="right"):
        """단층: 선 p0→p1의 moving 쪽("right"|"left") 암석을 선 방향(p0→p1)으로 slip(cm)만큼 이동.
        단층선은 이 시점의 경계선으로 그려지고, 나중에 쌓는 층은 단층선을 덮는다(부정합 아래 단층)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = (p1 - p0) / np.linalg.norm(p1 - p0)
        n = np.array([d[1], -d[0]])                        # 진행 방향 오른쪽
        sgn = 1 if moving == "right" else -1
        new = []
        for P, kind, width, kw in self.items:
            if kind == "fault":
                new.append((P, kind, width, kw)); continue
            mov = _half(P, p0, sgn * n); fix = _half(P, p0, -sgn * n)
            if len(fix) >= 3:
                new.append((fix, kind, width, kw))
            if len(mov) >= 3:
                sh = mov + d * slip
                on_f = abs((mov - p0) @ n) < 1e-6                     # 단층면 위 점은 단층면을 따라 그대로
                for ax, lim in ((0, self.box[0]), (0, self.box[2]), (1, self.box[1]), (1, self.box[3])):
                    k = (abs(mov[:, ax] - lim) < 1e-9) & ~on_f
                    sh[k, ax] = lim                                   # 틀 변에 붙어 있던 점은 틀에 그대로(빈틈 방지)
                m = _clip_rect(sh, self.box)
                if len(m) >= 3:
                    new.append((m, kind, width, kw))
        L = _clip_line(p0, p1, self.box)
        new.append((L, "fault", None, {}))
        self.items = new; return self

    def fold(self, amp=0.4, wavelength=4.0, phase=0.0, tilt=0.0):
        """습곡: 지금까지 쌓은 암석의 점을 y += amp·cos(2π(x−phase)/wavelength) + tilt·x 로 휘게 한다."""
        new = []
        for P, kind, width, kw in self.items:
            Q = _densify(P, 0.05)
            on_edge = (abs(Q[:, 1] - self.box[1]) < 1e-9) | (abs(Q[:, 1] - self.box[3]) < 1e-9)
            dy = amp * np.cos(2 * np.pi * (Q[:, 0] - phase) / wavelength) + tilt * Q[:, 0]
            Q = Q + np.c_[np.zeros(len(Q)), np.where(on_edge, 0.0, dy)]     # 틀 위·아래 변은 그대로(빈틈 방지)
            Q = _clip_rect(Q, self.box) if kind != "fault" else Q
            if len(Q) >= 2:
                new.append((Q, kind, width, kw))
        self.items = new; return self

    def unit(self, poly, kind, **fill_kw):
        self.items.append((self._check(poly), kind, None, fill_kw)); return self

    def intrude(self, poly, kind="igneous", width=0.1, **fill_kw):
        self.items.append((self._check(poly), kind, width, fill_kw)); return self

    def draw(self, cv, z=2.0, frame=True, keepout=()):
        """keepout=[(x, y, r)]: 화성암 v 무늬를 비울 글자 자리(기출: 이름 글자 둘레에 v 없음)."""
        fr = Rectangle(self.frame[0], *(self.frame[2] - self.frame[0]), transform=cv.ax.transData)
        lw = (self.edge_lw or BASE["lw"]) * cv.k
        dz = 2.5 / max(len(self.items), 1)
        self.fault_lines = []
        for i, (P, kind, width, kw) in enumerate(self.items):
            z0 = z + i * dz
            if kind == "fault":
                ln = Line2D(P[:, 0], P[:, 1], color=cv.s["line"], lw=lw * 1.2, zorder=z0 + 0.6 * dz)
                cv.ax.add_line(ln); self.fault_lines.append(ln); self.parts.append({"band": None, "edge": ln})
                continue
            part = {"band": None}
            if width:
                C = np.vstack([P, P[:1]])
                ln = Line2D(C[:, 0], C[:, 1], color=BAND, lw=2 * width / 2.54 * 72 * cv.k,
                            zorder=z0, solid_capstyle="butt", solid_joinstyle="round")
                cv.ax.add_line(ln); ln.set_clip_path(fr); part["band"] = ln   # 안쪽 절반은 제 바탕이 덮음
            pf = Polygon(P, closed=True, fc="white", ec="none", zorder=z0 + 0.2 * dz)
            cv.ax.add_patch(pf); part["fill"] = pf
            if kind == "igneous" and keepout:
                kw = {"keepout": keepout, **kw}
            part["pattern"] = fill(cv, P, kind, z=z0 + 0.4 * dz, **kw)
            C = np.vstack([P, P[:1]])
            ed = Line2D(C[:, 0], C[:, 1], color=cv.s["line"], lw=lw, zorder=z0 + 0.6 * dz,
                        solid_joinstyle="round")
            cv.ax.add_line(ed); ed.set_clip_path(fr); part["edge"] = ed
            self.parts.append(part)
        if frame:
            cv.poly(self.frame, fc="none", ec=cv.s["line"], z=z + 2.6)
        return self


def _half(P, p0, nrm):
    """다각형 P 중 (x − p0)·nrm ≥ 0 인 부분 (Sutherland–Hodgman 한 평면)."""
    P = np.asarray(P, float); out = []
    f = (P - p0) @ nrm
    for i in range(len(P)):
        a, b, fa, fb = P[i - 1], P[i], f[i - 1], f[i]
        if fb >= 0:
            if fa < 0:
                out.append(a + (b - a) * fa / (fa - fb))
            out.append(b)
        elif fa >= 0:
            out.append(a + (b - a) * fa / (fa - fb))
    return np.array(out) if out else np.zeros((0, 2))


def _clip_rect(P, box):
    x0, y0, x1, y1 = box
    for p0, nrm in (((x0, 0), (1, 0)), ((x1, 0), (-1, 0)), ((0, y0), (0, 1)), ((0, y1), (0, -1))):
        if len(P) == 0:
            break
        P = _half(P, np.asarray(p0, float), np.asarray(nrm, float))
    return P


def _clip_line(p0, p1, box):
    t = np.linspace(0, 1, 400)[:, None]
    L = p0 + (p1 - p0) * t
    x0, y0, x1, y1 = box
    m = (L[:, 0] >= x0) & (L[:, 0] <= x1) & (L[:, 1] >= y0) & (L[:, 1] <= y1)
    return L[m]


def _densify(P, step):
    P = np.asarray(P, float); out = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        k = max(int(np.hypot(*(b - a)) / step), 1)
        out += [a + (b - a) * j / k for j in range(k)]
    return np.array(out)

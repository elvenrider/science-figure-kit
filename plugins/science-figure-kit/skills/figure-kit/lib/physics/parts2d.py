"""2D 역학 부품: 빗면, 빗면 위 물체, 각도 표시, 힘 화살표"""
import numpy as np
from core import unit


class Incline:
    """꼭짓점 O에서 각 theta로 올라가는 빗면 (오른쪽 위로 상승).
    along(s): 빗면을 따라 거리 s인 점, t: 빗면 방향 단위벡터, n: 빗면 수직(바깥) 단위벡터"""
    def __init__(self, theta_deg, length, origin=(0.0, 0.0), direction=+1):
        self.th = theta_deg
        self.O = np.asarray(origin, float)
        self.L = length
        self.dir = direction                     # +1: 오른쪽 위로, -1: 왼쪽 위로
        ang = theta_deg if direction > 0 else 180 - theta_deg
        self.t = unit(ang)                       # 빗면 위쪽 방향
        self.n = unit(ang + 90 * direction)      # 빗면에서 바깥(위)쪽 법선

    def along(self, s, h=0.0):
        return self.O + s * self.t + h * self.n

    def draw(self, cv, fill=False, ground=True, angle_label=r"$\theta$", arc_r=0.55):
        """수능 관례: 빗면은 선 하나, 아래 채움 없음(fill=False).
        각도 라벨은 요청으로 등록되고(cv.place_labels() 또는 cv.save 때 배치), 그림 전체의 선·물체·글자를 피해
        이등분선을 따라 호 바깥 첫 빈자리에 놓인다. 자리가 없으면 호 아래, 바닥선 바로 밑.
        호 반지름은 라벨이 놓인 뒤 라벨에 맞춰 그린다.
        반환: dict(arc_r, label_bbox) — 배치 후 채워짐 (배치 전에는 label_bbox=None)"""
        top = self.along(self.L)
        foot = np.array([top[0], self.O[1]])
        if fill:
            cv.poly([self.O, top, foot], fc=cv.s["fill"], z=0.5)
        cv.line([self.O, top], color=cv.s["surface"], z=2)
        if ground:
            cv.line([self.O - np.array([0.25 * self.dir, 0]), foot], color=cv.s["line"], lw=0.6, z=1.5)
        info = dict(arc_r=arc_r, label_bbox=None)
        if angle_label:
            a0, a1 = (0, self.th) if self.dir > 0 else (180 - self.th, 180)
            mid = np.deg2rad(0.5 * (a0 + a1))
            u = np.array([np.cos(mid), np.sin(mid)])
            r_max = min(max(arc_r + 0.5, 0.9 * self.L), 2.5)
            anchors = [(self.O + r * u, u) for r in np.arange(arc_r + 0.05, r_max, 0.02)]
            x = self.O[0] + self.dir * arc_r * 0.75                      # 대안: 호 아래, 바닥선 밑
            anchors.append((np.array([x, self.O[1] - 0.05]), np.array([0.0, -1.0])))

            def on_place(req, O=self.O, a0=a0, a1=a1):
                bb = req.bbox
                inside = bb[1] >= O[1] - 1e-9
                dmin = _rect_dist(O, bb)
                if not inside:
                    r = arc_r
                else:
                    r = max(arc_r, dmin - 0.12) if dmin > arc_r + 0.2 else min(arc_r, dmin - 0.08)
                ph = np.deg2rad(np.linspace(a0, a1, 40))
                cv.line(O + r * np.c_[np.cos(ph), np.sin(ph)], lw=0.6, z=2)
                info.update(arc_r=r, label_bbox=bb)

            cv.label(angle_label, anchors=anchors, mode="first", gap=0.0, on_place=on_place, prio=0,
                     narrow_ok=True)
        return info


def _rect_dist(p, bb):
    """점 p와 직사각형 bb=(x0,y0,x1,y1) 사이 최단 거리"""
    x0, y0, x1, y1 = bb
    dx = max(x0 - p[0], 0, p[0] - x1)
    dy = max(y0 - p[1], 0, p[1] - y1)
    return float(np.hypot(dx, dy))


# ------------------------------------------------------------------
# 상자 (수평면·빗면 공용)
# ------------------------------------------------------------------
_DASH = (0, (2, 1.6))


class Box:
    """상자. 좌표 cm. '바닥면 중점' base와 바닥면 방향 단위벡터 t로 정한다.
      t: 바닥면을 따라가는 방향, n: t를 반시계로 90° 돌린 방향(윗면 쪽, 항상 위를 향하게)
    수평면 위: Box(w, h, base=(x, y))      빗면 위: Box.on_incline(inc, s, w, h)
    fill: "white"(기본, 수능 관례) / "gray"(같은 그림에서 물체 구별용)
    dashed=True: 이전 위치·가상의 위치(점선 상자)"""
    def __init__(self, w, h, base=(0.0, 0.0), t=(1.0, 0.0), fill="white", dashed=False):
        if fill not in ("white", "gray"):
            raise ValueError("fill은 'white' 또는 'gray'")
        self.w, self.h = float(w), float(h)
        self.base = np.asarray(base, float)
        t = np.asarray(t, float)
        self.t = t / np.linalg.norm(t)
        self.n = np.array([-self.t[1], self.t[0]])
        if self.n[1] < 0:
            self.n = -self.n
        self.fill, self.dashed = fill, dashed

    @classmethod
    def on_incline(cls, inc, s, w, h, **kw):
        """빗면 inc 위, 빗면을 따라 거리 s인 곳에 바닥 중점을 둔 상자 (바닥이 빗면에 정확히 닿음)."""
        b = cls(w, h, base=inc.along(s), t=inc.t, **kw)
        b.n = np.asarray(inc.n, float)
        return b

    def local(self, u, v):
        """바닥 중점 기준 국소좌표 (u: t방향, v: n방향) → 전역 cm 좌표"""
        return self.base + u * self.t + v * self.n

    @property
    def corners(self):
        hw = self.w / 2
        return np.array([self.local(-hw, 0), self.local(hw, 0),
                         self.local(hw, self.h), self.local(-hw, self.h)])

    @property
    def center(self):
        return self.local(0, self.h / 2)

    @property
    def bottom(self):
        return self.base.copy()

    contact = bottom

    def face(self, name):
        """"top"/"bottom"/"up"(t 쪽 옆면)/"down"(반대쪽 옆면)의 중점"""
        hw = self.w / 2
        return {"bottom": self.local(0, 0), "top": self.local(0, self.h),
                "up": self.local(hw, self.h / 2), "down": self.local(-hw, self.h / 2)}[name]

    def draw(self, cv, label=None, label_size=None, obstacle=True, z=3):
        c = self.corners
        fc = cv.s["gray"] if self.fill == "gray" else cv.s["block"]
        if self.dashed:
            fc = "white"
        cv.poly(c, fc=fc, ec=cv.s["block_edge"], z=z)
        if self.dashed:
            cv.ax.patches[-1].set_linestyle(_DASH)
        if label:
            if len(label) == 1 and label.isascii() and label.isalpha():
                cv.name(self.center, label, size=label_size, z=z + 1)
            else:
                cv.text(self.center, label, size=label_size, z=z + 1)
        if obstacle:
            cv.add_obstacle(np.vstack([c, c[:1]]))
        return self


def _box_name_label(self, cv, s, sides=("right", "left", "top", "bottom"), gap=0.1, mode="best", **kw):
    """상자 바깥 이름(A, B …)을 요청으로 등록. 자리는 cv.place_labels()가 그림 전체를 보고 정한다.
    sides: 후보 면(앞일수록 우선) — "right"/"left"(t 방향 기준 up/down 옆면), "top", "bottom".
    gap: 상자 면과 글자 사이(cm). 기출 I-10 기준 0.1 cm 안팎 (글자 중심까지 ≈ 0.2 cm)."""
    d = {"right": self.t if self.t[0] >= 0 else -self.t, "left": -self.t if self.t[0] >= 0 else self.t,
         "top": self.n, "bottom": -self.n}
    roman = len(s) == 1 and s.isascii() and s.isalpha()
    return cv.label(s, near=self.corners, roman=roman, dirs=[d[k] for k in sides], gap=gap, mode=mode, **kw)


Box.name_label = _box_name_label


class BlockOnIncline:
    """(호환용) 빗면 위 상자 + 힘 화살표. 기하는 Box.on_incline에 맡긴다.
    s = 빗면을 따라 잰 물체 중심 위치."""
    def __init__(self, incline, s, w=0.9, h=0.6, fill="white"):
        self.inc, self.s, self.w, self.h = incline, s, w, h
        self.box = Box.on_incline(incline, s, w, h, fill=fill)
        self.center = self.box.center
        self.contact = self.box.contact

    def corners(self):
        return list(self.box.corners)

    def draw(self, cv, center_dot=True, grain=None, label=None):
        self.box.draw(cv, label=label)
        if grain is None:
            grain = cv.style == "color"
        if grain:   # 나뭇결 몇 줄 (컬러 스타일에서만)
            t, n = self.inc.t, self.inc.n
            c0 = self.inc.along(self.s)
            for f in (0.3, 0.55, 0.8):
                a = c0 - t * self.w * 0.45 + n * self.h * f
                cv.line([a, a + t * self.w * 0.9], color=cv.s["block_edge"], lw=0.35, z=3.1)
        if center_dot:
            cv.dot(self.center)

    def force(self, cv, direction, length, label=None, label_pos=None,
              origin="center", label_gap=0.12, **tkw):
        """direction: 'down'(빗면 아래), 'up'(빗면 위), 'normal', 'into', 또는 2D 벡터"""
        t, n = self.inc.t, self.inc.n
        d = {"up": t, "down": -t, "normal": n, "into": -n,
             "gravity": np.array([0, -1.0])}.get(direction, None)
        if d is None:
            d = np.asarray(direction, float); d = d / np.linalg.norm(d)
        p0 = self.center if origin == "center" else self.contact
        p1 = p0 + d * length
        cv.arrow(p0, p1)
        if label:
            if label_pos is None:     # 화살촉 앞쪽 + 약간 위
                label_pos = p1 + d * label_gap + n * 0.18
            cv.text(label_pos, label, **tkw)
        return p0, p1


# ------------------------------------------------------------------
# 자유 물체도 (빗면 위 물체)
# ------------------------------------------------------------------
FBD_LABELS = {
    "gravity":  r"$mg$",
    "normal":   r"$N$",
    "parallel": r"$mg\,\sin\theta$",
    "perp":     r"$mg\,\cos\theta$",
    "friction": r"$f$",
}


def fbd(cv, block, G=1.3, show=("gravity", "normal"), friction=None,
        labels=None, normal_origin="center", friction_origin="center",
        guide_lines=True, mark_theta=False, label_kw=None):
    """빗면 위 물체의 힘을 크기까지 일관되게 그린다.

    G        : 중력 화살표 길이(cm). 다른 힘은 여기서 계산된다.
    show     : "gravity", "normal", "parallel"(mg sinθ, 빗면 아래), "perp"(mg cosθ, 빗면 안쪽),
               "friction" 중 원하는 것.
               - 분력(parallel, perp)은 점선 화살표. 둘 다 그리면 중력 끝과 잇는 점선 보조선 추가.
    friction : None 또는 "static"이면 정지 조건 f = mg sinθ (길이 G sinθ).
               숫자를 주면 그 길이(cm), 음수면 빗면 아래 방향.
    normal_origin / friction_origin : "center"(교과서 관례) 또는 "contact"(접촉면).
    mark_theta : 중력과 mg cosθ 사이의 각 θ 표시.
    labels   : FBD_LABELS 중 바꿀 것만 dict로. 예) {"gravity": "중력", "normal": "수직항력"}
    반환: 각 힘의 (시작점, 끝점) dict
    """
    inc = block.inc
    th = np.deg2rad(inc.th)
    t, n = inc.t, inc.n
    L = dict(FBD_LABELS); L.update(labels or {})
    kw = label_kw or {}
    c = block.center
    out = {}

    def org(which):
        return block.center if which == "center" else block.contact

    def put(key, p0, d, length, ls="-", **extra):
        p1 = p0 + d * length
        cv.arrow(p0, p1, ls=ls)
        if L.get(key):
            cv.label_at(p1, d, L[key], **{**kw, **extra})
        out[key] = (p0, p1)

    g_dir = np.array([0.0, -1.0])
    if "gravity" in show:
        put("gravity", c, g_dir, G)
    if "parallel" in show:
        put("parallel", c, -t, G * np.sin(th), ls="--")
    if "perp" in show:
        put("perp", c, -n, G * np.cos(th), ls="--")
    if guide_lines and "parallel" in show and "perp" in show:
        gt = c + g_dir * G
        cv.line([c - t * G * np.sin(th), gt], lw=0.5, ls=(0, (2, 2)), z=4)
        cv.line([c - n * G * np.cos(th), gt], lw=0.5, ls=(0, (2, 2)), z=4)
    if "normal" in show:
        put("normal", org(normal_origin), n, G * np.cos(th))
    if "friction" in show:
        fl = G * np.sin(th) if friction in (None, "static") else float(friction)
        d = t if fl >= 0 else -t
        put("friction", org(friction_origin), d, abs(fl))
    if mark_theta:
        # 중력(아래)과 -n 사이의 각 = θ
        a_g = -90.0
        a_p = np.rad2deg(np.arctan2(-n[1], -n[0]))
        r = min(0.45, 0.6 * G)
        cv.arc(c, r, min(a_g, a_p), max(a_g, a_p), z=4)
        mid = np.deg2rad(0.5 * (a_g + a_p))
        cv.text(c + (r + 0.17) * np.array([np.cos(mid), np.sin(mid)]), r"$\theta$")
    return out

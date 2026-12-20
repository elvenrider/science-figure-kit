"""글자 배치 엔진 (CONVENTIONS 7-1: 도형 먼저 → 글자는 마지막에 한꺼번에 → 렌더링 후 점검)

쓰는 법
  req = cv.label("A", near=p, roman=True)            # 요청만 등록 (아직 안 그림)
  req = cv.label(r"$v$", near=p, dirs=[(0, 1)])      # 후보 방향 지정
  ...도형을 마저 그림...
  cv.place_labels()                                   # 한꺼번에 배치 (cv.save가 자동으로 부름)
  cv.review()                                         # 점검: 붙음·좁음 목록

후보 자리: near(점 또는 점 묶음)의 '바깥 방향' d 마다, 글자 중심 = 앵커 + d·(gap + 글자 반폭(d)).
  - near가 점이면 앵커는 그 점, dirs 기본 = 16방향.
  - near가 다각형(상자 꼭짓점 등)이면 앵커 = 다각형에서 d 방향으로 가장 먼 점(지지점).
  - anchors=[(점, 방향), ...]으로 직접 줄 수도 있다.
  - spots=[(위치, ha, va), ...]: 고정 후보 자리(각도 라벨처럼 원소가 계산한 자리).
mode
  "best"  : 둘레 빈 거리(room에서 자름)가 가장 큰 후보. 비슷하면 앞 후보 우선.  ← 이름 기본
  "first" : 붙지 않는(clear ≥ min_clear) 첫 후보.                            ← 각도·지시선 라벨
장애물: 배치 순간 그림에 있는 모든 선·도형 외곽(add_obstacle 불필요), 이미 놓인 모든 글자, 캔버스 경계,
        물체 도형(z ≥ 1, 채움 있음) 안쪽.
"""
import numpy as np
from matplotlib.path import Path

DIRS16 = [(np.cos(a), np.sin(a)) for a in np.deg2rad([0, 90, 180, 270, 45, 135, 225, 315,
                                                       22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5])]


# ---------------------------------------------------------------- 잉크 상자
_INK = {}


def _ink_insets(t):
    """글자 t의 조판 상자 대비 실제 잉크의 안쪽 여백 (왼, 아래, 오른, 위) cm. 글자·크기·글꼴별로 한 번만 잰다."""
    import matplotlib.pyplot as plt
    key = (t.get_text(), t.get_fontsize(), tuple(t.get_fontfamily()), t.get_fontname())
    if key in _INK:
        return _INK[key]
    dpi = 600
    fig = plt.figure(figsize=(3, 3), dpi=dpi)
    tt = fig.text(0.5, 0.5, t.get_text(), fontsize=t.get_fontsize(), family=t.get_fontfamily(),
                  ha="center", va="center", color="black")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    lb = tt.get_window_extent(renderer=r)           # 픽셀, 원점 왼쪽 아래
    img = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].min(axis=2)
    H = img.shape[0]
    ys, xs = np.nonzero(img < 200)
    plt.close(fig)
    if not len(xs):
        _INK[key] = (0.0, 0.0, 0.0, 0.0); return _INK[key]
    ix0, ix1 = xs.min(), xs.max() + 1
    iy0, iy1 = H - (ys.max() + 1), H - ys.min()     # 아래 원점으로
    px = 2.54 / dpi
    ins = (max(ix0 - lb.x0, 0) * px, max(iy0 - lb.y0, 0) * px,
           max(lb.x1 - ix1, 0) * px, max(lb.y1 - iy1, 0) * px)
    _INK[key] = ins
    return ins


def ink_bbox(cv, t):
    """글자 t의 실제 잉크 상자 (cm). 조판 상자보다 작다 (특히 위아래)."""
    x0, y0, x1, y1 = cv._bbox(t, pad=0)
    l, b, r, u = _ink_insets(t)
    return (x0 + l, y0 + b, x1 - r, y1 - u)


class LabelReq:
    def __init__(self, s, roman, size, anchors, spots, mode, gap, room, on_place, prio, kw, own=None,
                 narrow_ok=False, halo=False):
        self.narrow_ok = narrow_ok
        self.halo = halo
        self.own_pt = None
        self.own = None if own is None else np.atleast_2d(np.asarray(own, float))
        self.s = rf"$\mathrm{{{s}}}$" if roman else s
        self.size, self.anchors, self.spots = size, anchors, spots
        self.mode, self.gap, self.room = mode, gap, room
        self.on_place, self.prio, self.kw = on_place, prio, kw
        self.text = None
        self.bbox = None
        self.clearance = None

    def get_text(self):
        return self.s


# ---------------------------------------------------------------- 장애물 수집
def _dense(P, step):
    P = np.asarray(P, float)
    if len(P) < 2:
        return P
    out = [P[:1]]
    for a, b in zip(P[:-1], P[1:]):
        if not (np.all(np.isfinite(a)) and np.all(np.isfinite(b))):
            continue
        k = max(1, int(np.linalg.norm(b - a) / step))
        out.append(a + (b - a) * (np.arange(1, k + 1)[:, None] / k))
    return np.vstack(out)


def collect(cv, step=0.04, skip_texts=(), thick_only=False):
    """그림에 있는 선·도형 외곽 점들(보이는 부분만), 물체 다각형(채움, z≥1), 글자 상자들.
    thick_only: 굵은 선(≥ 1 pt)과 물체 외곽만 — 흰 테두리 글자가 피할 것"""
    ax = cv.ax
    inv = ax.transData.inverted()
    full = ax.bbox
    pts, solids, fills = [], [], []
    for l in ax.lines:
        if not l.get_visible():
            continue
        if thick_only and l.get_linewidth() < 1.0 * cv.k:
            continue
        xy = np.ma.filled(np.ma.asarray(l.get_xydata(), float), np.nan)
        xy = xy[np.all(np.isfinite(xy), axis=1)]
        if len(xy):
            q = _dense(xy, step)
            cb = l.get_clip_box()
            if l.get_clip_on() and cb is not None and (cb.width < full.width - 1 or cb.height < full.height - 1):
                (bx0, by0), (bx1, by1) = inv.transform([[cb.x0, cb.y0], [cb.x1, cb.y1]])
                q = q[(q[:, 0] >= bx0 - 1e-9) & (q[:, 0] <= bx1 + 1e-9) & (q[:, 1] >= by0 - 1e-9) & (q[:, 1] <= by1 + 1e-9)]
            pts.append(q)
    for p in ax.patches:
        if not p.get_visible():
            continue
        tr = p.get_transform() + inv
        if thick_only and p.get_zorder() < 1:
            continue
        for poly in p.get_path().to_polygons(tr):
            if len(poly) < 2:
                continue
            closed = np.vstack([poly, poly[:1]])
            pts.append(_dense(closed, step))
            fc = p.get_facecolor()
            if fc[3] > 0 and len(poly) >= 3:
                fills.append(Path(poly))
                if p.get_zorder() >= 1:
                    solids.append(Path(poly))
    if not thick_only:
        pts.append(cv._obst)
    pts = [q for q in pts if len(q)]
    O = np.vstack(pts) if pts else np.zeros((0, 2))
    boxes = [ink_bbox(cv, t) for t in ax.texts if t not in skip_texts and t.get_visible() and t.get_text().strip()]
    cv._fills = fills
    return O, solids, boxes


# ---------------------------------------------------------------- 거리
def _rect_pts_dist(bb, O):
    if not len(O):
        return np.inf, 0
    x0, y0, x1, y1 = bb
    dx = np.maximum(np.maximum(x0 - O[:, 0], 0), O[:, 0] - x1)
    dy = np.maximum(np.maximum(y0 - O[:, 1], 0), O[:, 1] - y1)
    d = np.hypot(dx, dy)
    return float(d.min()), int(np.sum(d == 0))


def _rect_rect(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0); dy = max(b[1] - a[3], a[1] - b[3], 0)
    return float(np.hypot(dx, dy)), (dx == 0 and dy == 0)


def clearance(cv, bb, O, solids, boxes):
    """bb 둘레 빈 거리. 겹치면 음수(겹친 정도)."""
    xl, yl = cv.ax.get_xlim(), cv.ax.get_ylim()
    if bb[0] < xl[0] - 1e-9 or bb[2] > xl[1] + 1e-9 or bb[1] < yl[0] - 1e-9 or bb[3] > yl[1] + 1e-9:
        return -50.0
    c = np.array([(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2])
    for P in solids:
        if P.contains_point(c):
            return -20.0
    d, n_in = _rect_pts_dist(bb, O)
    if n_in:
        return -float(n_in) * 0.01 - 0.001
    for b in boxes:
        dd, ov = _rect_rect(bb, b)
        if ov:
            return -10.0
        d = min(d, dd)
    return d


# ---------------------------------------------------------------- 배치
def _extent(w, h, d):
    """글자 상자(w×h)의 d 방향 반폭(지지 함수)"""
    return 0.5 * (w * abs(d[0]) + h * abs(d[1]))


FAR = 0.25      # 바깥 둘째 고리: 가까운 자리가 모두 막혔을 때만 (점수 감점 FAR_PEN)
FAR_PEN = 0.2


def _candidates(req, w, h):
    """반환: [(위치, ha, va, 감점, 잉크 중심 맞춤 여부)]"""
    out = []
    for p, ha, va in req.spots:
        out.append((np.asarray(p, float), ha, va, 0.0, False))
    for ring, pen in ((0.0, 0.0), (FAR, FAR_PEN)):
        for a, d in req.anchors:
            d = np.asarray(d, float); d = d / np.linalg.norm(d)
            out.append((np.asarray(a, float) + d * (req.gap + ring + _extent(w, h, d)), "center", "center", pen, True))
    return out


def _seg_dist(O, P, closed):
    """점들 O와 폴리라인 P(닫힘 여부) 사이 최단 거리 (각 점마다)"""
    if len(P) == 1:
        return np.hypot(*(O - P[0]).T)
    Q = np.vstack([P, P[:1]]) if closed else P
    best = np.full(len(O), np.inf)
    for a, b in zip(Q[:-1], Q[1:]):
        ab = b - a; L2 = ab @ ab
        t = np.clip(((O - a) @ ab) / L2, 0, 1) if L2 > 0 else np.zeros(len(O))
        best = np.minimum(best, np.hypot(*(O - (a + t[:, None] * ab)).T))
    return best


def _without_own(O, own):
    """대상 자신(own 외곽) 위의 점은 빈 거리 계산에서 뺀다 (글자는 대상에 gap만큼 붙는 게 정상)"""
    if own is None or not len(O):
        return O
    keep = _seg_dist(O, own, closed=len(own) >= 3) > 0.03
    return O[keep]


def place_all(cv):
    pend = sorted(cv._pending, key=lambda r: r.prio)
    cv._pending = []
    for req in pend:
        O, solids, boxes = collect(cv)
        t = cv.text((0, 0), req.s, size=req.size, **req.kw)
        if req.halo:                                 # 흰 테두리: 가는 선(파면 등) 위에 올라가도 읽힘
            import matplotlib.patheffects as pe
            t.set_path_effects([pe.withStroke(linewidth=3.0 * cv.k, foreground="white")])
        t.set_ha("center"); t.set_va("center")
        x0, y0, x1, y1 = ink_bbox(cv, t)
        w, h = x1 - x0, y1 - y0
        off = np.array([(x0 + x1) / 2, (y0 + y1) / 2])      # 잉크 중심 - 글자 기준점 (가운데 정렬)
        best = None
        cands = _candidates(req, w, h)
        O_s = _without_own(O, req.own)
        O_thick = None
        if req.halo:
            O_thick = _without_own(collect(cv, thick_only=True)[0], req.own)
            if req.own_pt is not None and len(O_thick):
                O_thick = O_thick[np.hypot(*(O_thick - req.own_pt).T) > req.gap - 0.005]
        if req.own_pt is not None and len(O_s):                   # 점 대상: 그 점에 그린 원(단자·점)은 뺌
            O_s = O_s[np.hypot(*(O_s - req.own_pt).T) > req.gap - 0.005]
        if req.own is not None and len(req.own) >= 3:            # 대상 안 글자(상자 속 질량 등)는 장애물 아님
            P_own = Path(req.own)
            boxes = [q for q in boxes if not P_own.contains_point(((q[0] + q[2]) / 2, (q[1] + q[3]) / 2))]
        for k, (p, ha, va, pen, centered) in enumerate(cands):
            if centered:
                p = p - off                                  # 잉크 중심이 후보 자리에 오도록
            t.set_position(p); t.set_ha(ha); t.set_va(va)
            bb = ink_bbox(cv, t)
            if req.halo:                             # 가는 선은 가로질러도 됨 → 가로지르는 점이 적은 곳. 굵은 선·물체·글자는 피함
                n_cross = _rect_pts_dist(bb, O_s)[1]
                c = clearance(cv, bb, O_thick, solids, boxes)
                c = min(c, req.room) - 0.004 * n_cross if c > 0 else c
            else:
                c = clearance(cv, bb, O_s, solids, boxes)
            if req.mode == "first":
                if c >= cv.min_clear:
                    best = (c, p, ha, va, bb); break
                score = c - pen
            elif c >= cv.min_clear:
                score = min(c, req.room) - 0.002 * k - pen  # 비슷하면 앞 후보, 먼 고리는 감점
                if not req.narrow_ok and _is_narrow(_blocked(bb, O_s, boxes, 0.2)):
                    score -= 0.12                           # 좁은 틈(양쪽이 막힘)은 피함
            else:
                score = -1.0 + c                            # 붙음·겹침: 빈 후보에 절대 못 이김
            if best is None or score > best[0]:
                best = (score, p, ha, va, bb)
        _, p, ha, va, bb = best
        t.set_position(p); t.set_ha(ha); t.set_va(va)
        t._label_req = req
        t._narrow_ok = req.narrow_ok
        t._halo = req.halo
        req.text, req.bbox = t, ink_bbox(cv, t)
        req.clearance = clearance(cv, req.bbox, O_s, solids, boxes)
        cv._boxes.append(req.bbox)
        if req.on_place:
            req.on_place(req)
    return pend


def _blocked(bb, O, boxes, narrow):
    """bb의 좌·우·아래·위 띠(폭 narrow)에 선·글자가 있는지"""
    x0, y0, x1, y1 = bb
    out = []
    for band in ((x0 - narrow, y0, x0, y1), (x1, y0, x1 + narrow, y1),
                 (x0, y0 - narrow, x1, y0), (x0, y1, x1, y1 + narrow)):
        hit = bool(len(O)) and bool(np.any((O[:, 0] >= band[0]) & (O[:, 0] <= band[2]) &
                                           (O[:, 1] >= band[1]) & (O[:, 1] <= band[3])))
        hit = hit or any(_rect_rect(band, b)[1] for b in boxes)
        out.append(hit)
    return out


def _is_narrow(bl):
    L, R, B, T = bl
    return (L and R) or (B and T) or sum(bl) >= 3


# ---------------------------------------------------------------- 점검
def review(cv, touch=0.04, narrow=0.2):
    """모든 글자 점검. 반환: [{text, kind("붙음"|"겹침"|"좁음"), clearance}]
    - 물체 도형 안의 글자(상자 안 질량 등)는 그 도형을 장애물에서 빼고 본다.
    - 좁음: 글자 상자의 마주 보는 두 면(좌우 또는 위아래)이나 세 면 이상이 narrow(cm) 안에서 선·글자로 막힘.
    - 자동 배치 글자는 붙을 대상 자신(상자 외곽·단자 원)을 빼고 본다."""
    issues = []
    ax = cv.ax
    for t in list(ax.texts):
        if not t.get_visible() or not t.get_text().strip():
            continue
        O, solids, boxes = collect(cv, skip_texts=(t,))
        bb = ink_bbox(cv, t)
        c = np.array([(bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2])
        is_req = getattr(t, "_label_req", None) is not None
        if is_req and any(P.contains_point(c) for P in solids):   # 자동 배치 글자가 물체(z≥1) 안 → 문제
            issues.append(dict(text=t, kind="겹침", clearance=0.0)); continue
        if not is_req and any(P.contains_point(c) for P in cv._fills):
            continue        # 상자 안 질량, 벽 안 '벽' 등 손으로 둔 도형 안 글자는 의도된 것
        req = getattr(t, "_label_req", None)
        if req is not None:                                  # 자동 배치 글자: 배치 때와 같이 대상 자신은 뺌
            O = _without_own(O, req.own)
            if req.own_pt is not None and len(O):
                O = O[np.hypot(*(O - req.own_pt).T) > req.gap - 0.005]
        if getattr(t, "_halo", False):                       # 흰 테두리 글자: 가는 선과의 겹침은 의도
            O = collect(cv, skip_texts=(t,), thick_only=True)[0]
            if req is not None:
                O = _without_own(O, req.own)
                if req.own_pt is not None and len(O):
                    O = O[np.hypot(*(O - req.own_pt).T) > req.gap - 0.005]
        d, n_in = _rect_pts_dist(bb, O)
        ov = any(_rect_rect(bb, b)[1] for b in boxes)
        dmin = min([d] + [_rect_rect(bb, b)[0] for b in boxes])
        if n_in or ov:
            issues.append(dict(text=t, kind="겹침", clearance=0.0)); continue
        if dmin < touch:
            issues.append(dict(text=t, kind="붙음", clearance=dmin)); continue
        if getattr(t, "_narrow_ok", False):                    # 각도·치수 라벨: 선 사이가 정상
            continue
        if _is_narrow(_blocked(bb, O, boxes, narrow)):
            issues.append(dict(text=t, kind="좁음", clearance=dmin))
    return issues

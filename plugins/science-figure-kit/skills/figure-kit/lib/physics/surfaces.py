"""면·지지물 (수능 관례, CONVENTIONS.md 3장)
- 수평면: 실선 + 아래 회색 띠, 이름은 띠 안 오른쪽 (기본, 2026-11-02 결정). band=False면 실선만
- 벽: 회색 사각형 + 안쪽 "벽"
- 천장: 회색 띠 + 아래 실선 + "천장" (빗금 아님)
- 마찰 구간: 빗면 안쪽에 붙은 회색 띠 + 지시선 + "마찰 구간"
- 받침대: 회색 삼각형"""
import numpy as np

LABEL_SIZE = 8


def floor(cv, x0, x1, y=0.0, label="수평면", band=True, depth=0.3):
    """수평면. 기본(선생님 결정 2026-11-02): 실선 + 아래 회색 띠, 이름은 띠 안 오른쪽 (평가원 2027 6월 10번 모양).
    band=False: 실선만, 이름은 오른쪽 끝 아래 (평가원 6월 17번, 9월 9번 모양).
    그 수평면에 마찰 구간(아래 회색 띠)이 있으면 band=False — 두 띠가 섞여 헷갈림 (6월 17번도 실선만)."""
    if band:
        cv.poly([(x0, y), (x1, y), (x1, y - depth), (x0, y - depth)], fc=cv.s["gray"], z=0.5)
    cv.line([(x0, y), (x1, y)], z=1)
    cv.add_obstacle([(x0, y), (x1, y)])
    if label:
        if band:
            cv.text((x1 - 0.06, y - depth / 2), label, ha="right", va="center", size=LABEL_SIZE)
        else:
            cv.text((x1, y - 0.08), label, ha="right", va="top", size=LABEL_SIZE)


def wall(cv, x, y0, y1, side="right", width=0.4, label="벽"):
    """x: 벽 면(물체 쪽 경계). side: 벽 몸체가 x의 오른쪽("right")/왼쪽("left")에 있음."""
    if side not in ("right", "left"):
        raise ValueError("side는 'right' 또는 'left'")
    xa, xb = (x, x + width) if side == "right" else (x - width, x)
    cv.poly([(xa, y0), (xb, y0), (xb, y1), (xa, y1)], fc=cv.s["gray"], z=0.5)
    cv.line([(x, y0), (x, y1)], z=1)
    cv.add_obstacle([(x, y0), (x, y1)])
    if label:
        cv.text((0.5 * (xa + xb), 0.5 * (y0 + y1)), label, size=LABEL_SIZE, rotation=0)


def ceiling_band(cv, x0, x1, y, depth=0.14, label="천장"):
    cv.poly([(x0, y), (x1, y), (x1, y + depth), (x0, y + depth)], fc=cv.s["gray"], z=0.5)
    cv.line([(x0, y), (x1, y)], z=1)
    cv.add_obstacle([(x0, y), (x1, y)])
    if label:
        cv.text((x0, y + depth + 0.06), label, ha="left", va="bottom", size=LABEL_SIZE)


def friction_zone(cv, inc, s0, s1, depth=0.12, label="마찰 구간", label_at=0.6, leader=0.55):
    """빗면 inc에서 s0~s1 구간 안쪽(−n)에 회색 띠. 반환: 띠 꼭짓점 (4, 2)."""
    a, b = inc.along(s0), inc.along(s1)
    poly = np.array([a, b, b - inc.n * depth, a - inc.n * depth])
    cv.poly(poly, fc=cv.s["gray"], z=0.8)
    if label:
        _friction_label(cv, inc, s0 + label_at * (s1 - s0), depth, label, leader)
    return poly


def _friction_label(cv, inc, s, depth, label, leader):
    """지시선 + 라벨 (요청으로 등록, 글자 배치 때 자리 결정).
    1순위: 띠에서 아래로(바닥선 위에서 끝남). 2순위: 빗면 바깥(위)쪽. 지시선은 고른 자리에 맞춰 그린다."""
    ground_y = inc.O[1]
    surf = inc.along(s)
    p = surf - inc.n * depth                                   # 띠 바깥 가장자리
    t = cv.text(p, label, va="top", size=LABEL_SIZE)           # 글자 높이만 잼
    bb = cv._bbox(t, pad=0); t.remove()
    hgt = bb[3] - bb[1]
    room = p[1] - ground_y - hgt - 0.1
    legs = []
    if room >= 0.2:                                            # 아래로
        q = p + np.array([0.0, -min(leader, room)])
        legs.append((p, q, q + np.array([0, -0.05]), "center", "top"))
    q = surf + inc.n * (leader + 0.04)                         # 위(빗면 바깥)로
    legs.append((surf + inc.n * 0.04, q, q + inc.n * 0.05, "center", "bottom"))

    def on_place(req):
        pos = np.asarray(req.text.get_position(), float)
        for p0, p1, lp, ha, va in legs:
            if np.allclose(pos, lp):
                cv.line([p0, p1], lw=0.5, z=1)
                return

    cv.label(label, spots=[(lp, ha, va) for _, _, lp, ha, va in legs], mode="first",
             size=LABEL_SIZE, on_place=on_place, prio=1)


def support(cv, apex, h=0.6, w=0.5):
    """받침대: 꼭짓점 apex에서 아래로 높이 h, 밑변 w인 회색 삼각형. 반환: 꼭짓점 (3, 2)."""
    A = np.asarray(apex, float)
    poly = np.array([A, A + np.array([w / 2, -h]), A + np.array([-w / 2, -h])])
    cv.poly(poly, fc=cv.s["gray_dark"], ec=cv.s["line"], z=2)
    return poly

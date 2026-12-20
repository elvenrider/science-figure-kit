"""주석 원소 (수능 관례, CONVENTIONS.md 4장)
- dim_gap: 치수선. 양끝 화살촉 + 양끝 보조선, 라벨은 선 가운데를 끊고 그 자리에.
- point: 채운 검은 점 + 로마체 이름(p, q, r)."""
import numpy as np


def dim_gap(cv, p0, p1, label, offset=0.35, tick=0.13, pad=0.06, lw=0.5, head=0.12, ext=True):
    """p0, p1(면 위의 두 점) 사이 치수. 치수선은 법선(p0→p1의 왼쪽) 방향으로 offset만큼 띄운다.
    offset < 0이면 반대쪽. 선이 라벨보다 짧으면 끊지 않고 라벨을 선 바깥에 둔다.
    반환: dict(gap=bool, line=[q0, q1], gap_x=(x0, x1) 또는 None)"""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.linalg.norm(p1 - p0)
    d = (p1 - p0) / L
    n = np.array([-d[1], d[0]])
    sgn = 1.0 if offset >= 0 else -1.0
    q0, q1 = p0 + n * offset, p1 + n * offset
    m = 0.5 * (q0 + q1)
    if ext:                                    # 보조선: 면에서 치수선 너머 tick/2까지
        for p, q in ((p0, q0), (p1, q1)):
            cv.line([p + n * sgn * 0.04, q + n * sgn * tick * 0.5], lw=lw, z=3)
    t = cv.text(m, label)
    t._narrow_ok = True                        # 치수선 사이에 끼는 것이 관례
    x0, y0, x1, y1 = cv._bbox(t, pad=0)
    corners = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    hl = np.abs((corners - m) @ d).max()        # 라벨의 d 방향 반폭
    c = cv.s["line"]
    if L > 2 * (hl + pad) + 2 * head:
        a, b = m - d * (hl + pad), m + d * (hl + pad)
        cv.arrow(a, q0, lw=lw, head=head, color=c)
        cv.arrow(b, q1, lw=lw, head=head, color=c)
        cv.add_obstacle([q0, a]); cv.add_obstacle([b, q1])
        return dict(gap=True, line=[q0, q1], gap_x=(min(a[0], b[0]), max(a[0], b[0])))
    # 짧은 선: 끊지 않고 라벨을 바깥(법선 쪽)으로
    cv.arrow(m, q0, lw=lw, head=min(head, L / 3), color=c)
    cv.arrow(m, q1, lw=lw, head=min(head, L / 3), color=c)
    hn = np.abs((corners - m) @ n).max()
    t.set_position(m + n * sgn * (hn + pad + 0.04))
    cv.add_obstacle([q0, q1])
    return dict(gap=False, line=[q0, q1], gap_x=None)


def point(cv, p, name=None, offset=(0.0, -0.2), r=0.045):
    """채운 점 + 로마체 이름. 반환: 이름 Text (이름 없으면 None)"""
    p = np.asarray(p, float)
    cv.dot(p, r=r)
    cv.add_obstacle([p])
    if name:
        return cv.name(p + np.asarray(offset, float), name)
    return None


def angle(cv, O, a0, a1, label=None, r=0.4, gap=0.06, lw=0.6):
    """각 표시: 꼭짓점 O에서 a0→a1(도, 반시계) 호 + 라벨.
    라벨은 요청으로 등록 — 글자 배치 때 이등분선을 따라 호 바깥의 첫 빈자리(선·글자를 피함)에 놓인다.
    반환: 라벨 요청(LabelReq) 또는 None"""
    O = np.asarray(O, float)
    a0, a1 = float(a0), float(a1)
    if a1 < a0:
        a1 += 360
    ph = np.deg2rad(np.linspace(a0, a1, 40))
    cv.line(O + r * np.c_[np.cos(ph), np.sin(ph)], lw=lw, z=4)
    if not label:
        return None
    mid = np.deg2rad(0.5 * (a0 + a1))
    u = np.array([np.cos(mid), np.sin(mid)])
    anchors = [(O + (r + gap + k) * u, u) for k in np.arange(0, 1.2, 0.03)]
    return cv.label(label, anchors=anchors, mode="first", gap=0.0, narrow_ok=True, prio=0)

"""열기관 에너지 흐름 모식도 (산키 도식). 화살표 폭 ∝ 에너지.
Q_in(공급) = Q_out(방출) + W(일, 운동 에너지). 글자 없음(나중에 한글에서 추가)."""
import numpy as np
from matplotlib.patches import Polygon, Circle


def heat_engine(cv, Q_in=20, Q_out=15, center=(0, 0), width_per=0.11, R=1.25,
                in_len=1.4, out_len=1.5, w_len=1.4, turn_r=0.25, head=0.35,
                colors=None, circle_alpha=0.55):
    """width_per: 에너지 1단위당 화살표 폭(cm). 폭 비율이 곧 에너지 비율.
    반환: dict(W=일, widths=...)"""
    W = Q_in - Q_out
    assert W > 0, "공급 에너지가 방출 에너지보다 커야 함"
    s = cv.s
    if colors is None:
        colors = (("#f08a8a", "#e05a5a"), ("#6fb3c8", "#3f8ea8"), "#f2a07b") if cv.style == "color" \
            else (("#bdbdbd", "black"), ("#e2e2e2", "black"), "#d0d0d0")
    (cin, ein), (cout, eout), ccirc = colors
    cx, cy = center
    w_in, w_out, w_w = Q_in * width_per, Q_out * width_per, W * width_per
    x0 = cx - w_in / 2                     # 띠 왼쪽 끝
    xs = x0 + w_out                        # 방출/일 경계
    x1 = x0 + w_in
    hw = head * 0.55                       # 화살촉이 띠보다 양쪽으로 튀어나오는 폭

    # --- 방출(아래) : x0..xs, 위(cy+R*0.3)에서 아래로
    y_top = cy + R * 0.3
    y_bot = cy - R - out_len
    # --- 일(오른쪽) : xs..x1 아래로 내려가다 오른쪽으로 꺾임
    yc_turn = cy - R * 0.15                # 꺾임 시작 높이
    c = np.array([x1 + turn_r, yc_turn])   # 안쪽 반지름 turn_r, 바깥 turn_r + w_w
    a = np.deg2rad(np.linspace(180, 270, 30))
    inner = c + turn_r * np.c_[np.cos(a), np.sin(a)]
    y_hi, y_lo = yc_turn - turn_r, yc_turn - turn_r - w_w
    x_end = cx + R + w_len
    # 방출 + 일을 하나의 외곽선으로 (띠 사이 이음선 없음)
    a_out = np.deg2rad(np.linspace(270, 180, 30))
    outer_arc = c + (turn_r + w_w) * np.c_[np.cos(a_out), np.sin(a_out)]   # 아래점 → 왼쪽점(xs, yc_turn)
    merged = np.vstack([[(x0, y_top), (x1, y_top)], inner,
                        [(x_end - head, y_hi), (x_end - head, y_hi + hw), (x_end, 0.5 * (y_hi + y_lo)),
                         (x_end - head, y_lo - hw), (x_end - head, y_lo)],
                        outer_arc,
                        [(xs, y_bot + head), (xs + hw, y_bot + head), (0.5 * (x0 + xs), y_bot),
                         (x0 - hw, y_bot + head), (x0, y_bot + head)]])
    cv.ax.add_patch(Polygon(merged, closed=True, fc=cout, ec=eout, lw=0.6 * cv.k, zorder=2, joinstyle="round"))
    # --- 공급(위) : 폭 w_in, 위에서 내려와 화살촉이 원 중심 쪽을 향함
    y0 = cy + R + in_len
    y_head = cy + R * 0.55
    in_poly = [(x0, y0), (x1, y0), (x1, y_head + head), (x1 + hw, y_head + head),
               (cx, y_head - head * 0.6), (x0 - hw, y_head + head), (x0, y_head + head)]
    cv.ax.add_patch(Polygon(in_poly, closed=True, fc=cin, ec=ein, lw=0.6 * cv.k, zorder=3, joinstyle="round"))
    # --- 열기관(원), 반투명
    cv.ax.add_patch(Circle((cx, cy), R, fc=ccirc, ec=s["line"], lw=0.7 * cv.k, alpha=circle_alpha, zorder=4))
    cv.ax.add_patch(Circle((cx, cy), R, fc="none", ec=s["line"], lw=0.7 * cv.k, zorder=4.1))
    return dict(W=W, widths=(w_in, w_out, w_w))

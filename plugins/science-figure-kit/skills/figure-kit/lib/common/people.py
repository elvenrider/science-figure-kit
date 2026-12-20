"""대화 장면 부품: 단순화한 학생 상반신(아이콘풍) + 말풍선.
사실적인 일러스트는 목표가 아님 — 시험지용 단순 도형."""
import textwrap
import numpy as np
from matplotlib.patches import Circle, Polygon, FancyBboxPatch


def student(cv, x, y=0.0, s=1.0, hair="short", facing=0, z=5):
    """(x, y) = 상반신 아래 중앙. hair: "short"/"long"/"bob". facing: -1 왼쪽, 0 정면, +1 오른쪽 (얼굴 방향)"""
    c = cv.s["line"]
    skin = "#f6dcc6" if cv.style == "color" else "white"
    hairc = "#3a2a20" if cv.style == "color" else "#555555"
    vest = "#e8d9b0" if cv.style == "color" else "#dddddd"
    shirt = "white"
    lw = 0.6 * cv.k
    # 몸통(조끼) : 둥근 어깨 사다리꼴
    w, h = 1.25 * s, 0.9 * s
    body = [(x - w / 2, y), (x + w / 2, y), (x + w / 2 - 0.08 * s, y + h * 0.75), (x + w * 0.3, y + h),
            (x - w * 0.3, y + h), (x - w / 2 + 0.08 * s, y + h * 0.75)]
    cv.ax.add_patch(Polygon(body, closed=True, fc=vest, ec=c, lw=lw, zorder=z, joinstyle="round"))
    # 셔츠 V + 넥타이
    v = [(x - 0.2 * s, y + h), (x + 0.2 * s, y + h), (x, y + h * 0.45)]
    cv.ax.add_patch(Polygon(v, closed=True, fc=shirt, ec=c, lw=lw, zorder=z + 0.1))
    tie = [(x - 0.05 * s, y + h * 0.95), (x + 0.05 * s, y + h * 0.95), (x + 0.06 * s, y + h * 0.58),
           (x, y + h * 0.5), (x - 0.06 * s, y + h * 0.58)]
    cv.ax.add_patch(Polygon(tie, closed=True, fc="#b03030" if cv.style == "color" else "#777777",
                            ec=c, lw=lw * 0.8, zorder=z + 0.2))
    # 목 + 머리
    cv.ax.add_patch(Polygon([(x - 0.1 * s, y + h * 0.97), (x + 0.1 * s, y + h * 0.97),
                             (x + 0.1 * s, y + h + 0.15 * s), (x - 0.1 * s, y + h + 0.15 * s)],
                            closed=True, fc=skin, ec=c, lw=lw, zorder=z + 0.05))
    hc = np.array([x + 0.05 * s * facing, y + h + 0.5 * s]); hr = 0.38 * s
    if hair == "long":   # 뒤로 내려오는 머리: 몸통 뒤에 그려 어깨까지만 보이게
        th2 = np.linspace(0, np.pi, 30)
        back = np.c_[hc[0] + hr * 1.12 * np.cos(th2), hc[1] + 0.05 * s + hr * 1.12 * np.sin(th2)]
        back = np.vstack([back, [(hc[0] - hr * 1.12, y + h * 0.85), (hc[0] + hr * 1.12, y + h * 0.85)]])
        cv.ax.add_patch(Polygon(back, closed=True, fc=hairc, ec=c, lw=lw, zorder=z - 0.1, joinstyle="round"))
    cv.ax.add_patch(Circle(hc, hr, fc=skin, ec=c, lw=lw, zorder=z + 0.4))
    # 앞머리
    th = np.linspace(0, np.pi, 40)
    if hair == "short":
        cap = np.c_[hc[0] + hr * 1.03 * np.cos(th), hc[1] + hr * 1.03 * np.sin(th) * 1.0]
        cap = np.vstack([cap, [hc + np.array([-hr * 1.03, -0.05 * s])], [hc + np.array([-0.1 * s, 0.12 * s])],
                         [hc + np.array([hr * 1.03, -0.02 * s])]])
    else:
        cap = np.c_[hc[0] + hr * 1.06 * np.cos(th), hc[1] + hr * 1.06 * np.sin(th)]
        cap = np.vstack([cap, [hc + np.array([-hr * 1.06, -0.25 * s])], [hc + np.array([-hr * 0.8, 0.02 * s])],
                         [hc + np.array([hr * 0.2, 0.18 * s])], [hc + np.array([hr * 0.85, 0.0])],
                         [hc + np.array([hr * 1.06, -0.25 * s])]])
    cv.ax.add_patch(Polygon(cap, closed=True, fc=hairc, ec=c, lw=lw, zorder=z + 0.5, joinstyle="round"))
    # 눈·입 (얼굴 방향으로 조금 이동)
    f = 0.08 * s * facing
    for dx in (-0.13, 0.13):
        cv.ax.add_patch(Circle(hc + np.array([dx * s + f, -0.02 * s]), 0.028 * s, fc=c, ec="none", zorder=z + 0.6))
    a = np.linspace(np.deg2rad(200), np.deg2rad(340), 20)
    cv.ax.plot(hc[0] + f + 0.11 * s * np.cos(a), hc[1] - 0.12 * s + 0.06 * s * np.sin(a),
               color=c, lw=lw, zorder=z + 0.6)
    return hc, hr


def bubble(cv, box_center, text, tail_to, width_chars=11, size=7.5, pad=0.12, z=10):
    """말풍선: 둥근 사각형 + 꼬리(tail_to 쪽). 글자는 width_chars 글자마다 줄바꿈."""
    lines = []
    for para in text.split("\n"):
        lines += textwrap.wrap(para, width_chars, break_long_words=True) or [""]
    s = "\n".join(lines)
    t = cv.ax.text(*box_center, s, ha="center", va="center", fontsize=size * cv.k, zorder=z + 0.2,
                   linespacing=1.35, color=cv.s["text"])
    x0, y0, x1, y1 = cv._bbox(t, pad=pad)
    box = FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.02,rounding_size=0.15",
                         fc="white", ec=cv.s["line"], lw=0.7 * cv.k, zorder=z)
    cv.ax.add_patch(box)
    # 꼬리: 상자 아래 변에서 tail_to로
    tt = np.asarray(tail_to, float)
    bx = np.clip(tt[0], x0 + 0.25, x1 - 0.25)
    base = [(bx - 0.12, y0 + 0.005), (bx + 0.12, y0 + 0.005)]
    cv.ax.add_patch(Polygon([base[0], tt, base[1]], closed=True, fc="white", ec=cv.s["line"],
                            lw=0.7 * cv.k, zorder=z - 0.01))
    cv.line([base[0], base[1]], color="white", lw=1.4, z=z + 0.01)   # 꼬리와 상자 이음 지우기
    return (x0, y0, x1, y1)

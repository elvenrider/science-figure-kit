"""
출제 그림 공통 모듈
- 단위: 모든 좌표는 cm (인쇄 크기 그대로). 그림 폭 = width_cm.
- 스타일: "mono"(시험지 흑백, 기본) / "color"
- 한글 폰트: 묶음 글꼴(fonts/, FIGLIB_FONTS) → 시스템(Noto CJK → 맑은 고딕 → AppleGothic → 나눔). 없으면 경고
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon, FancyArrowPatch, Circle

# ---------- 폰트 ----------
# 1순위: 묶음 글꼴 — FIGLIB_FONTS 환경 변수 폴더, 없으면 이 파일 옆 fonts/ (배포 zip은 OFL 글꼴 Noto Sans/Serif KR 동봉)
# 2순위: 시스템 글꼴. 한글 글꼴을 하나도 못 찾으면 경고(DejaVu는 한글이 네모로 깨짐).
import os as _os
import warnings as _warnings

SANS_CANDIDATES = ("Noto Sans KR", "Noto Sans CJK JP", "Noto Sans CJK KR", "Malgun Gothic", "AppleGothic", "NanumGothic")
SERIF_CANDIDATES = ("Noto Serif KR", "Noto Serif CJK KR", "Noto Serif CJK JP", "Batang", "AppleMyungjo", "NanumMyeongjo")


def _fonts_dir():
    return _os.environ.get("FIGLIB_FONTS") or _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "fonts")


def _register_fonts():
    d = _fonts_dir()
    if _os.path.isdir(d):
        for f in sorted(_os.listdir(d)):
            if f.lower().endswith((".otf", ".ttf", ".ttc")):
                fm.fontManager.addfont(_os.path.join(d, f))
    for f in fm.findSystemFonts():
        if "NotoSansCJK-Regular" in f or "NotoSerifCJK-Regular" in f:
            fm.fontManager.addfont(f)


def _available():
    return {f.name for f in fm.fontManager.ttflist}


def _choose(candidates, names):
    """candidates 중 names에 있는 첫 이름. 없으면 None"""
    for n in candidates:
        if n in names:
            return n
    return None


def _pick_font():
    n = _choose(SANS_CANDIDATES, _available())
    if n is None:
        _warnings.warn("한글 고딕 글꼴을 찾지 못해 DejaVu Sans를 씁니다 — 그림의 한글이 깨집니다. "
                       "common/fonts/에 Noto Sans KR을 넣거나 FIGLIB_FONTS로 글꼴 폴더를 지정하세요.", UserWarning)
        return "DejaVu Sans"
    return n


def _pick_serif():
    """(가)(나) 패널 라벨용 명조. 없으면 matplotlib 기본 serif."""
    return _choose(SERIF_CANDIDATES, _available()) or "serif"


_register_fonts()
FONT = _pick_font()
SERIF = _pick_serif()


def deg(x):
    """각도 라벨 문자열. '°'를 그대로 쓰면 cm 수식 글꼴에서 깨지므로 ^\\circ 사용,
    ^\\circ 앞 간격이 벌어지므로 \\! 로 붙인다 (수능: 30°)."""
    return rf"${x}\!^\circ$"
plt.rcParams.update({
    "font.family": FONT,
    "mathtext.fontset": "cm",      # 수식은 교과서풍 Computer Modern
    "axes.unicode_minus": False,
})

PT = 1 / 72 * 2.54   # 1 pt = 0.03528 cm

STYLES = {
    "mono": dict(gray="#c8c8c8", gray_dark="#a8a8a8",
                 line="black", force="black", fill="#e6e6e6", surface="black",
                 block="white", block_edge="black", text="black",
                 ball="white", ball_edge="black", ball_hi=None, vel="black",
                 path="black", ground="#d9d9d9", tension="black", aux="black",
                 string="black", proton="#8c8c8c", neutron="white", nucleon_edge="black",
                 flash="white", flash_edge="black", photon="black", positron="black",
                 sun="#e0e0e0", sun_core="#bdbdbd", nucleus="#c8c8c8"),
    "color": dict(gray="#c8c8c8", gray_dark="#a8a8a8",
                  line="#1a1a1a", force="#e02020", fill="#d6eef5", surface="#3a8fd0",
                  block="#d9a066", block_edge="#6b4423", text="black",
                  ball="#e8a8a8", ball_edge="#b06060", ball_hi="#f8e0e0", vel="#1f6fd0",
                  path="#333333", ground="#c8c8c8", tension="#1f6fd0", aux="#b03cc0",
                  string="#d9a030", proton="#d64545", neutron="#eeeeee", nucleon_edge="#555555",
                  flash="#ffe14d", flash_edge="#e0a000", photon="#e03030", positron="#9b3cc0",
                  sun="#f7b733", sun_core="#e8531f", nucleus="#e07a5f"),
}

# 인쇄 기준 기본 치수
BASE = dict(lw=0.8, lw_force=1.1, fontsize=9, head=0.18)   # pt, pt, pt, cm


class Canvas:
    """cm 좌표계 캔버스. xlim/ylim은 cm, 그림 크기 = 범위 그대로."""
    def __init__(self, xlim, ylim, style="mono", scale=1.0):
        self.s = STYLES[style]
        self.style = style
        self.k = scale                       # 선·글자 배율
        w, h = xlim[1] - xlim[0], ylim[1] - ylim[0]
        self.fig = plt.figure(figsize=(w / 2.54, h / 2.54))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(*xlim); self.ax.set_ylim(*ylim)
        self.ax.set_aspect("equal"); self.ax.axis("off")
        self._boxes = []          # 이미 놓인 라벨 영역 (x0, y0, x1, y1)
        self._obst = np.zeros((0, 2))   # 피해야 할 점들 (궤적, 화살표 등)
        self._pending = []              # 나중에 한꺼번에 놓을 글자 요청 (labels.py)
        self.min_clear = 0.05           # "first" 모드에서 붙지 않았다고 보는 최소 간격(cm) (점검의 붙음 기준 0.04보다 큼)
        self.issues = []                # 마지막 점검 결과

    # --- 기본 요소 ---
    def line(self, pts, color=None, lw=None, ls="-", z=2):
        pts = np.asarray(pts)
        self.ax.plot(pts[:, 0], pts[:, 1], color=color or self.s["line"],
                     lw=(lw or BASE["lw"]) * self.k, ls=ls, zorder=z,
                     solid_capstyle="round", solid_joinstyle="round")

    def poly(self, pts, fc, ec=None, lw=None, z=1):
        self.ax.add_patch(Polygon(np.asarray(pts), closed=True, fc=fc,
                                  ec=ec or "none", lw=(lw or BASE["lw"]) * self.k,
                                  zorder=z, joinstyle="round"))

    def dot(self, p, r=0.06, color=None, z=6):
        self.ax.add_patch(Circle(p, r * self.k, fc=color or self.s["line"], ec="none", zorder=z))

    def arrow(self, p0, p1, color=None, lw=None, head=None, z=5, ls="-"):
        """p0 → p1 화살표. 머리 크기는 cm 단위. ls="--"면 점선 화살표(분력 등)."""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        hl = (head or BASE["head"]) * self.k
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        n = np.array([-d[1], d[0]])
        base = p1 - d * hl
        c = color or self.s["force"]
        if ls == "-":
            self.line([p0, base + d * hl * 0.3], color=c, lw=lw or BASE["lw_force"], z=z)
        else:
            self.ax.plot([p0[0], base[0]], [p0[1], base[1]], color=c,
                         lw=(lw or BASE["lw"]) * self.k, ls=(0, (3, 2)), zorder=z,
                         dash_capstyle="butt")
        self.poly([p1, base + n * hl * 0.38, base - n * hl * 0.38], fc=c, z=z + 0.1)

    def text(self, p, s, ha="center", va="center", size=None, z=10, **kw):
        return self.ax.text(*p, s, ha=ha, va=va, fontsize=(size or BASE["fontsize"]) * self.k,
                            color=self.s["text"], zorder=z, **kw)

    def name(self, p, s, ha="center", va="center", size=None, z=10, **kw):
        """물체·점 이름(A, B, p, q): 세리프 로마체 (수능 관례)."""
        return self.text(p, rf"$\mathrm{{{s}}}$", ha=ha, va=va, size=size, z=z, **kw)

    def panel(self, p, s, size=None, z=10):
        """(가), (나) 패널 라벨: 명조."""
        return self.ax.text(*p, s, ha="center", va="center", fontsize=(size or BASE["fontsize"]) * self.k,
                            color=self.s["text"], zorder=z, family=SERIF)

    # ---------- 라벨 충돌 회피 ----------
    def add_obstacle(self, pts, step=0.05):
        """선분 목록/폴리라인을 피해야 할 점들로 등록"""
        pts = np.asarray(pts, float)
        dense = [pts[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            k = max(1, int(np.linalg.norm(b - a) / step))
            dense += [a + (b - a) * i / k for i in range(1, k + 1)]
        self._obst = np.vstack([self._obst, np.array(dense)])

    def _bbox(self, t, pad=0.03):
        r = self.fig.canvas.get_renderer()
        bb = t.get_window_extent(renderer=r).transformed(self.ax.transData.inverted())
        return (bb.x0 - pad, bb.y0 - pad, bb.x1 + pad, bb.y1 + pad)

    def text_avoid(self, candidates, s, size=None, **kw):
        """candidates: [(pos, ha, va), ...] 앞에서부터 시도, 다른 라벨·장애물과 안 겹치는 첫 자리에 놓음.
        모두 겹치면 겹침이 가장 적은 자리."""
        best, best_cost = None, None
        for pos, ha, va in candidates:
            t = self.ax.text(*pos, s, ha=ha, va=va, fontsize=(size or BASE["fontsize"]) * self.k,
                             color=self.s["text"], zorder=10, **kw)
            x0, y0, x1, y1 = self._bbox(t)
            O = self._obst
            hit = int(np.sum((O[:, 0] > x0) & (O[:, 0] < x1) & (O[:, 1] > y0) & (O[:, 1] < y1))) if len(O) else 0
            hit += sum(10 for b in self._boxes if not (x1 < b[0] or b[2] < x0 or y1 < b[1] or b[3] < y0))
            if hit == 0:
                if best is not None:
                    best[0].remove()
                self._boxes.append((x0, y0, x1, y1))
                return t
            if best_cost is None or hit < best_cost:
                if best is not None:
                    best[0].remove()
                best, best_cost = (t, (x0, y0, x1, y1)), hit
            else:
                t.remove()
        self._boxes.append(best[1])
        return best[0]

    def label_at(self, tip, d, s, gap=0.14, **kw):
        """화살촉 tip 앞(방향 d)에 라벨. 방향에 따라 정렬을 자동으로 맞춤."""
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        ha = "left" if d[0] > 0.35 else ("right" if d[0] < -0.35 else "center")
        va = "bottom" if d[1] > 0.35 else ("top" if d[1] < -0.35 else "center")
        kw.setdefault("ha", ha); kw.setdefault("va", va)
        self.text(np.asarray(tip) + d * gap, s, **kw)

    def arc(self, center, r, a0_deg, a1_deg, lw=0.6, **kw):
        ph = np.deg2rad(np.linspace(a0_deg, a1_deg, 40))
        self.line(np.asarray(center) + r * np.c_[np.cos(ph), np.sin(ph)], lw=lw, **kw)

    # ---------- 글자 배치: 요청 → 일괄 배치 → 점검 (CONVENTIONS 7-1) ----------
    def label(self, s, near=None, roman=False, dirs=None, anchors=None, spots=None, mode="best",
              gap=0.1, room=0.25, size=None, on_place=None, prio=None, own=None, narrow_ok=False, halo=False, **kw):
        """글자 요청만 등록한다. 실제 자리는 place_labels()(save가 자동 호출)에서 그림 전체를 보고 정한다.
        near: 점 (x, y) 또는 다각형 꼭짓점 배열(상자 등) — 글자가 붙을 대상.
        dirs: near에서 바깥으로 나가는 후보 방향들(앞일수록 우선). 기본 16방향.
        anchors: [(앵커점, 방향), ...] 직접 지정.  spots: [(위치, ha, va), ...] 고정 후보.
        mode: "best"(둘레가 room(cm)만큼 비면 충분 — 그중 앞 후보, 모두 좁으면 가장 넓은 곳) /
              "first"(붙지 않는 첫 후보). gap: 대상과 글자 사이 간격(cm).
        prio: 작을수록 먼저 놓임(기본: 후보 수가 적을수록 먼저).
        halo: 글자 뒤 흰 테두리 — 파면처럼 촘촘한 가는 선 위에 놓을 때(선을 가장 적게 가로지르는 자리).
        narrow_ok: 두 선 사이에 들어가는 게 정상인 글자(각도 등) — 점검의 '좁음'에서 뺀다.
        own: 글자가 붙는 대상의 외곽(다각형·폴리라인) — 빈 거리 계산에서 뺀다. 기본: near가 다각형이면 near.
        반환: LabelReq (.text, .bbox)"""
        from labels import LabelReq, DIRS16
        anc = list(anchors or [])
        if near is not None:
            P = np.atleast_2d(np.asarray(near, float))
            for d in (dirs if dirs is not None else DIRS16):
                d = np.asarray(d, float); d = d / np.linalg.norm(d)
                a = P[np.argmax(P @ d)] if len(P) > 1 else P[0]
                if len(P) > 1:      # 다각형: d 방향 지지점들 가운데
                    proj = P @ d
                    sel = P[proj >= proj.max() - 1e-9]
                    a = sel.mean(axis=0)
                anc.append((a, d))
        spots = list(spots or [])
        if prio is None:
            prio = len(anc) + len(spots)
        if own is None and near is not None and np.atleast_2d(np.asarray(near, float)).shape[0] > 1:
            own = near
        req = LabelReq(s, roman, size, anc, spots, mode, gap, room, on_place, prio, kw, own=own,
                       narrow_ok=narrow_ok, halo=halo)
        if near is not None and np.atleast_2d(np.asarray(near, float)).shape[0] == 1:
            req.own_pt = np.asarray(near, float).ravel()          # 점 대상: 간격 안쪽의 점 자신은 장애물 아님
        self._pending.append(req)
        return req

    def place_labels(self):
        from labels import place_all
        return place_all(self)

    def review(self, **kw):
        """글자 점검: [{text, kind: "겹침"|"붙음"|"좁음", clearance}]"""
        from labels import review
        self.issues = review(self, **kw)
        return self.issues

    def save(self, fname, dpi=600, review_png=None, quiet=False):
        """남은 글자 요청을 배치하고 저장. 점검 결과는 self.issues (문제 있으면 출력).
        review_png: 문제 글자를 빨간 상자로 표시한 확인용 그림 경로."""
        self.place_labels()
        issues = self.review()
        if issues and not quiet:
            print(f"[글자 점검] {fname}: " + ", ".join(f"{i['kind']} {i['text'].get_text()!r}" for i in issues))
        if review_png:
            from matplotlib.patches import Rectangle
            marks = []
            for i in issues:
                x0, y0, x1, y1 = self._bbox(i["text"], pad=0.03)
                r = Rectangle((x0, y0), x1 - x0, y1 - y0, fc="none", ec="red", lw=0.8, zorder=50)
                self.ax.add_patch(r); marks.append(r)
            self.fig.savefig(review_png, dpi=200, facecolor="white")
            for r in marks:
                r.remove()
        self.fig.savefig(fname, dpi=dpi, facecolor="white")
        plt.close(self.fig)
        _trim(fname, dpi)


def _trim(fname, dpi, margin_cm=0.08):
    """흰 여백을 잘라낸다 (픽셀 단위로 자르므로 축척은 그대로)."""
    from PIL import Image, ImageChops
    im = Image.open(fname).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    box = ImageChops.difference(im, bg).getbbox()
    if not box:
        return
    m = int(margin_cm / 2.54 * dpi)
    box = (max(box[0] - m, 0), max(box[1] - m, 0),
           min(box[2] + m, im.size[0]), min(box[3] + m, im.size[1]))
    im.crop(box).save(fname, dpi=(dpi, dpi))


def unit(deg):
    a = np.deg2rad(deg)
    return np.array([np.cos(a), np.sin(a)])

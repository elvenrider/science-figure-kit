"""용수철
근거(확인): 평가원 2027 6월 물리학I 10번(연직, 실 연결), 17번(수평, 양끝 회색 판), 9월 8번(연직, 물체 사이).
교육청 2026 7월 5·18번, 10월 19번도 같은 모양.
모양: 축을 따라 감긴 나선을 약간 기울여 본 고리 모양(겹친 타원). 양끝에 축 방향 짧은 직선(lead).
압축·늘어남은 '같은 감은 수 n'을 짧게/길게 그려 표현한다 → 같은 용수철을 두 그림에서 비교할 때 n을 같게 둘 것.
plates=True: 양끝 회색 판(I-17 압축 용수철 P, Q처럼 물체 사이에 끼운 것).

사용 예
  spring(cv, B.face("bottom"), C.face("top"))                    # 연직, 물체 사이
  spring(cv, A.face("up"), B.face("down"), lead=0.0, plates=True) # 수평, 압축, 양끝 판
  spring(cv, B.face("bottom"), C.face("top"), label="S")   # 이름: 그림 전체에서 가장 넓게 빈 코일 옆자리에 자동 배치
  (이름은 cv.place_labels()/cv.save 때 배치되므로 그리는 순서와 무관. label_side=+1/-1로 쪽 고정 가능)
상자 이름을 상자 밖에 둘 때(기출 I-10의 A, B, C)는 옆면에서 글자 중심까지 약 0.2 cm 띄운다(면+0.12는 붙어 보임).
반환: dict(coil=(a, b) 코일 시작·끝, axis=단위벡터, mid=코일 가운데, label=이름 요청 또는 None)"""
import numpy as np


def spring(cv, P0, P1, n=10, r=0.15, lead=0.18, tilt=0.38, plates=False,
           plate_len=None, plate_w=0.07, lw=0.6, z=4, label=None, label_side="auto", label_gap=0.12, label_room=0.25):
    """P0 → P1 사이 용수철. n: 감은 수, r: 코일 반지름(cm, 축에 수직 반폭),
    lead: 양끝 직선 길이(cm), tilt: 고리의 축 방향 납작함(0이면 지그재그 사인선, 클수록 둥근 고리)."""
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    L = np.linalg.norm(P1 - P0)
    d = (P1 - P0) / L
    nrm = np.array([-d[1], d[0]])
    pw = plate_w if plates else 0.0
    coil_len = L - 2 * lead - 2 * pw
    if coil_len <= 2 * r * tilt:
        raise ValueError("P0-P1 거리가 너무 짧음 (lead·판 두께를 줄이거나 n·r을 줄일 것)")
    a = P0 + d * (lead + pw)
    b = P1 - d * (lead + pw)
    # 나선 투영: 축 위치 s = span·t + r·tilt·(1 + sin φ), 축에 수직 위치 v = r·cos φ
    # φ: −90° → 360°·n + 90° (양끝 v = 0, 즉 축 위에서 시작·끝)
    # s(0) = 0, s(1) = span + 2r·tilt = coil_len, 그리고 0 ≤ s ≤ coil_len (코일이 a–b 밖으로 안 나감)
    m = 60 * n + 31
    t = np.linspace(0, 1, m)
    ph = -np.pi / 2 + (2 * np.pi * n + np.pi) * t
    span = coil_len - 2 * r * tilt
    s = span * t + r * tilt * (1 + np.sin(ph))
    v = r * np.cos(ph)
    pts = a[None, :] + s[:, None] * d[None, :] + v[:, None] * nrm[None, :]
    c = cv.s["line"]
    cv.ax.plot(pts[:, 0], pts[:, 1], color=c, lw=lw * cv.k, zorder=z,
               solid_joinstyle="round", solid_capstyle="round")
    # lead
    if lead > 0:
        cv.line([P0 + d * pw, a], lw=lw, z=z)
        cv.line([b, P1 - d * pw], lw=lw, z=z)
    if plates:
        pl = plate_len if plate_len is not None else 2.3 * r
        for q0 in (P0, P1 - d * pw):
            q1 = q0 + d * pw
            cv.poly([q0 - nrm * pl / 2, q1 - nrm * pl / 2, q1 + nrm * pl / 2, q0 + nrm * pl / 2],
                    fc=cv.s["gray_dark"], ec="none", z=z + 0.1)
    box = np.array([a - nrm * r, b - nrm * r, b + nrm * r, a + nrm * r, a - nrm * r])
    cv.add_obstacle(box)
    cv.add_obstacle([P0, P1])
    req = None
    if label:
        # 이름(로마체)은 요청으로 등록 → 글자 배치 때 그림 전체를 보고 코일 옆의 가장 넓게 빈 자리 (CONVENTIONS 7-1)
        sides = (+1.0, -1.0) if label_side == "auto" else ((1.0,) if label_side >= 0 else (-1.0,))
        anchors = []
        for sg in sides:
            for f in (0.0, 0.15, -0.15, 0.3, -0.3):
                anchors.append((0.5 * (a + b) + d * f * coil_len + nrm * sg * r, nrm * sg))
        req = cv.label(label, anchors=anchors, roman=True, gap=label_gap, room=label_room, own=box[:4])
    return dict(coil=(a, b), axis=d, mid=0.5 * (a + b), label=req)


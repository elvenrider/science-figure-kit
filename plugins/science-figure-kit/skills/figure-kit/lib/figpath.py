"""저장소 경로 설정.

    import sys; sys.path.insert(0, "<저장소>/lib")
    import figpath; figpath.use("physics")      # common/ + physics/
    from core import Canvas                      # import 이름은 개편 전과 같음

과목 폴더: physics(물리), chemistry(화학), biology(생명과학), earth(지구과학).
use()에 과목을 주지 않으면 common/만 쓴다.
"""
import os
import sys

LIB = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = ("physics", "chemistry", "biology", "earth")


def use(*subjects):
    """common/과 고른 과목 폴더를 sys.path 앞에 넣는다. 반환: 넣은 경로 목록."""
    for s in subjects:
        if s not in SUBJECTS:
            raise ValueError(f"모르는 과목 '{s}' (가능: {', '.join(SUBJECTS)})")
        if not os.path.isdir(os.path.join(LIB, s)):
            raise ValueError(f"과목 폴더가 아직 없음: lib/{s}/")
    paths = [os.path.join(LIB, "common")] + [os.path.join(LIB, s) for s in subjects]
    for p in reversed(paths):
        if p in sys.path:
            sys.path.remove(p)
        sys.path.insert(0, p)
    return paths

"""examples/<과목>/의 모든 그림을 기본값으로 렌더링해 out/<과목>/에 저장. 예외가 하나라도 나면 종료 코드 1."""
import os, sys, importlib, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
fails = 0; n = 0
for subject in sorted(os.listdir(HERE)):
    sdir = os.path.join(HERE, subject)
    if not os.path.isdir(sdir) or subject.startswith((".", "_")) or subject == "out":
        continue
    out = os.path.join(HERE, "out", subject); os.makedirs(out, exist_ok=True)
    sys.path.insert(0, sdir)
    sys.modules.pop("_path", None)      # 과목마다 자기 _path(figpath.use)를 다시 읽게
    for f in sorted(os.listdir(sdir)):
        if not f.endswith(".py") or f.startswith("_"):
            continue
        name = f[:-3]; n += 1
        try:
            importlib.import_module(name).draw(fname=os.path.join(out, name + ".png"))
            print("ok  ", f"{subject}/{name}")
        except Exception:
            fails += 1; print("FAIL", f"{subject}/{name}"); traceback.print_exc()
    sys.path.remove(sdir)
print(f"{n - fails}/{n} rendered")
sys.exit(1 if fails else 0)

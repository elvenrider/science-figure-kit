# 원소 목록 (lib/)

## 구조 (2026-12-20 개편)
- `lib/common/` — 모든 과목 공통: `core`(캔버스·화살표·글꼴), `labels`(글자 배치), `annot`(치수·점·각), `graph2d`(그래프), `people`(학생 대화)
- `lib/physics/` — 물리 원소. `lib/biology/`(염색체)·`lib/earth/`(지질 단면 무늬)는 2026-12-20 시작. `lib/chemistry/`는 기출 근거로 관례를 정한 뒤 만든다.
- 경로 설정: `sys.path`에 `lib`를 넣고 `import figpath; figpath.use("physics")`. import 이름은 그대로(`from core import Canvas`).
- 한글 글꼴: `common/fonts/`(또는 환경 변수 `FIGLIB_FONTS` 폴더)의 글꼴을 먼저 쓰고, 없으면 시스템 글꼴. 한글 글꼴이 하나도 없으면 경고한다. 배포 zip에는 Noto Sans/Serif KR(OFL)을 넣는다.
- 모듈 이름은 저장소 전체에서 유일해야 하고, `common/`은 과목 원소를 import하지 않는다(`tests/test_structure.py`).

다른 대화에서 그림을 그릴 때 먼저 이 목록을 보고, 필요한 원소만 코드를 연다.
공통: 좌표 단위 cm, 기본 스타일 `"mono"`(수능 관례), 저장은 `cv.save(파일, dpi=600)`.
표기 기준은 저장소의 `CONVENTIONS.md` (수능·평가원 관례 최우선).

## 글자 배치 (CONVENTIONS 7-1: 도형 먼저 → 글자는 마지막에 한꺼번에 → 점검)
- `cv.label(s, near=점|다각형, dirs=[...], roman=True, gap=0.1)` — 요청만 등록. 자리는 `cv.place_labels()`가
  그림 전체(모든 선·도형·글자, 캔버스 경계)를 보고 정한다. `cv.save`가 자동으로 부르므로 그리는 순서와 무관.
  - mode `"best"`(기본): 둘레가 room(0.25 cm)만큼 비면 충분 → 그중 앞 후보. 좁은 틈(양쪽이 막힘)은 피함.
  - mode `"first"`: 붙지 않는 첫 후보 (각도·지시선 라벨). `spots=[(위치, ha, va)]`, `anchors=[(점, 방향)]`도 가능.
  - `halo=True`: 흰 테두리 — 파면·격자처럼 촘촘한 가는 선 위 (굵은 선·물체·글자는 계속 피함).
  - `narrow_ok=True`: 두 선 사이가 정상인 글자(각도). `on_place=콜백`: 자리 정해진 뒤 호·지시선 그리기.
- `Box.name_label(cv, "A", sides=("right","left"))` — 상자 바깥 이름(면에서 0.1 cm).
- `cv.review()` / `cv.save(..., review_png=경로)` — 점검: "겹침"·"붙음"(< 0.04 cm)·"좁음"(마주 보는 두 면이 0.2 cm 안에서 막힘).
  save가 문제를 출력한다. 보내기 전에 0건이 되게 하거나, 남은 것은 이유를 확인한다.
- 관례상 자리가 고정된 글자(수평면, 벽, 치수선 가운데, 눈금값, 상자 안 질량)는 `cv.text`/`cv.name`으로 바로 둔다.

## common/core.py — 캔버스
- `Canvas(xlim, ylim, style="mono", scale=1.0)` — 그림 크기 = 범위(cm) 그대로
- `cv.line(pts)`, `cv.poly(pts, fc)`, `cv.dot(p)`, `cv.arrow(p0, p1, ls="-"|"--")`, `cv.arc(c, r, a0, a1)`
- `cv.text(p, s)` — 수식은 `r"$...$"`. 한글은 고딕
- `cv.name(p, "A")` — 물체·점 이름(로마체)
- `cv.panel(p, "(가)")` — 패널 라벨(명조)
- `cv.label_at(tip, d, s)`, `cv.text_avoid([(pos, ha, va), ...], s)`, `cv.add_obstacle(pts)` — 라벨 충돌 회피
- `deg(30)` → `"$30\!^\circ$"` (°를 직접 쓰지 말 것), `unit(각도)` → 단위벡터
- 색 토큰: `cv.s["gray"]`(구별용 회색), `cv.s["gray_dark"]`

## physics/parts2d.py — 빗면·상자
- `Incline(theta, length, origin, direction=+1|-1)` — `.along(s, h)`, `.t`, `.n`. `draw(cv, angle_label=deg(30))` → 선 하나, 채움 없음, 각도 라벨 자동 배치
- `Box(w, h, base=(x, y), fill="white"|"gray", dashed=False)` — 수평면 위 상자
- `Box.on_incline(inc, s, w, h, fill=..., dashed=...)` — 빗면 위 상자
  - `.center`, `.bottom`(=`.contact`), `.corners`, `.face("top"|"bottom"|"up"|"down")`, `.draw(cv, label="A"|r"$2m$")`
- `BlockOnIncline(inc, s, w, h)` + `fbd(cv, block, G, show=(...), friction=...)` — 자유물체도(힘 크기 계산 연동)

## physics/surfaces.py — 면·지지물
- `floor(cv, x0, x1, y, label="수평면", band=True)` — 실선 + 아래 회색 띠(이름은 띠 안). 그 면에 마찰 구간이 있으면 `band=False`(실선만)
- `wall(cv, x, y0, y1, side="right"|"left", label="벽")` — 회색 사각형
- `ceiling_band(cv, x0, x1, y, label="천장")` — 회색 띠 (빗금 아님)
- `friction_zone(cv, inc, s0, s1, label="마찰 구간")` — 빗면 아래 회색 띠
- `support(cv, apex, h, w)` — 받침대(회색 삼각형)

## common/annot.py — 치수·점·각
- `dim_gap(cv, p0, p1, r"$2L$", offset=0.35)` — 끊긴 치수선 (offset 부호로 면의 어느 쪽인지)
- `point(cv, p, "p", offset=(0, -0.2))` — 점 + 로마체 이름 (자동 배치는 `point(cv, p)` + `cv.label("p", near=p, roman=True)`)
- `angle(cv, O, a0, a1, deg(30), r=0.4)` — 각 호 + 라벨(요청, 이등분선 따라 첫 빈자리)

## physics/pulley.py — 고정 도르래
- `Pulley.at_corner(C, d1, d2, h1, h2, r)` — 두 면이 만나는 꼭짓점 C. d1·d2는 각 면을 따라 멀어지는 방향, h는 면에서 줄까지 높이(상자 높이/2). 받침 자동(연직 면 있으면 내민 받침, 아니면 기둥)
- `p.draw(cv)`, `p.strings(cv, 면1쪽 줄 끝, 면2쪽 줄 끝)` → 접점 (T1, T2)
- `Pulley.on_ceiling(x, y_ceil, r, drop)` + `p.rope(cv, A, B, cw=True)`

## physics/em2d.py — 평면 전자기
- `wire(cv, p0, p1)`, `ring_wire(cv, c, R)` — 회색 원통 도선. **나중에 그린 도선이 위로 지나감**
- `wire_perp(cv, p)` — 종이면에 수직인 도선
- `field_mark(cv, p, "out"|"in")` — ⊙ / ⊗
- `field_region(cv, x0, y0, x1, y1, shade="light"|"dark", label="Ⅰ")`

## physics/em3d.py — 전자기 3D(사투상)
- `proj`, `set_view(k, alpha)`, `Ring(x0, R)`(`draw_half`, `circ_arrow`), `magnet_box`, `induced_sense`(렌츠 검산), `tube`, `Solenoid(x0, x1, n, r, hand)`, `galvanometer`

## common/graph2d.py — 그래프
- `Graph(cv, origin, w, h, xmax, ymax, xlabel="시간(초)", ylabel="위치", yunit="m")`
- `g.xtick(x, label)`, `g.ytick(y, label)`, `g.curve(x, y, ls="-"|"--", label=...)`, `g.guide(x, y)`(값 읽는 점선), `g.area_label`, `bump(t0, T, area)`

## physics/motion2d.py — 운동
- `ball`, `ground(band=True)`, `right_angle`, `dim_arrow`, `angle_mark`, `dim_line`, `path_arrowhead`, `ceiling`
- `Projectile`(지면에서 비스듬히), `Launch(h, v, angle)`(높이 h에서 던짐, `draw(band=True)` 바닥 띠), `CircularMotion`, `Pendulum`, `drop_column`

## physics/spring.py — 용수철
- `spring(cv, P0, P1, n=10, r=0.15, lead=0.18, plates=False, label="S")` — 연직·수평·임의 방향. 압축·늘어남은 같은 n으로 길이만.
  plates=True: 양끝 회색 판. 이름은 요청(코일 옆 넓게 빈 쪽). 반환 dict(coil, axis, mid, label)

## physics/charges.py — 점전하·x축
- `x_axis(cv, x0, x1, y, ticks={x: r"$d$"}, skip=(전하 자리))`, `point_charge(cv, p, "A", sign=None|"+"|"-")`
  (부호는 주어진 조건일 때만), `charge_force(cv, p, ±1, 길이, r"$F_0$")`

## physics/circuit.py — 회로 기호
- `wires`, `resistor`, `battery(plus="P0")`(긴 가는 판 +, 짧은 굵은 판 −), `terminal(cv, p, "a")`(이름 요청),
  `lever`(스위치), `led(top="n", bottom="p", name=...)`, `bulb`(전구, 교육청 근거), `galvanometer_symbol`

## physics/optics.py — 매질 경계·광선·파면
- `Medium(poly, n, shade, name)`, `medium(cv, poly, shade="white"|"light"|"dark", name="A")`, `boundary`
- `trace(media, p0, d0)` → (꺾이는 점, 사건: 입사각·굴절각·전반사) — 스넬·전반사로 각을 계산해 그린다.
- `ray(cv, pts, ls="-"|"--")`(구간 가운데 화살촉), `normal(cv, p, nrm)`(점선 법선), `critical_angle`, `refract`
- `wavefronts(cv, poly, k, lam, through)`, `refracted_wavefronts(cv, poly1, poly2, b0, bdir, k1, lam1, n1, n2)`
  (경계에서 파면이 만나고 λ2 = λ1·n1/n2)

## physics/track.py — 레일(곡선 궤도)
- `Track(pts, r)` 모서리를 원호로 둥글린 경로: `.draw`, `.at(s)`, `.s_at_x(x)`, `.box(cv, s, w, h, label=, dashed=)`,
  `.point(cv, s, "r")`(이름 요청), `.friction(cv, s0, s1, label=...)`(아래쪽 회색 띠 + 지시선 라벨 요청)
- `level_line(cv, x0, x1, y)`(기준 높이 점선), `height_dim(cv, x, y0, y1, r"$4h$")`

## physics/atom.py — 보어 모형
- `EnergyLevels(cv, ns=(2,3,4,5), x0, x1, y0, height, left_labels=True, axis_label=None)` 수소 비율 간격,
  `.transition(n_from, n_to, x, "a")`
- `BohrOrbits(cv, center, ns, r1=0.3 | radii={}, a0, a1, n_label="a0")`, `.jump(n_from, n_to, ang, ang_to, "b")`
- `photon(cv, p, d, name=r"$\lambda_\mathrm{a}$")` 물결 화살표, `spectrum(cv, x0, y0, w, h, lines=[...], marks={656: "㉠"})`
- `E_n(n)`, `photon_energy`, `wavelength_nm`

## physics/interference.py — 물결파 간섭
- `ripple(cv, S, lam, r0, rect, opposite=False)`(마루 실선·골 점선, rect로 자름), `grid(cv, rect, d, gray=False)`,
  `source(cv, p, name)`(점 + 이름 요청), `legend(cv, p)`, `intersect(s1, r1, s2, r2)`(원 교점), `kind(...)`→"보강"/"상쇄"

## common/svgshape.py — SVG 경로 원소 (유기적 모양·일러스트)
- 구름·세포·기관처럼 원·다각형으로 어색한 모양은 베지어 경로로. 손으로 다듬은 경로든 기출 물체를 추적(potrace, 작업장에서만)한 경로든 결과 d 문자열만 원소에 넣는다. numpy·matplotlib만 필요.
- `parse_path(d)` → matplotlib Path (M L H V C S Q T Z, 대·소문자. 호 A는 미지원 — 그림 도구에서 베지어로 변환)
- `load_svg(문자열)` → `Shape` 목록(`<g>`/`<path>` transform, fill·stroke). 일러스트 SVG(장기·동물·기구)를 받을 때
- `place(cv, shapes, at=, width=, angle=, mirror=, ref=, fill=, lw=, gray=True)` — 너비(cm)·가운데·회전으로 붙임, 색은 회색조
- 추적 원소는 docstring에 출처(연도·시험·문항)를 적는다. 배포본에도 넣는다(2026-12-20 선생님 결정).

## biology/chromosome.py — 염색체 (근거: 2027 6월 생명Ⅰ 14번 (가), 팔 모양 추적)
- `Chromosome(center, angle, p, q, width=0.13, spread=40, replicated=True, fill="white"|"gray"|"dark", lw=)`
  복제 X자(긴 팔 q 둘이 angle 쪽, 사이각 spread) 또는 복제 전 일직선. 회색은 기출 실측(#d9d9d9, #7f7f7f)
- `.band("p"|"q", t)` 검은 띠(팔 윤곽으로 잘림), `.point(arm, t, chromatid)`, `.outline(arm, chromatid)`
- 글자: `cv.label("a", anchors=ch.anchors("q", 0.7, chromatid=1), roman=True, gap=0.04)` — 가리키는 띠 바로 옆 바깥(기출처럼 어느 염색체·띠인지 보이게)
- 시험지 크기: 세포 원 지름 약 2 cm(원 선 `lw=0.5`), 팔 0.3~0.6 cm, 염색체 선 기본 `lw=0.3`(기출 실측)

## earth/strata.py — 지질 단면 (근거: 2021 6월 지구Ⅰ 14번 (가))
- `fill(cv, 다각형, "limestone"|"shale"|"sandstone"|"igneous")` — 영역으로 잘라 그리는 무늬(벽돌·가로줄·점·v), 치수는 기출 실측
- `wavy(p0, p1, amp=0.03)` 울퉁불퉁한 경계선, `contact_band(cv, 경계선, 모암_다각형, width=0.1)` 모암 쪽에만 회색 변성 띠
- `legend(cv, [("limestone","석회암"), ..., ("band","변성 부분")], origin=)` 기출식 범례
- **`Section((x0,y0,x1,y1), edge_lw=0.45)`** — 생성 순서(오래된 것 먼저)대로 `.unit(다각형, 무늬)`(퇴적층) · `.intrude(다각형)`(관입암) → `.draw(cv, keepout=[(x,y,r)])`.
  나중 관입체가 먼저 생긴 암석(먼저 관입한 화성암 포함)을 덮고 둘레 모든 모암에 변성 띠 → 관입 순서가 그림에 드러남. 부정합 위 지층은 나중에 `.unit`. keepout은 이름 글자 둘레 v 비움
- 역암·이암 무늬는 아직 없음

## common/shade.py — 음영 구
- `shade.sphere(cv, c, r, tone="light"|"mid"|"dark"|"white", edge=False)` 왼쪽 위가 밝은 회색 그러데이션 원(원자핵·오비탈·분자 모형·지구 모형)

## chemistry/ — 화학 (근거: 평가원·학평 화학Ⅰ 2020~2027)
- `shells.Atom(c, [2, 8], charge="2+", name="A^{2+}")` 전자 껍질 모형(핵 음영 구, 같은 간격 껍질, 검은 점 전자, 이온 [ ]·전하)
  `shells.Molecule([o, h1, h2], bonds=[(0, 1), (0, 2)])` 공유 결합: 바깥 껍질 겹침, 공유 전자는 두 껍질이 만나는 점. 분자 속 Atom은 비공유 전자만 셈
- `lewis.Molecule({"N": (0,0), "H1": (1,0), ...}, bonds=[("N","H1",차수)], lone={"N": ["up"]}, style="line"|"dot", charge="-")` 구조식·전자점식
- `orbital.Boxes(cv, [("1s",2), ("2s",1), ("2p",3)], origin=, row="(가)")` 상자(정수면 훈트 규칙) · `orbital.Axes3(cv, o)` + `orbital.p(cv, ax, "z")`, `orbital.s(cv, ax)`
- `vessel.Beaker(bottom, w, h, level)` + `.label(cv, [chem("a M NaOH(aq)"), chem("20 mL")])` · `vessel.Box` · `vessel.PistonVessel(..., piston=)` + `.text(cv, [...])` · `vessel.round_vessel(cv, c, r, lines)`
- `particles.box(cv, rect, [("circle", 3, "black"), ("triangle", 6, "gray")])`, `particles.legend(cv, [("circle","black","A^{2+}")], origin=)`
- `ballstick.Model({이름: (x,y,z)}, bonds=[...], view=(elev, azim))`, `ballstick.tetrahedral(L)`
- `chemtext.chem("H2O(l)")` → 기출식 화학식 수식(원소·단위 로마체, 아래 첨자, 상태·변수 이탤릭)
- 실험기구 음영 그림(입체 비커·뷰렛·전기 분해 장치)은 SVG 원소로 따로 받는다(선생님 결정) — 아직 없음

## biology/ 추가 — 생명 (근거: 학평 2021~2022·평가원 생명과학Ⅰ)
- `pedigree.Pedigree(size, dx, dy, origin)` `.person(id, "M"|"F", (칸 x, 칸 y), fill=)` `.couple(a, b, children=[...])` `.draw(cv)` `.legend(cv, [...], origin)`; fill: white·gray·dark·black·hatch·cross·dot
- `sarcomere.Sarcomere(c, length, A, H, rows)` `.dim(cv, "X")` `.bracket(cv, xa, xb, "㉠")`
- `division.Tree(top, levels=[1,1,2,4], dy, r, sperm=True)` `.label(cv, 단계, r"$\mathrm{I}$", side=)`

## earth/ 추가 — 지구 (근거: 학평 2025 3월 등 지구과학Ⅰ)
- `weather.Station(c, cover=0~8, wind_from=방위각, long=긴 깃 수, short=짧은 깃 수, weather=None|"rain"|"shower")` — 깃 하나의 풍속은 문항 조건이라 개수만 받음
- `plate.Subduction(origin, width, depth, trench, dip)` `.motion(cv, at, d)`
- `strata.Section`: `.fold(amp, wavelength, phase)` 습곡, `.fault(p0, p1, slip, moving="right"|"left")` 단층 — 그때까지 쌓은 암석에만 적용, 그 뒤 `.unit`은 부정합 위 지층

## 기타
- `physics/nuclear.py` — 핵자·원자핵·섬광·광자·범례 (입자 이름 없이 양성자/중성자만 구분)
- `physics/thermo.py` — `heat_engine`(열기관 산키, 폭 ∝ 에너지)
- `common/people.py` — `student`, `bubble`(대화 장면)
- `physics/generator.py` — 발전기 모식도 (독립 스크립트, `draw(theta, style)`)

## 사용 예 (평가원 기출 재현, `python examples/run_all.py`, 예제는 `examples/<과목>/`)
- 화학: `examples/chemistry/원소_모음_화학` · 생명: `examples/biology/재현_2027_6월_생명14`(염색체), `원소_모음_생명` · 지구: `examples/earth/재현_2021_6월_지구14`(지질 단면), `원소_모음_지구`
- 9월: `재현_I9`, `재현_I17`, `재현_I18`, `재현_I19`, `재현_9월_I4`(파면), `재현_9월_I5`(준위·스펙트럼), `재현_9월_I16`(회로), `재현_9월_I20`(점전하)
- 6월: `재현_6월_I5`(보어 궤도), `재현_6월_I6`(간섭), `재현_6월_I9`(전반사), `재현_6월_I10`(용수철·도르래), `재현_6월_I17`(레일)

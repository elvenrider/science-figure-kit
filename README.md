# science-figure-kit — 과학 그림 원소 플러그인 (v1.0.0, 2026-12-20)

> **이사했습니다.** 이 플러그인은 이제 선생님용 플러그인 모음 [elvenrider/teacher-skill-kit](https://github.com/elvenrider/teacher-skill-kit)에서 배포합니다. 새 판은 그쪽에만 올라옵니다.
> ```
> /plugin marketplace add elvenrider/teacher-skill-kit
> /plugin install science-figure-kit@teacher-skill-kit
> ```
> 이미 이 주소로 설치하셨다면 `/plugin uninstall science-figure-kit@science-figure-kit`, `/plugin marketplace remove science-figure-kit` 후 위 두 줄을 실행하세요.

수능(평가원) 기출 그림과 같은 모양의 과학 그림을 Claude가 Python(matplotlib)으로 그리게 하는 플러그인입니다.
물리·화학·생명과학·지구과학 그림 원소, 수능 표기 관례, 한글 글꼴(Noto Sans KR·Noto Serif KR, OFL)이 들어 있습니다.

이 저장소는 Claude 플러그인 **마켓플레이스**입니다. 한 번 추가해 두면, 새 판이 나왔을 때 업데이트로 받을 수 있습니다.

## 1. 설치

### Claude Code (터미널·데스크톱 앱의 Code)
Claude Code 대화창에 차례로 입력합니다.

```
/plugin marketplace add elvenrider/science-figure-kit
/plugin install science-figure-kit@science-figure-kit
```

- 터미널에서 하려면 `claude plugin marketplace add elvenrider/science-figure-kit` 후 `claude plugin install science-figure-kit@science-figure-kit`.
- GitHub SSH 키가 없어 받기가 실패하면, 환경 변수 `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`을 켜고 다시 시도합니다.

### Cowork (Claude 데스크톱 앱)
공식 안내서 기준 경로입니다. 화면 이름은 바뀔 수 있습니다.

1. Customize → Plugins → Browse plugins로 들어갑니다.
2. Add marketplace에 `elvenrider/science-figure-kit`(또는 `https://github.com/elvenrider/science-figure-kit`)를 넣습니다.
3. 목록에서 science-figure-kit을 설치합니다.

### claude.ai 일반 채팅(웹·모바일)
공식 안내서에는 플러그인이 일반 채팅(Chat)에서는 쓰이지 않는다고 되어 있습니다. 채팅에서 쓰려면 스킬 zip을 따로 받아 올려야 합니다(확인 필요: 배포하는 선생님께 zip을 요청하세요).

## 2. 업데이트 받기

새 판이 나오면 플러그인의 버전 번호가 올라갑니다. 버전이 오른 경우에만 새 판이 내려옵니다.

- **Claude Code**: `/plugin marketplace update science-figure-kit` 를 실행합니다.
  자동으로 받고 싶으면 `/plugin` → Marketplaces 탭에서 이 마켓플레이스의 자동 업데이트(auto-update)를 켭니다. 기본값은 꺼져 있습니다.
- **Cowork**: Customize → Plugins의 마켓플레이스 항목에 있는 Update 버튼을 누릅니다(공식 안내서 기준, 자동 업데이트 여부는 확인 필요).

## 3. 쓰는 법

- 대화에서 그림을 부탁하면 됩니다. 예: "빗면 위 상자에 작용하는 힘 그림을 수능 스타일로 그려줘", "Na⁺ 이온의 전자 껍질 모형 그려줘", "관입암 B가 A를 뚫고 지나간 지질 단면 그려줘".
- 직접 부르려면 `/science-figure-kit:figure-kit` 를 입력합니다(Claude Code).
- 기출 그림을 올리고 "이것과 비슷하게, 조건만 바꿔서"라고 부탁해도 됩니다.
- 결과는 PNG(600 dpi)로 받습니다. 한글 시험지에 넣을 때는 그림 너비 약 6~8 cm가 기출 크기입니다.
- 코드 실행이 되는 환경이어야 합니다(numpy, matplotlib, Pillow).

## 4. 들어 있는 원소 (자세한 목록: `plugins/science-figure-kit/skills/figure-kit/lib/README.md`)

- 공통: 캔버스, 글자 자동 배치, 치수선, 그래프, 학생 대화, 음영 구, SVG 경로
- 물리: 빗면·수평면·상자·도르래·용수철·레일·궤도, 회로, 점전하, 자기장(3차원 투영), 광학(굴절·전반사·파면), 간섭, 보어 모형·에너지 준위, 핵반응, 열기관
- 화학: 전자 껍질 모형, 전자점식·구조식, 오비탈 상자·모양, 비커·피스톤 용기, 입자 모형, 공-막대 모형, 화학식 글자
- 생명과학: 염색체, 가계도, 근육 원섬유 마디, 생식세포 형성 과정
- 지구과학: 지질 단면(관입·습곡·단층·부정합, 변성 띠), 일기 기호, 섭입대 단면

## 5. 출처와 이용 범위

- 원소 모양은 평가원·교육청 기출 그림을 근거로 삼았습니다. 염색체 팔 모양처럼 기출을 따라 그린(추적) 원소도 있습니다. 원소마다 근거는 `SOURCES.md`에 있습니다.
- 시험 문제와 수업 자료를 만드는 용도로 쓰세요(저작권법 제32조 시험 문제 이용 등).
- 글꼴은 SIL Open Font License 1.1입니다(`lib/common/fonts/OFL.txt`). 글꼴만 따로 떼어 팔 수는 없습니다.

## 6. 알려진 한계 (v1.0.0)

- 실험기구 입체 음영 그림과 장기·동물 같은 일러스트 원소는 없습니다.
- 구름 모양은 기출 근거를 찾지 못해 넣지 않았습니다.

## 7. 만든 사람과 문의

- 만든 사람: 김동영 (대진여자고등학교 물리 교사)
- 그림이 이상하거나 필요한 원소가 있으면 이 저장소의 [Issues](https://github.com/elvenrider/science-figure-kit/issues)에 남겨 주세요.

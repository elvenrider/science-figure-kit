# 새 판 내보내기 (관리자용)

받는 선생님들은 `plugin.json`의 `version`이 바뀌어야 새 판을 받습니다. 파일만 바꾸고 버전을 그대로 두면 업데이트가 내려가지 않습니다.

1. `plugins/science-figure-kit/skills/figure-kit/` 아래 파일(lib, examples, SKILL.md 등)을 새 판으로 바꿉니다.
2. `plugins/science-figure-kit/.claude-plugin/plugin.json`의 `version`을 올립니다.
   - 원소 추가·작은 수정: 1.0.0 → 1.1.0 / 오타·버그만: 1.0.0 → 1.0.1 / 쓰는 법이 바뀌는 큰 변경: 2.0.0
   - 버전은 `plugin.json` 한 곳에만 적습니다(`marketplace.json`에는 적지 않음).
3. `SKILL.md` 제목 줄, `VERSION`, `README.md` 머리의 판 번호·날짜도 같이 고칩니다.
4. 커밋하고 main에 올립니다. 받는 쪽은 `/plugin marketplace update science-figure-kit`(또는 자동 업데이트, Cowork는 Update 버튼)로 받습니다.
5. 올리기 전 점검: `claude plugin validate .` (저장소 맨 위에서)

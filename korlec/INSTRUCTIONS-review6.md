# 지침: Review v8 (대화 열 독립 리뷰)
## 범위
- 읽기 전용: `korlec/spec.md`(개정 v8), `korlec/work/dialogue_S*.json`, `korlec/out/dialogue_input_S*.json`, `korlec/out/korlec_생활한국어_게시용_최종.xlsx`(장면 시트 5열 `대화`), `korlec/work/build_dialogue.py`. 수정 금지. 생성: `korlec/review_v8.md`만.
## 할 일
1. `python3 -I korlec/work/build_dialogue.py`(저장 옵션 없이) 실행해 결과 기록.
2. 무작위 30개 단원(seed 8, 전화·문자 위주 단원 5개 포함)의 전 컷 `내용`과 `대화`를 읽고 보고: (a) 대사가 `내용` 뜻을 보존하는지 (b) 새 정보(금액·시각·장소·이름·사실) 추가 (c) 전후 컷 흐름 모순·같은 말 반복 (d) 말투·호칭 일관, 어색한 한국어 (e) 화자가 `화면 인물`·인물표·역할명 규칙에 맞는지, 화자 부재(혼자 있는데 대화) (f) 말을 주고받을 장면인데 비었거나, 혼자 설명 장면인데 채워진 컷.
3. 화면 2인 이상인데 비어 있는 컷 10건(스크립트 계산, 원문 대사 있는 컷 제외)의 원인.
4. 줄 수·길이 분포와 대화 있는 컷 비율을 단원 영역별로 요약.
## 출력
`review_v8.md`: 판정(PASS/FAIL), 항목별 건수, 대표 사례(no·장면·인용), 수정 권장(차단/권장/사소).

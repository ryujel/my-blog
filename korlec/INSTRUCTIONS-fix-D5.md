# 지침: D5 — 컷 간 차이 확보 (spec 개정 v7 B)

## 수정 가능 범위
- 수정: `korlec/work/scenes_S1.json`, `korlec/work/scenes_S2.json`, `korlec/work/scenes_S3.json`, `korlec/work/scenes_S5.json`, `korlec/work/scenes_S10.json` 안에서 `korlec/work/diff_candidates.json`에 나온 단원의 **후보 컷의 `action`과 `props`만** (place·cast·roster·후보가 아닌 컷은 수정 금지)
- 생성: `korlec/work/changelog_D5.jsonl`
- 읽기: `korlec/spec.md`(개정 v7 B), `korlec/work/diff_candidates.json`, `korlec/source/korlec_354.xlsx`(장면표 `내용`), 같은 단원 다른 컷
- 스크립트는 scratchpad `d5_own/`, `python3 -I`. git 작업·build·validate 실행 금지. 다른 파일 수정 금지.

## 할 일
각 후보 단원을 읽고(전 컷 + `내용`), 후보 컷마다 이웃 컷과 **눈으로 구분되게** action·props를 고쳐 쓴다.
- 구분 수단: 자세, 손 위치·시선 방향, 소품 상태(열림/닫힘·채움/비움·위치), 구도(손 클로즈업/상반신/전신/측면/위에서 보기), 등장 소품 교체(같은 공간에 실제로 있을 법한 것).
- `내용`의 학습 의미를 보존하고, 컷 순서(전후 상태 변화)와 모순 없게. 같은 단원 안에서 구도 표현만 반복하지 말고 다양하게.
- 동작은 한 컷에 1~2개(연결 3개 이상 금지). 인물 외모 불변(roster 문자열 변경 금지).
- 규칙: action 해요체 한 문장, 따옴표·아라비아 숫자·글자 읽기 표현(읽|한 줄|번호|이름|제목) 금지, props 1~3개(글자 있는 물체는 "무늬 없는 ~"), cast의 인물만 등장. 바닥 컷에 있는 "카메라를 조금 높여 인물을 화면 중앙에 담아요" 문구는 유지. 이미 충분히 다르면 건드리지 않는다(후보라도 억지로 바꾸지 않음).
- JSON 구조·indent=1 유지.

## changelog
`korlec/work/changelog_D5.jsonl`에 바뀐 필드마다 한 줄: `{"id":"D1","no":"1068-00","장면":"장면3","항목":"action|props","전":...,"후":...,"사유":"이웃 컷과 구분(예: 장면4와 자세·손 위치 차별)","방식":"수동"}` (props는 기존 changelog 형식과 같게 리스트 JSON 문자열이 아닌 쉼표 문자열로 쓴다, null 금지).

## 완료 보고
수정한 컷 수/후보 수, 그대로 둔 후보와 이유를 5줄 이내로.

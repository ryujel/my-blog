# 지침: Review v7 (독립 리뷰)
## 범위
- 읽기 전용: `korlec/` 전체(`work/scenes_S*.json`, `changelog*.jsonl`, `out/*`, `spec.md` 개정 v7, `review_v6.md`, `work/diff_candidates.json`). 수정 금지. 생성: `korlec/review_v7.md`만.
## 할 일
1. `python3 -I korlec/work/validate.py` 실행·결과 기록.
2. W1(1004-00 장면3~6 지호(샤워)), W2(1339-00 장면3), W3 반영 확인.
3. D1: 후보 단원 중 무작위 25개 단원(최소 6개는 후보 컷 수 상위)을 전 컷 읽고 (a) 이웃 컷과 정말 구분되는지 (b) `내용`(source/korlec_354.xlsx 장면표) 의미 보존 (c) 컷 순서 상태 변화 모순(예: 열기 전에 열린 상태) (d) props에 없는 물체가 action에 새로 등장하는지 (e) 한 컷 동작 3개 이상 (f) 인물·장소 규칙을 보고. 어색한 표현도.
4. 여전히 비슷해 보이는 쌍 상위 10건, 직전 컷과 소품·장소·인물이 같은 연속 컷 중 action도 비슷한 것 상위 10건.
5. 수정내역(시트/CSV)에 W1·W2·W3·D1 기록·건수 일치, 변경한 컷이 실제 후 값과 같은지 샘플 확인.
## 출력
`review_v7.md`: 판정(PASS/FAIL), 항목별 건수, 대표 사례(no·장면·인용), 수정 권장 목록(차단/권장/사소).

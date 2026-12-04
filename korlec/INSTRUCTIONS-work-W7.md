# 지침: W7 — 그림 생성 양식(파일명·생성목록) 구현

## 수정 가능 범위
- 수정: `korlec/work/build.py`(생성목록 시트·CSV·JSONL·가이드 생성 추가), `korlec/work/validate.py`(V12 추가, V8에서 `생성목록` 시트 추가 허용)
- 생성: `korlec/out/korlec_354_v2.xlsx`(재생성), `korlec/out/생성목록.csv`, `korlec/out/generation_batch.jsonl`, `korlec/out/IMAGE_NAMING.md`
- 읽기 전용: `korlec/spec.md`(개정 v3), `korlec/source/*`, `korlec/work/cards*.json`
- git 작업 금지. 스크립트는 `python3 -I`로 실행. 그 외 수정 금지.

## 할 일
1. spec 개정 v3의 규칙 그대로 구현. 기존 `이미지프롬프트` 생성 로직·결과는 바꾸지 않는다(프롬프트 문자열이 재실행 전후 동일해야 함 — 전후 비교 결과 보고).
2. `IMAGE_NAMING.md`에 규칙, 폴더 트리 예시(`images/1001-00/1001-00_01.png`), 재생성(`_r2`)·`_rejected` 절차, 상태값, 후처리(1536×1024→1920×1080 크롭) 안내를 한국어로 간결하게.
3. `validate.py` 실행 → V1~V12 전부 0건 확인.

## 완료 보고
V1~V12 결과, 프롬프트 불변 여부, 산출물 경로를 5줄 이내로.

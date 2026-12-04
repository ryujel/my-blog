# 지침: W6 — 조립·검증 스크립트 및 xlsx 생성

## 수정 가능 범위
- 생성/수정: `korlec/work/build.py`, `korlec/work/validate.py`, `korlec/work/cards.json`(W1~W5 병합본), `korlec/out/korlec_354_v2.xlsx`, `korlec/out/diff_summary.md`
- 읽기 전용: `korlec/spec.md`(개정 v2가 우선), `korlec/source/korlec_354.xlsx`, `korlec/work/cards_W1~W5.json`
- git 작업 금지. 스크립트는 `python3 -I`로 실행. 다른 파일 수정 금지.

## 할 일
1. `build.py`: `cards_W1~W5.json` 병합 → `cards.json`(354개, 중복 키 있으면 오류). 원본을 복사해 `장면표`의 `이미지프롬프트` 값만 spec 개정 v2의 최종 템플릿으로 교체. 대사 장면(내용에 “ 또는 ” 포함)은 `dialogue_desc[장면]`을 행동으로 쓰고, 그 외는 `내용`에서 따옴표(“ ” " ')를 제거해 쓴다. 장소는 `place_by_scene[장면]`이 있으면 그것, 없으면 `place_text`. 장면1은 직전 문장 생략. 문장 끝 마침표 중복(`..`)이 생기지 않게 정리. openpyxl로 열 너비·서식 유지, 다른 컬럼·`목차` 시트 불변.
2. `validate.py`: spec V1~V11을 모두 검사(위반 목록과 건수 출력, 위반 있으면 종료코드 1). 대상은 `out/korlec_354_v2.xlsx`.
3. 카드 파일이 아직 없으면 먼저 소량의 가짜 카드로 스크립트를 시험하되, 시험용 파일은 scratchpad에만 두고, 최종 산출물은 실제 `cards_W*.json`이 모두 존재한 뒤 생성한다. 파일이 없으면 스크립트만 완성하고 그 사실을 보고한다.
4. 실행 후 `out/diff_summary.md`: 형식 분포 전/후, 일반 문구 비율, 길이 분포, 따옴표 수 전/후, 샘플 비교 10행.

## 완료 보고
검증 결과(V1~V11 위반 건수)와 산출물 경로를 5줄 이내로.

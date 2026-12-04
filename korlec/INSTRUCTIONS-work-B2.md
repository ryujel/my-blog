# 지침: B2 — 재조립·검증·수정내역 엑셀 기록 (spec 개정 v5)

## 수정 가능 범위
- 수정/생성: `korlec/work/build.py`, `korlec/work/validate.py`, `korlec/work/postprocess.py`, `korlec/work/scenes.json`, `korlec/work/changelog.jsonl`(병합본), `korlec/out/*`, `korlec/spec.md`의 개정 v3 절 중 구 정규식 문구만(S10)
- 읽기 전용: `korlec/work/scenes_S1~S10.json`, `korlec/work/changelog_F.jsonl`, `changelog_E1~E5.jsonl`, `korlec/source/*`, `korlec/review_v4.md`
- git 작업 금지. `python3 -I`로 실행. 임시 파일은 scratchpad `b2_own/`에만. 이 밖의 파일 수정 금지.

## 할 일
1. **병합**: `changelog_F.jsonl`, `changelog_E1~E5.jsonl` → `work/changelog.jsonl`(순서: F, E1..E5; 모든 줄 필드 `id,no,장면,항목,전,후,사유,방식` 검사, 누락 필드는 중단·보고). `scenes_S*.json` → `scenes.json` 재병합(354단원·3,232컷 일치 검사).
2. **재조립**: `build.py`로 v4 템플릿(변경 없음)에 따라 `장면표` 프롬프트만 교체. `생성목록` 시트·CSV·JSONL 재생성. 앞 4컬럼·목차 불변.
3. **엑셀 기록**: `out/korlec_354_v2.xlsx`에 시트 2개 추가(기존 시트 불변):
   - `수정내역`: 순번, 수정ID, 단원 no, 장면, 파일명(`{no}_{NN}.png`, 장면이 "전체"면 빈칸), 수정항목, 수정 전, 수정 후, 사유, 방식. changelog.jsonl 전 줄. 헤더 굵게·틀 고정·필터·열 너비·줄바꿈 적용.
   - `수정요약`: 수정ID별(R1~R8, S1~S12) 건수, 처리 결과(수정함/허용·수정 없음/별도 처리), 해당 단원 수, 설명. changelog에 없는 ID는 처리 방식과 이유를 적는다: S1(허용, 자막 보완), S11(허용), S7·S9·S10·R7은 아래 4번 처리 결과, 건수는 해당 시 항목 수.
   - 같은 내용을 `out/수정내역.csv`(UTF-8 BOM)로도 저장.
4. **규칙성 항목 반영**:
   - **S7**: `generation_batch.jsonl`의 `mode:"edit"` 줄 prompt 앞에 `참조 이미지의 인물·옷·화풍·카메라 구도를 그대로 유지하고, 아래 장면의 행동만 바꿔요. ` 를 붙이고, `depends_on`(참조 컷의 custom_id 리스트) 필드를 추가. generate 줄은 `depends_on:[]`. 엑셀·CSV의 프롬프트는 그대로 두고 JSONL edit 줄만 접두가 다름(검증에 반영). 이 변경을 changelog 형식으로 `수정내역`에 1줄(항목 `template`, 방식 `자동`, 장면 `전체`, no `1033-00`) 기록.
   - **S9**: `postprocess.py` 점검에 상단 10% 영역도 추가(`--check`가 상·하 모두 보고). 기록 1줄.
   - **S10**: spec.md 개정 v3의 구 정규식 `^\d{4}-00_\d{2}$` 문구를 v4 정규식 `^\d{4}-\d{2}_\d{2}(_r\d+)?$`로 정정. 기록 1줄.
   - **R7**: 구버전 zip이 `out/`에 없음을 확인(있으면 삭제)하고 기록 1줄.
   - 위 기록은 `changelog.jsonl` 끝에 추가해 `수정내역`에 함께 들어가게 한다.
5. **검증(validate.py)**: 기존 V1~V14 + 개정 v5 규칙(V13: place "한국" 시작(예외: "해외"로 시작하는 상점 단원 1256-00), "앞 … 앞/옆" 이중 장소·"네 사람/N인" 금지; V14: action에 `읽|한 줄|번호|이름|제목` 금지(`내용`과 무관하게 action만)) 구현. 추가 검증: `수정내역` 행 수 == changelog 줄 수, 모든 changelog 항목의 `후` 값이 현재 scenes 데이터 값과 일치(컷 단위 필드 기준; 일치하지 않는 건수 보고, 후속 수정으로 덮어쓴 경우는 허용 목록에 사유 기재), JSONL edit 줄 접두 검증, 전수 일치(xlsx·CSV·JSONL 프롬프트·파일명). 위반 0건이 목표. 규칙 때문에 남는 위반은 단원·장면 목록과 함께 보고(고치지 말고).
6. `out/diff_summary.md`에 v4 대비 요약(ID별 건수, 샘플 전/후 10건) 갱신.

## 완료 보고
V1~V14+추가 검증 위반 수, `수정내역` 행 수, ID별 건수 상위, 산출물 경로를 5줄 이내로.

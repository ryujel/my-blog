# 지침: B — v4 조립·검증·생성 양식 재구축

## 수정 가능 범위
- 수정/생성: `korlec/work/build.py`, `korlec/work/validate.py`, `korlec/work/postprocess.py`(신규), `korlec/work/scenes.json`(S1~S10 병합본), `korlec/out/*`(xlsx, CSV, JSONL, IMAGE_NAMING.md, GPT_크로스체크_양식.md, diff_summary.md)
- 읽기 전용: `korlec/spec.md`(개정 v4 우선), `korlec/source/korlec_354.xlsx`, `korlec/work/scenes_S1~S10.json`, `korlec/work/cards.json`
- git 작업 금지. `python3 -I`로 실행. 이 밖의 파일 수정 금지.

## 할 일
1. **병합**: `scenes_S1~S10.json` → `scenes.json`. 키 354개·컷 3,232개가 장면표와 정확히 일치하는지 검사(누락·초과·중복이면 중단하고 보고).
2. **조립(build.py)**: spec 개정 v4 템플릿으로 `장면표`의 `이미지프롬프트`만 교체. cast는 roster 문자열을 ", "로 연결, props는 ", "로 연결. `no`·`소제목`·`장면`·`내용`·`목차` 불변. 시트 `생성목록`은 유지(프롬프트 열은 새 프롬프트로).
3. **생성 양식 산출물** (같은 데이터에서 한 번에 생성):
   - `out/korlec_354_v2.xlsx`(생성목록 시트 포함), `out/생성목록.csv`(UTF-8 BOM), `out/generation_batch.jsonl`: 각 줄 `custom_id, prompt, size("1536x1024"), path, mode("generate"), ref([]), pilot(false)`. 단원 `1033-00`: 장면02~09는 `mode:"edit"`, `ref:["images/1033-00/1033-00_01.png"]`, `pilot:true`; 장면01은 `mode:"generate"`, `pilot:true`.
   - 파일명 규칙 `{no}_{NN}.png`, 폴더 `images/{no}/` 유지. 정규식은 `^\d{4}-\d{2}_\d{2}(_r\d+)?$`로 갱신(예비번호·재생성 허용). `IMAGE_NAMING.md`의 `1001-01` 예시는 규칙과 일치하도록 설명(현재 단원은 모두 -00, 예비번호는 -01 형태 허용이라고 명시).
   - `IMAGE_NAMING.md` 보강: 참조 이미지 절차(앵커 컷 → edit 모드, 1033-00 파일럿 먼저 검증), 크롭·자막 공간 계산(원본 하단 25% 배경, 중앙 1536×864 크롭 → 1920×1080), 상태값, 재생성/`_rejected` 절차.
   - `work/postprocess.py`: 입력 PNG(1536×1024)를 중앙 1536×864로 자른 뒤 1920×1080으로 리사이즈해 저장. 하단 20%(최종 216px) 영역이 거의 단색/저분산인지 간이 점검 함수 포함(`--check`). 의존성은 Pillow만(없으면 스크립트 안에서 안내 메시지).
   - `out/GPT_크로스체크_양식.md`: v4 템플릿·규칙·검사 항목으로 갱신. C2는 "대사를 직접 인용하지 않고 뜻을 보여 주는 몸짓·행동으로 바꿨는지 확인"으로. cast/place/props/action 컷 단위 검사(C3 장소 1개, C4 출연자=화면에 보이는 인물, "앞 장면" 문구 0건) 반영.
4. **검증(validate.py)**: spec 개정 v4의 V1~V14를 구현해 전부 0건이 되게 한다. 핵심: 모든 행 템플릿 골격 일치, 컷 action 포함, 따옴표 0, "앞 장면" 0, 아라비아 숫자(고정 문구의 16:9·20%·10%·25% 제외) 0, place 한 공간(휴리스틱), cast⊂roster, 파일명 정규식·유일성·장면 연속, CSV/JSONL/xlsx 생성목록/장면표 **전수 일치(프롬프트·파일명)**, 앞 4컬럼·목차 불변. 프롬프트 길이 분포 보고(하드 범위 200~450).
5. **diff_summary.md**: 변경 전후(프롬프트 형식, 길이, "앞 장면" 2,878→0, 복합 장소 698→0, 집 컷 서비스 인물 후보 감소), 샘플 10컷(1033-00 9컷 + 1078-00 장면3 포함).

## 완료 보고
V1~V14 위반 건수, 전수 일치 결과, 산출물 경로를 5줄 이내로. 규칙을 위반하는 컷이 있으면 단원·장면 목록을 함께.

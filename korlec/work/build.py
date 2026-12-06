#!/usr/bin/env python3 -I
"""B3 build (spec 개정 v6): scenes_S1~S10 병합 -> scenes.json, changelog 병합, 장면표 이미지프롬프트 교체,
생성목록·수정내역·수정요약 시트, CSV, JSONL(edit 줄 접두·depends_on), diff_summary.md 일괄 생성."""
import csv, json, os, re, sys
import openpyxl
from openpyxl.styles import Alignment, Font

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(BASE, "work")
SRC = os.path.join(BASE, "source", "korlec_354.xlsx")
OUTDIR = os.path.join(BASE, "out")
OUT = os.path.join(OUTDIR, "korlec_354_v2.xlsx")
HEAD = ["순번", "no", "장면", "파일명", "폴더", "프롬프트", "상태", "비고"]
TAIL = ("가로 16:9, 따뜻한 수채화풍 생활한국어 교재 삽화, 깨끗한 윤곽, 글자·말풍선·워터마크 없는 그림이에요. "
        "종이·화면·간판·표지판은 무늬 없는 빈 면으로 그려요. "
        "한 장면만, 핵심 행동은 화면 중앙에 두고 상단 17%와 하단 25%에는 중요한 인물·소품을 두지 않고 배경만 이어지게 해요.")
PILOT_NO = "1033-00"
PILOT_REF = f"images/{PILOT_NO}/LifeStory-{PILOT_NO}-F01.webp"
EDIT_PREFIX = "참조 이미지의 인물·옷·화풍·카메라 구도를 그대로 유지하고, 아래 장면의 행동만 바꿔요. "
CL_FIELDS = ["id", "no", "장면", "항목", "전", "후", "사유", "방식"]
CL_FILES = ["changelog_F.jsonl"] + [f"changelog_E{i}.jsonl" for i in range(1, 6)] + ["changelog_G.jsonl", "changelog_H.jsonl", "changelog_K.jsonl"] + [f"changelog_D{i}.jsonl" for i in range(1, 6)] + ["changelog_I1.jsonl", "changelog_I2.jsonl", "changelog_I3.jsonl"]
LOG_HEAD = ["순번", "수정ID", "단원 no", "장면", "파일명", "수정항목", "수정 전", "수정 후", "사유", "방식"]
SUM_HEAD = ["수정ID", "건수", "처리 결과", "해당 단원 수", "설명"]
# 규칙성 항목(S7·S9·S10·R7): 파일/문서/산출물 단위 변경이라 build.py가 고정 기록으로 추가한다.
EXTRA_LOG = [
    {"id": "S7", "no": PILOT_NO, "장면": "전체", "항목": "template",
     "전": "edit 줄 prompt는 generate 줄과 같은 형식, 참조 컷 선후 관계 필드 없음",
     "후": "edit 줄 prompt 앞에 접두 \"" + EDIT_PREFIX.strip() + "\" 추가, depends_on(참조 컷 custom_id 리스트) 필드 추가(generate 줄은 [])",
     "사유": "edit 모드에서 참조 이미지 유지 지시와 선후 관계를 JSONL에 명시(엑셀·CSV 프롬프트는 그대로)", "방식": "자동"},
    {"id": "S9", "no": "(공통)", "장면": "전체", "항목": "etc",
     "전": "postprocess.py 점검은 하단 20%만",
     "후": "postprocess.py 점검에 상단 10% 영역 추가(--check가 상·하 모두 보고)",
     "사유": "상단 여백 확보 여부도 간이 점검", "방식": "자동"},
    {"id": "S10", "no": "(공통)", "장면": "전체", "항목": "etc",
     "전": "spec.md 개정 v3 절 정규식 ^\\d{4}-00_\\d{2}$",
     "후": "^\\d{4}-\\d{2}_\\d{2}(_r\\d+)?$ (v4 정규식)",
     "사유": "한 문서 안의 두 규칙 공존 해소", "방식": "수동"},
    {"id": "R7", "no": "(공통)", "장면": "전체", "항목": "etc",
     "전": "out/korlec_그림생성패키지_v4.zip(재조립 전 산출물) 존재",
     "후": "out/에 구버전 zip 없음(삭제함, 새 zip은 사용자가 별도 생성)",
     "사유": "구 프롬프트로 이미지가 생성되는 오배포 방지(사용자 승인 후 삭제)", "방식": "수동"},
    {"id": "U4", "no": "(공통)", "장면": "전체", "항목": "template",
     "전": "상단 10%와 하단 25%", "후": "상단 17%와 하단 25%",
     "사유": "원본 1536x1024를 중앙 1536x864로 자르면 위·아래 80px가 잘려, 최종 상단 10%에 해당하는 원본 영역은 약 17%", "방식": "자동"},
]
SUM_INFO = {
    "R1": ("place의 인원 수 표현 제거(1093·1096-00)", None),
    "R2": ("글자 읽기·한 줄·번호·이름·제목 등 글자 지칭 action 재작성", None),
    "R3": ("place 맨 앞에 한국 보강(집→한국 아파트 등)", None),
    "R4": ("1004-00 샤워 컷 action/props 수정", None),
    "R5": ("내용과 어긋난 장소·인물 정정", None),
    "R6": ("'앞…앞/옆' 이중 장소 정리", None),
    "R7": ("구버전 zip 처리: out/의 korlec_그림생성패키지_v4.zip은 재조립 전 산출물이라 삭제함(새 zip은 사용자가 별도 생성)", "별도 처리"),
    "R8": ("action에 나오는 화면 속 인물을 roster에 등록(1093·1099·1141-00 등)", None),
    "S1": ("수·시각·요일·가격이 핵심인 대사 컷 24컷: 자막이 보완하므로 허용, 수정 없음", "허용·수정 없음"),
    "S2": ("1051-00 장면11 두 동작 action 정리", None),
    "S3": ("글자 매체 props에 '무늬 없는' 수식 보강", None),
    "S4": ("cast 인물이 action에 이름으로 나오도록 보완", None),
    "S5": ("바닥 행동 컷의 하단 25% 규칙 충돌 완화(카메라/구도 지시)", None),
    "S6": ("3동작 이상 복합 action을 한 컷 한 동작으로 축소", None),
    "S7": ("JSONL edit 줄 prompt 접두 + depends_on 필드 추가(엑셀·CSV 프롬프트는 불변)", None),
    "S8": ("1347-00 roster 나경(어느 컷에도 안 쓰임) 삭제. 1033-00 컷 간 시각 차이는 수정 기록 없음", None),
    "S9": ("postprocess.py --check에 상단 10% 점검 추가", None),
    "S10": ("spec.md 개정 v3 절 구 정규식을 v4 정규식으로 정정", None),
    "S11": ("1062-00 '거실 겸 주방' 9컷: 단일 개방 공간이라 허용, 수정 없음", "허용·수정 없음"),
    "S12": ("글자가 핵심인 소재 직접 지시 정리(R2와 함께)", None),
    "N1": ("review_v5 N1: 카메라 지시 접두의 문법 어색 정리(본문 뒤 독립 문장)", None),
    "N2": ("review_v5 N2: 바닥 컷에 누락된 카메라 지시 추가", None),
    "N3": ("review_v5 N3: 글자 매체가 아닌 소품의 '무늬 없는' 접두 제거", None),
    "U1": ("1004-00 샤워 컷(장면3~6) 재작성: 장면3 샤워기 물줄기·머리·어깨 중심, 이후 샤워 흐름", None),
    "U2": ("1339-00 장면3·1340-00 장면5 주문 컷에 주문 받는 직원 추가(roster·cast·props·action)", None),
    "U3": ("1033-00 손 씻기 장면1·8 구분(물 나오기 시작/물줄기 멈춤), 9컷 props의 비누 펌프·수건 위치 고정", None),
    "W1": ("v6 리뷰 W1: 1004-00 샤워 컷(장면3~6) 인물에 복장 없는 roster 항목 지호(샤워) 적용", None),
    "W2": ("v6 리뷰 W2: 1339-00 장면3 먼저/나중 순서가 보이도록 action 수정", None),
    "W3": ("v6 리뷰 사소: 1340-00 장면5 U2 기록 중 전=후 줄은 무변경 기록이었음을 정정", None),
    "D1": ("컷 간 차별화: 같은 단원에서 그림·내용이 비슷한 컷의 action·props를 자세·구도·소품 상태가 보이게 다르게 수정", None),
    "I1": ("GPT v7 이미지 프롬프트 검수 반영: 휴대전화 화면·글자 소품 표면 지정(C6·C7), 1033-00 설비 고정, 개별 장면 수정(C2·C4·C10 등)", None),
    "I2": ("GPT v7.1 반영확인 이의 수용: 지도를 보는 휴대전화 화면 지정·별도 지도 소품 합침, 개별 컷 12건 재수정", None),
    "I3": ("GPT v7.2 확인 이의 수용: 지도·샴푸·알람시계 컷 동작 문구 10컷 재수정", None),
    "U4": ("상·하 여백 기준 변경: 프롬프트 고정 문구를 원본 상단 17%·하단 25%로(최종 상단 10%·하단 20%에 대응)", None),
}
ID_ORDER = [f"R{i}" for i in range(1, 9)] + [f"S{i}" for i in range(1, 13)] + ["N1", "N2", "N3", "U1", "U2", "U3", "U4", "W1", "W2", "W3", "D1", "I1", "I2", "I3"]


def one_line(s):
    return re.sub(r"\s+", " ", s).strip()


def sentence(s):
    return one_line(s).rstrip(".").strip() + "."


def make_prompt(unit, sc):
    cast = ", ".join(unit["roster"][n] for n in sc["cast"])
    props = ", ".join(sc["props"])
    return (f"장소: {one_line(sc['place'])}. 등장인물: {cast}. 소품: {props}. "
            f"장면: {sentence(sc['action'])} {TAIL}")


def expected_rows():
    wb = openpyxl.load_workbook(SRC)
    ws = wb["장면표"]
    assert [c.value for c in ws[1]] == ["no", "소제목", "장면", "내용", "이미지프롬프트"]
    exp = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        exp.setdefault(r[0], []).append(r[2])
    return exp


def merge_scenes():
    exp = expected_rows()
    merged = {}
    for i in range(1, 11):
        with open(os.path.join(WORK, f"scenes_S{i}.json"), encoding="utf-8") as f:
            part = json.load(f)
        for k, v in part.items():
            if k in merged:
                sys.exit(f"중단: 중복 키 {k} (scenes_S{i}.json)")
            merged[k] = v
    miss, extra = sorted(set(exp) - set(merged)), sorted(set(merged) - set(exp))
    if miss or extra:
        sys.exit(f"중단: 키 불일치 누락 {miss[:10]} 초과 {extra[:10]}")
    ncut = sum(len(v["scenes"]) for v in merged.values())
    if len(merged) != 354 or ncut != 3232:
        sys.exit(f"중단: 키 {len(merged)} 컷 {ncut}")
    for k in exp:
        if list(merged[k]["scenes"]) != exp[k]:
            sys.exit(f"중단: 장면 목록 불일치 {k}")
    merged = dict(sorted(merged.items()))
    text = json.dumps(merged, ensure_ascii=False, indent=1)
    path = os.path.join(WORK, "scenes.json")
    old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
    if old != text:
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return merged


def load_changelog():
    recs = []
    for fn in CL_FILES:
        with open(os.path.join(WORK, fn), encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if not line.strip():
                    sys.exit(f"중단: {fn} {n}줄 빈 줄")
                d = json.loads(line)
                bad = [k for k in CL_FIELDS if k not in d or d[k] is None]
                if bad or set(d) != set(CL_FIELDS):
                    sys.exit(f"중단: {fn} {n}줄 필드 누락/null/초과 {bad} {sorted(set(d) - set(CL_FIELDS))}")
                if d["id"] not in ID_ORDER:
                    sys.exit(f"중단: {fn} {n}줄 알 수 없는 id {d['id']}")
                recs.append({k: d[k] for k in CL_FIELDS})
    recs += [dict(r) for r in EXTRA_LOG]
    with open(os.path.join(WORK, "changelog.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return recs


def cell(v):
    """changelog 값 -> 셀 문자열(문자열은 그대로, 리스트/딕셔너리는 JSON 텍스트)."""
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def log_rows(recs):
    rows = []
    for i, r in enumerate(recs, 1):
        m = re.fullmatch(r"장면(\d+)", r["장면"])
        fn = f"LifeStory-{r['no']}-F{int(m.group(1)):02d}.webp" if m else ""
        rows.append([i, r["id"], r["no"], r["장면"], fn, r["항목"], cell(r["전"]), cell(r["후"]), r["사유"], r["방식"]])
    return rows


def summary_rows(recs):
    rows = []
    for i in ID_ORDER:
        mine = [r for r in recs if r["id"] == i]
        units = {r["no"] for r in mine if re.fullmatch(r"\d{4}-\d{2}", r["no"])}
        desc, status = SUM_INFO[i]
        if status is None:
            status = "수정함"
        rows.append([i, len(mine), status, len(units), desc])
    return rows


def style_sheet(ws, widths, wrap_cols):
    for c in ws[1]:
        c.font = Font(bold=True)
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for col, w in zip("ABCDEFGHIJ", widths):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(vertical="top", wrap_text=c.column_letter in wrap_cols)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def write_diff_summary(recs, rows):
    cnt = {i: sum(1 for r in recs if r["id"] == i) for i in ID_ORDER}
    L = ["# diff_summary: v5 -> v6 (U1~U4 포함, v5 R/S/N 항목 누적)", "",
         f"기준: 누적 수정 이력. 이번 v6 변경은 U1~U4(전 = v5 산출물, 후 = 개정 v6 재조립). 원본 `source/korlec_354.xlsx`와 `내용`·목차·앞 4컬럼은 불변. 수정내역 {len(recs)}줄(`work/changelog.jsonl`, 엑셀 `수정내역` 시트, `out/수정내역.csv`).", "",
         "## 1. ID별 건수", "", "| 수정ID | 건수 | 처리 결과 | 해당 단원 수 | 설명 |", "|---|---|---|---|---|"]
    for r in summary_rows(recs):
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L += ["", "건수는 changelog 줄 수(R3·S3 등은 컷×필드 단위)이며, 같은 컷이 여러 ID로 기록될 수 있다.", "",
          "## 2. 샘플 전/후 10건 (ID별로 고르게 추출)", ""]
    picks, used = [], set()
    ids = [i for i in ID_ORDER if cnt[i]]
    k = 0
    while len(picks) < 10 and k < 50:
        i = ids[k % len(ids)]
        pool = [r for r in rows if r[1] == i]
        j = k // len(ids)
        if j < len(pool) and pool[j][0] not in used:
            picks.append(pool[j]); used.add(pool[j][0])
        k += 1
    for r in picks:
        L += [f"### {r[1]} {r[2]} {r[3]} ({r[5]}, {r[9]})" + (f" `{r[4]}`" if r[4] else ""),
              f"- 전: {r[6]}", f"- 후: {r[7]}", f"- 사유: {r[8]}", ""]
    L += ["## 3. 규칙성 항목", "",
          "- S7: `generation_batch.jsonl`의 edit 줄(1033-00 장면2~9) prompt 앞에 접두를 붙이고 `depends_on` 필드 추가. 엑셀·CSV 프롬프트는 그대로.",
          "- S9: `work/postprocess.py --check`가 상단·하단을 모두 보고(v6: 원본 상단 17%·하단 25%, 최종 상단 10%·하단 20%).",
          "- U4: 프롬프트 고정 문구 \"상단 10%와 하단 25%\" -> \"상단 17%와 하단 25%\"(전 컷 공통, `postprocess.py --check` 기준 동기화).",
          "- S10: `spec.md` 개정 v3 절 정규식을 v4 정규식으로 정정.",
          "- R7: `out/`의 구버전 zip 삭제(새 zip은 사용자가 별도 생성).", ""]
    with open(os.path.join(OUTDIR, "diff_summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main():
    scenes = merge_scenes()
    recs_log = load_changelog()
    wb = openpyxl.load_workbook(SRC)
    ws = wb["장면표"]
    recs = []
    for n, row in enumerate(ws.iter_rows(min_row=2), 1):
        no, scene = row[0].value, row[2].value
        p = make_prompt(scenes[no], scenes[no]["scenes"][scene])
        row[4].value = p
        num = int(re.fullmatch(r"장면(\d+)", scene).group(1))
        recs.append([n, no, scene, f"LifeStory-{no}-F{num:02d}.webp", f"images/{no}/", p, "대기", ""])
    if "생성목록" in wb.sheetnames:
        del wb["생성목록"]
    g = wb.create_sheet("생성목록")
    g.append(HEAD)
    for r in recs:
        g.append(r)
    for col, w in zip("ABCDEFGH", [8, 10, 8, 20, 20, 80, 8, 20]):
        g.column_dimensions[col].width = w
    g.freeze_panes = "A2"
    for nm in ("수정내역", "수정요약"):
        if nm in wb.sheetnames:
            del wb[nm]
    lrows = log_rows(recs_log)
    srows = summary_rows(recs_log)
    ws1 = wb.create_sheet("수정내역")
    ws1.append(LOG_HEAD)
    for r in lrows:
        ws1.append(r)
    style_sheet(ws1, [7, 8, 10, 8, 16, 10, 40, 40, 36, 7], set("GHI"))
    ws2 = wb.create_sheet("수정요약")
    ws2.append(SUM_HEAD)
    for r in srows:
        ws2.append(r)
    style_sheet(ws2, [8, 8, 16, 12, 90], set("E"))
    os.makedirs(OUTDIR, exist_ok=True)
    wb.save(OUT)
    write_csv(os.path.join(OUTDIR, "수정내역.csv"), LOG_HEAD, lrows)
    write_diff_summary(recs_log, lrows)
    with open(os.path.join(OUTDIR, "생성목록.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(recs)
    with open(os.path.join(OUTDIR, "generation_batch.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            d = {"custom_id": r[3][:-5], "prompt": r[5], "size": "1536x1024", "path": r[4] + r[3],
                 "mode": "generate", "ref": [], "pilot": False, "depends_on": []}
            if r[1] == PILOT_NO:
                d["pilot"] = True
                if r[2] != "장면1":
                    d["mode"], d["ref"] = "edit", [PILOT_REF]
                    d["prompt"] = EDIT_PREFIX + r[5]
                    d["depends_on"] = [os.path.basename(PILOT_REF)[:-5]]
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    print(f"scenes.json 354단원 3232컷 병합, {len(recs)}행 교체 -> {OUT}")


if __name__ == "__main__":
    main()

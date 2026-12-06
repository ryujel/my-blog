#!/usr/bin/env python3 -I
"""B3 validate (spec 개정 v6): V1~V14(v6 크롭 문구 상단 17%·하단 25%) + 수정내역·changelog(F,E1~E5,G,H)·JSONL edit 접두(X1~X3) + 장면 ID·경로 전수 대조(XREF). 위반 있으면 종료코드 1."""
import csv, json, os, re, sys
import openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "source", "korlec_354.xlsx")
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "out", "korlec_354_v2.xlsx")
SCENES = os.path.join(BASE, "work", "scenes.json")
QRE = re.compile("[“”\"'‘’]")
TAIL = ("가로 16:9, 따뜻한 수채화풍 생활한국어 교재 삽화, 깨끗한 윤곽, 글자·말풍선·워터마크 없는 그림이에요. "
        "종이·화면·간판·표지판은 무늬 없는 빈 면으로 그려요. "
        "한 장면만, 핵심 행동은 화면 중앙에 두고 상단 17%와 하단 25%에는 중요한 인물·소품을 두지 않고 배경만 이어지게 해요.")
SKEL = re.compile(r"^장소: (?P<place>.+?)\. 등장인물: (?P<cast>.+?)\. 소품: (?P<props>.+?)\. 장면: (?P<action>.+?\.) (?P<tail>가로 16:9.*)$")
FORBID = ["한 위치", "해당 행동이 일어나는 장소", "장면에 실제로 필요한 소품", "배경과 소품은", "앞 장면"]
LMIN, LMAX = 200, 450
FNAME = re.compile(r"^LifeStory-\d{4}-\d{2}-F\d{2}(_r\d+)?$")
PLACE_BAD = re.compile(r"[가-힣](와|과) [가-힣]|후반|전반|장면|및 |또는|/")
PLACE_DUP = re.compile(r"앞 .*[앞옆]$")          # v5: "앞 … 앞/옆" 이중 장소
PLACE_HEADCOUNT = re.compile(r"네 사람|\d+인")     # v5: 인원 수식어 금지
OVERSEAS_UNITS = {"1256-00"}                       # v5: place가 "해외"로 시작하는 상점 단원 예외
ACTION_TEXTREF = re.compile(r"읽|한 줄|번호|이름|제목")  # v5: action 글자 지칭 금지
EDIT_PREFIX = "참조 이미지의 인물·옷·화풍·카메라 구도를 그대로 유지하고, 아래 장면의 행동만 바꿔요. "
LOG_HEAD = ("순번", "수정ID", "단원 no", "장면", "파일명", "수정항목", "수정 전", "수정 후", "사유", "방식")
CL_FIELDS = ["id", "no", "장면", "항목", "전", "후", "사유", "방식"]
# X2 허용 목록: (id, no, 장면, 항목) -> 사유. 같은 (no,장면,항목)의 이후 기록이 있으면 자동 허용(아래 로직), 그 밖의 예외만 여기에 기재.
X2_ALLOW = {}
PILOT = "1033-00"
HEAD = ("순번", "no", "장면", "파일명", "폴더", "프롬프트", "상태", "비고")


def norm_action(s):
    return re.sub(r"\s+", " ", s).strip().rstrip(".").strip() + "."


def rows(path, sheet="장면표"):
    ws = openpyxl.load_workbook(path)[sheet]
    return [tuple(c.value for c in r) for r in ws.iter_rows()]


def main():
    V = {f"V{i}": [] for i in range(1, 15)}
    V.update({"X1": [], "X2": [], "X3": [], "XREF": []})
    scenes = json.load(open(SCENES, encoding="utf-8"))
    out, src = rows(TARGET), rows(SRC)
    wbt = openpyxl.load_workbook(TARGET)
    # V8
    if len(out) - 1 != 3232:
        V["V8"].append(f"행 수 {len(out)-1}")
    if out[0] != src[0]:
        V["V8"].append("헤더 불일치")
    if len(out) != len(src):
        V["V8"].append("원본과 행 수 다름")
    else:
        for i, (a, b) in enumerate(zip(out, src), 1):
            if a[:4] != b[:4]:
                V["V8"].append(f"행{i} 앞 4컬럼 불일치")
    if rows(TARGET, "목차") != rows(SRC, "목차"):
        V["V8"].append("목차 시트 불일치")
    if [n for n in wbt.sheetnames if n not in ("생성목록", "수정내역", "수정요약")] != openpyxl.load_workbook(SRC).sheetnames:
        V["V8"].append("시트 구성 불일치")
    if "생성목록" not in wbt.sheetnames:
        V["V8"].append("생성목록 시트 없음")
    if len(scenes) != 354 or sum(len(u["scenes"]) for u in scenes.values()) != 3232:
        V["V8"].append("scenes.json 키/컷 수")

    seen, lengths = {}, []
    for i, r in enumerate(out[1:], 2):
        no, _, scene, content, p = r
        tag = f"{no} {scene}"
        p = p if isinstance(p, str) else ""
        lengths.append(len(p))
        u = scenes.get(no)
        sc = u["scenes"].get(scene) if u else None
        if sc is None:
            V["V2"].append(f"{tag} 컷 데이터 없음")
            continue
        act = norm_action(sc["action"])
        # V1
        for k in ["16:9", "글자·말풍선·워터마크 없는", "상단 17%", "하단 25%"]:
            if k not in p:
                V["V1"].append(f"{tag} '{k}' 없음")
        # V2
        if "장면: " + act not in p:
            V["V2"].append(f"{tag} action 없음")
        # V3
        if re.search(r"[{}]|None|nan", p):
            V["V3"].append(tag)
        # V4 (+ 앞 장면)
        for k in FORBID:
            if k in p:
                V["V4"].append(f"{tag} '{k}'")
        # V5 / cast ⊂ roster
        cast = sc["cast"]
        if not cast or any(n not in u["roster"] for n in cast):
            V["V5"].append(f"{tag} cast ⊄ roster {cast}")
        m = SKEL.match(p)
        if m:
            exp_cast = ", ".join(u["roster"].get(n, "?") for n in cast)
            if m.group("cast") != exp_cast:
                V["V5"].append(f"{tag} 등장인물 문자열 불일치")
        # V6
        if not LMIN <= len(p) <= LMAX:
            V["V6"].append(f"{tag} 길이 {len(p)}")
        # V7
        if p in seen:
            V["V7"].append(f"{tag} == {seen[p]}")
        else:
            seen[p] = tag
        # V9 어미
        if "두어요" in p:
            V["V9"].append(f"{tag} 두어요 사용")
        if not norm_action(sc["action"]).rstrip(".").endswith("요"):
            V["V9"].append(f"{tag} action 해요체 아님")
        # V10 골격
        if not m:
            V["V10"].append(f"{tag} 골격 불일치")
        else:
            if m.group("tail") != TAIL:
                V["V10"].append(f"{tag} 고정 문구 불일치")
            if m.group("place") != re.sub(r"\s+", " ", sc["place"]).strip():
                V["V10"].append(f"{tag} place 불일치")
            if m.group("props") != ", ".join(sc["props"]):
                V["V10"].append(f"{tag} props 불일치")
            if m.group("action") != act:
                V["V10"].append(f"{tag} 컷 action 불일치")
            if not sc["props"]:
                V["V10"].append(f"{tag} props 없음")
        if ".." in p:
            V["V10"].append(f"{tag} 마침표 중복")
        # V11
        if QRE.search(p):
            V["V11"].append(tag)
        # V13
        pl = sc.get("place") or ""
        if not pl.strip():
            V["V13"].append(f"{tag} place 없음")
        else:
            if PLACE_BAD.search(pl):
                V["V13"].append(f"{tag} place 복합 의심: {pl}")
            if PLACE_DUP.search(pl):
                V["V13"].append(f"{tag} place 앞…앞/옆 이중 장소: {pl}")
            if PLACE_HEADCOUNT.search(pl):
                V["V13"].append(f"{tag} place 인원 수식어: {pl}")
            lead = "해외" if no in OVERSEAS_UNITS else "한국"
            if not pl.startswith(lead):
                V["V13"].append(f"{tag} place가 '{lead}'로 시작하지 않음: {pl}")
        # V14
        if re.search(r"\d", sc["action"]) or QRE.search(sc["action"]):
            V["V14"].append(f"{tag} action 숫자/따옴표")
        if ACTION_TEXTREF.search(sc["action"]):
            V["V14"].append(f"{tag} action 글자 지칭 표현: {ACTION_TEXTREF.search(sc['action']).group(0)}")
        # 전체 프롬프트 숫자(고정 문구·roster 제외)
        body = p.replace(TAIL, "")
        for n in cast:
            body = body.replace(u["roster"].get(n, ""), "")
        if re.search(r"\d", body):
            V["V14"].append(f"{tag} 프롬프트 본문 숫자")
    check_v12(V["V12"], out, scenes)
    check_x(V, scenes)
    check_xref(V["XREF"], out)
    for k, v in V.items():
        print(f"{k}: {len(v)}건")
        for x in v[:10]:
            print("   ", x)
        if len(v) > 10:
            print(f"    ... 외 {len(v)-10}건")
    if lengths:
        s = sorted(lengths)
        q = lambda f: s[int(f * (len(s) - 1))]
        print(f"길이 min/25%/med/75%/max/avg: {s[0]}/{q(.25)}/{q(.5)}/{q(.75)}/{s[-1]}/{sum(s)/len(s):.1f}")
        bins = {}
        for x in s:
            bins[x // 50 * 50] = bins.get(x // 50 * 50, 0) + 1
        print("50자 구간:", ", ".join(f"{b}~{b+49}:{c}" for b, c in sorted(bins.items())))
    total = sum(len(v) for v in V.values())
    print("총 위반", total)
    sys.exit(1 if total else 0)


def check_v12(bad, out, scenes):
    outdir = os.path.dirname(TARGET)
    try:
        gl = rows(TARGET, "생성목록")
    except KeyError:
        bad.append("생성목록 시트 없음")
        return
    body = gl[1:]
    if gl[0] != HEAD:
        bad.append("생성목록 헤더 불일치")
    if len(body) != 3232:
        bad.append(f"생성목록 행 수 {len(body)}")
    names, per = set(), {}
    for i, (r, s) in enumerate(zip(body, out[1:]), 1):
        seq, no, sc, fn, folder, pr, st, memo = r
        stem = fn[:-5] if isinstance(fn, str) and fn.endswith(".webp") else str(fn)
        if (no, sc, pr) != (s[0], s[2], s[4]) or seq != i:
            bad.append(f"행{i} 장면표 대응 불일치")
        if not FNAME.match(stem):
            bad.append(f"{fn} 정규식 불일치")
        if stem in names:
            bad.append(f"{fn} 중복")
        names.add(stem)
        if folder != f"images/{no}/" or not stem.startswith(f"LifeStory-{no}-F"):
            bad.append(f"{fn} 폴더/no 불일치")
        m = re.fullmatch(r"장면(\d+)", sc)
        if not m or stem != f"LifeStory-{no}-F{int(m.group(1)):02d}":
            bad.append(f"{fn} 장면 번호 불일치")
        if st != "대기" or memo not in (None, ""):
            bad.append(f"{fn} 상태/비고 이상")
        per.setdefault(no, []).append(int(stem[-2:]) if FNAME.match(stem) and not stem[-3:-2] == "r" else -1)
    for no, ns in per.items():
        if ns != list(range(1, len(ns) + 1)):
            bad.append(f"{no} NN 연속 아님")
    if len(per) != 354 or len({r[4] for r in body}) != 354:
        bad.append(f"폴더 수 {len({r[4] for r in body})}")
    # CSV
    cp = os.path.join(outdir, "생성목록.csv")
    if not os.path.exists(cp):
        bad.append("CSV 없음")
    else:
        if open(cp, "rb").read(3) != b"\xef\xbb\xbf":
            bad.append("CSV BOM 없음")
        cr = list(csv.reader(open(cp, encoding="utf-8-sig", newline="")))
        if len(cr) - 1 != 3232:
            bad.append(f"CSV 행 수 {len(cr)-1}")
        elif [[str(x) if x is not None else "" for x in r] for r in gl] != cr:
            bad.append("CSV와 시트 내용 불일치")
    # JSONL
    jp = os.path.join(outdir, "generation_batch.jsonl")
    if not os.path.exists(jp):
        bad.append("JSONL 없음")
        return
    lines = open(jp, encoding="utf-8").read().splitlines()
    if len(lines) != 3232:
        bad.append(f"JSONL 줄 수 {len(lines)}")
        return
    keys = {"custom_id", "prompt", "size", "path", "mode", "ref", "pilot", "depends_on"}
    for r, ln in zip(body, lines):
        d = json.loads(ln)
        no, sc = r[1], r[2]
        mode, ref, pilot, dep, prompt = "generate", [], False, [], r[5]
        if no == PILOT:
            pilot = True
            if sc != "장면1":
                mode, ref = "edit", [f"images/{PILOT}/LifeStory-{PILOT}-F01.webp"]
                dep, prompt = [f"LifeStory-{PILOT}-F01"], EDIT_PREFIX + r[5]
        if set(d) != keys or d["custom_id"] != r[3][:-5] or d["prompt"] != prompt or d["size"] != "1536x1024" \
                or d["path"] != r[4] + r[3] or d["mode"] != mode or d["ref"] != ref or d["pilot"] is not pilot \
                or d["depends_on"] != dep:
            bad.append(f"JSONL 불일치 {r[3]}")


def cell_text(v):
    return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)


def check_x(V, scenes):
    """X1 수정내역/요약/CSV <-> changelog, X2 changelog '후' <-> 현재 scenes, X3 JSONL edit 줄 접두."""
    outdir = os.path.dirname(TARGET)
    bx1, bx2, bx3 = V["X1"], V["X2"], V["X3"]
    # changelog 로드(F, E1..E5 병합본 + 병합본과 원본 일치)
    recs = []
    cp = os.path.join(BASE, "work", "changelog.jsonl")
    for i, ln in enumerate(open(cp, encoding="utf-8").read().splitlines(), 1):
        d = json.loads(ln)
        if list(d) != CL_FIELDS or any(d[k] is None for k in CL_FIELDS):
            bx1.append(f"changelog.jsonl {i}줄 필드 누락/null")
        recs.append(d)
    srcs = []
    for fn in ["changelog_F.jsonl"] + [f"changelog_E{i}.jsonl" for i in range(1, 6)] + ["changelog_G.jsonl", "changelog_H.jsonl", "changelog_K.jsonl"] + [f"changelog_D{i}.jsonl" for i in range(1, 6)] + ["changelog_I1.jsonl", "changelog_I2.jsonl", "changelog_I3.jsonl"]:
        srcs += [json.loads(x) for x in open(os.path.join(BASE, "work", fn), encoding="utf-8").read().splitlines()]
    if recs[:len(srcs)] != srcs:
        bx1.append("changelog.jsonl 앞부분이 F,E1..E5,G,H 원본과 불일치")
    # 수정내역 시트
    wb = openpyxl.load_workbook(TARGET)
    if "수정내역" not in wb.sheetnames or "수정요약" not in wb.sheetnames:
        bx1.append("수정내역/수정요약 시트 없음")
        return
    lg = [tuple(c.value for c in r) for r in wb["수정내역"].iter_rows()]
    if tuple(lg[0]) != LOG_HEAD:
        bx1.append("수정내역 헤더 불일치")
    if len(lg) - 1 != len(recs):
        bx1.append(f"수정내역 행 수 {len(lg)-1} != changelog {len(recs)}")
    ws = wb["수정내역"]
    if not (ws["A1"].font.bold and ws.freeze_panes == "A2" and ws.auto_filter.ref):
        bx1.append("수정내역 서식(굵게/틀 고정/필터) 미적용")
    for i, (row, d) in enumerate(zip(lg[1:], recs), 1):
        m = re.fullmatch(r"장면(\d+)", d["장면"])
        fn = f"LifeStory-{d['no']}-F{int(m.group(1)):02d}.webp" if m else None
        exp = (i, d["id"], d["no"], d["장면"], fn, d["항목"], cell_text(d["전"]), cell_text(d["후"]), d["사유"], d["방식"])
        got = tuple(None if x == "" else x for x in row)
        if got != exp:
            bx1.append(f"수정내역 {i}행 changelog 불일치 ({d['id']} {d['no']} {d['장면']})")
        for x in row[6:8]:
            if isinstance(x, str) and x[:1] in "=+-@" and x[:1] == "=":
                bx1.append(f"수정내역 {i}행 수식 시작 문자")
    # CSV
    cv = os.path.join(outdir, "수정내역.csv")
    if not os.path.exists(cv):
        bx1.append("수정내역.csv 없음")
    else:
        if open(cv, "rb").read(3) != b"\xef\xbb\xbf":
            bx1.append("수정내역.csv BOM 없음")
        cr = list(csv.reader(open(cv, encoding="utf-8-sig", newline="")))
        if cr != [[("" if x is None else str(x)) for x in r] for r in lg]:
            bx1.append("수정내역.csv와 시트 내용 불일치")
    # 수정요약
    sm = [tuple(c.value for c in r) for r in wb["수정요약"].iter_rows()]
    ids = [f"R{i}" for i in range(1, 9)] + [f"S{i}" for i in range(1, 13)] + ["N1", "N2", "N3", "U1", "U2", "U3", "U4", "W1", "W2", "W3", "D1", "I1", "I2", "I3"]
    if [r[0] for r in sm[1:]] != ids:
        bx1.append("수정요약 ID 목록 불일치")
    for r in sm[1:]:
        if r[1] != sum(1 for d in recs if d["id"] == r[0]):
            bx1.append(f"수정요약 {r[0]} 건수 불일치")
        if r[2] not in ("수정함", "허용·수정 없음", "별도 처리"):
            bx1.append(f"수정요약 {r[0]} 처리 결과 값 이상")
    # X2: 후 == 현재 scenes (컷 단위: place/props/action/cast, 단원 단위: roster)
    last = {}
    for i, d in enumerate(recs):
        last[(d["no"], d["장면"], d["항목"])] = i
    stats = {"검사": 0, "일치": 0, "후속수정으로 덮어씀(허용)": 0, "해당없음": 0}
    for i, d in enumerate(recs):
        it = d["항목"]
        if it not in ("place", "props", "action", "cast", "roster"):
            stats["해당없음"] += 1
            continue
        stats["검사"] += 1
        u = scenes.get(d["no"])
        if u is None:
            bx2.append(f"#{i+1} {d['id']} {d['no']} 단원 없음")
            continue
        if it == "roster":
            after = d["후"]
            if isinstance(after, dict):
                ok = all(u["roster"].get(k) == v for k, v in after.items())
            elif d["전"] == "(없음)":  # H 계열: 신규 roster 인물을 값 문자열로 기록
                ok = d["후"] in u["roster"].values()
            else:  # "(삭제)": 전의 키가 사라졌는지
                ok = isinstance(d["전"], dict) and all(k not in u["roster"] for k in d["전"])
        else:
            sc = u["scenes"].get(d["장면"])
            if sc is None:
                bx2.append(f"#{i+1} {d['id']} {d['no']} {d['장면']} 컷 없음")
                continue
            cur = sc[it]
            if it in ("props", "cast") and isinstance(d["후"], str):  # E 계열은 리스트를 JSON 문자열로 기록
                try:
                    d = dict(d, 후=json.loads(d["후"]))
                except ValueError:  # " / "로 이어 쓴 문자열 형식
                    d = dict(d, 후=d["후"].split(" / ") if " / " in d["후"] else d["후"].split(", "))
            ok = (re.sub(r"\s+", " ", cur).strip() == re.sub(r"\s+", " ", d["후"]).strip()) if it in ("place", "action") else cur == d["후"]
        if ok:
            stats["일치"] += 1
        elif last[(d["no"], d["장면"], it)] != i:
            stats["후속수정으로 덮어씀(허용)"] += 1
        elif (d["id"], d["no"], d["장면"], it) in X2_ALLOW:
            stats["후속수정으로 덮어씀(허용)"] += 1
        else:
            bx2.append(f"#{i+1} {d['id']} {d['no']} {d['장면']} {it}: 후 != 현재 scenes")
    print("X2 통계:", stats)
    # X3: JSONL edit 줄 접두
    lines = [json.loads(x) for x in open(os.path.join(outdir, "generation_batch.jsonl"), encoding="utf-8").read().splitlines()]
    ne = 0
    for d in lines:
        if d["mode"] == "edit":
            ne += 1
            if not d["prompt"].startswith(EDIT_PREFIX) or d["prompt"].count(EDIT_PREFIX) != 1:
                bx3.append(f"{d['custom_id']} edit 접두 없음/중복")
            if d["depends_on"] != [os.path.basename(r)[:-5] for r in d["ref"]] or not d["depends_on"]:
                bx3.append(f"{d['custom_id']} depends_on != ref")
        else:
            if EDIT_PREFIX in d["prompt"] or d["depends_on"] != []:
                bx3.append(f"{d['custom_id']} generate 줄에 접두/depends_on")
    if ne != 8:
        bx3.append(f"edit 줄 수 {ne} != 8")
    ids_all = {d["custom_id"] for d in lines}
    for d in lines:
        for dep in d["depends_on"]:
            if dep not in ids_all:
                bx3.append(f"{d['custom_id']} depends_on {dep} 없음")


def check_xref(bad, out):
    """장면표 <-> 생성목록 시트 <-> CSV <-> JSONL(custom_id, path) 장면 ID·파일 경로(+프롬프트) 전수 대조."""
    outdir = os.path.dirname(TARGET)
    exp = []
    for r in out[1:]:
        m = re.fullmatch(r"장면(\d+)", r[2])
        sid = f"LifeStory-{r[0]}-F{int(m.group(1)):02d}" if m else f"?{r[0]}_{r[2]}"
        exp.append((sid, f"images/{r[0]}/{sid}.webp", r[4]))
    try:
        gl = rows(TARGET, "생성목록")[1:]
    except KeyError:
        bad.append("생성목록 시트 없음")
        return
    cr = list(csv.reader(open(os.path.join(outdir, "생성목록.csv"), encoding="utf-8-sig", newline="")))[1:]
    jl = [json.loads(x) for x in open(os.path.join(outdir, "generation_batch.jsonl"), encoding="utf-8").read().splitlines()]
    n = len(exp)
    if not (len(gl) == len(cr) == len(jl) == n == 3232):
        bad.append(f"행 수 장면표 {n} 시트 {len(gl)} CSV {len(cr)} JSONL {len(jl)}")
        return
    ok = {"시트": 0, "CSV": 0, "JSONL": 0}
    for i, (sid, path, prm) in enumerate(exp):
        g, c, j = gl[i], cr[i], jl[i]
        if (g[3][:-5], g[4] + g[3], g[5]) == (sid, path, prm):
            ok["시트"] += 1
        else:
            bad.append(f"시트 {sid}")
        if (c[3][:-5], c[4] + c[3], c[5]) == (sid, path, prm):
            ok["CSV"] += 1
        else:
            bad.append(f"CSV {sid}")
        pj = j["prompt"][len(EDIT_PREFIX):] if j["mode"] == "edit" and j["prompt"].startswith(EDIT_PREFIX) else j["prompt"]
        if (j["custom_id"], j["path"], pj) == (sid, path, prm):
            ok["JSONL"] += 1
        else:
            bad.append(f"JSONL {sid}")
    print(f"XREF 전수 대조(장면 ID·경로·프롬프트) 일치: 시트 {ok['시트']}/{n}, CSV {ok['CSV']}/{n}, JSONL {ok['JSONL']}/{n}")


if __name__ == "__main__":
    main()

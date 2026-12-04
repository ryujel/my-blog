#!/usr/bin/env python3 -I
"""B validate (spec 개정 v4): V1~V14 + 전수 일치. 위반 있으면 종료코드 1."""
import csv, json, os, re, sys
import openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "source", "korlec_354.xlsx")
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "out", "korlec_354_v2.xlsx")
SCENES = os.path.join(BASE, "work", "scenes.json")
QRE = re.compile("[“”\"'‘’]")
TAIL = ("가로 16:9, 따뜻한 수채화풍 생활한국어 교재 삽화, 깨끗한 윤곽, 글자·말풍선·워터마크 없는 그림이에요. "
        "종이·화면·간판·표지판은 무늬 없는 빈 면으로 그려요. "
        "한 장면만, 핵심 행동은 화면 중앙에 두고 상단 10%와 하단 25%에는 중요한 인물·소품을 두지 않고 배경만 이어지게 해요.")
SKEL = re.compile(r"^장소: (?P<place>.+?)\. 등장인물: (?P<cast>.+?)\. 소품: (?P<props>.+?)\. 장면: (?P<action>.+?\.) (?P<tail>가로 16:9.*)$")
FORBID = ["한 위치", "해당 행동이 일어나는 장소", "장면에 실제로 필요한 소품", "배경과 소품은", "앞 장면"]
LMIN, LMAX = 200, 450
FNAME = re.compile(r"^\d{4}-\d{2}_\d{2}(_r\d+)?$")
PLACE_BAD = re.compile(r"[가-힣](와|과) [가-힣]|후반|전반|장면|및 |또는|/")
PILOT = "1033-00"
HEAD = ("순번", "no", "장면", "파일명", "폴더", "프롬프트", "상태", "비고")


def norm_action(s):
    return re.sub(r"\s+", " ", s).strip().rstrip(".").strip() + "."


def rows(path, sheet="장면표"):
    ws = openpyxl.load_workbook(path)[sheet]
    return [tuple(c.value for c in r) for r in ws.iter_rows()]


def main():
    V = {f"V{i}": [] for i in range(1, 15)}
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
    if [n for n in wbt.sheetnames if n != "생성목록"] != openpyxl.load_workbook(SRC).sheetnames:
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
        for k in ["16:9", "글자·말풍선·워터마크 없는", "상단 10%", "하단 25%"]:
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
        elif PLACE_BAD.search(pl):
            V["V13"].append(f"{tag} place 복합 의심: {pl}")
        # V14
        if re.search(r"\d", sc["action"]) or QRE.search(sc["action"]):
            V["V14"].append(f"{tag} action 숫자/따옴표")
        # 전체 프롬프트 숫자(고정 문구·roster 제외)
        body = p.replace(TAIL, "")
        for n in cast:
            body = body.replace(u["roster"].get(n, ""), "")
        if re.search(r"\d", body):
            V["V14"].append(f"{tag} 프롬프트 본문 숫자")
    check_v12(V["V12"], out, scenes)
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
        stem = fn[:-4] if isinstance(fn, str) and fn.endswith(".png") else str(fn)
        if (no, sc, pr) != (s[0], s[2], s[4]) or seq != i:
            bad.append(f"행{i} 장면표 대응 불일치")
        if not FNAME.match(stem):
            bad.append(f"{fn} 정규식 불일치")
        if stem in names:
            bad.append(f"{fn} 중복")
        names.add(stem)
        if folder != f"images/{no}/" or not stem.startswith(f"{no}_"):
            bad.append(f"{fn} 폴더/no 불일치")
        m = re.fullmatch(r"장면(\d+)", sc)
        if not m or stem != f"{no}_{int(m.group(1)):02d}":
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
    keys = {"custom_id", "prompt", "size", "path", "mode", "ref", "pilot"}
    for r, ln in zip(body, lines):
        d = json.loads(ln)
        no, sc = r[1], r[2]
        mode, ref, pilot = "generate", [], False
        if no == PILOT:
            pilot = True
            if sc != "장면1":
                mode, ref = "edit", [f"images/{PILOT}/{PILOT}_01.png"]
        if set(d) != keys or d["custom_id"] != r[3][:-4] or d["prompt"] != r[5] or d["size"] != "1536x1024" \
                or d["path"] != r[4] + r[3] or d["mode"] != mode or d["ref"] != ref or d["pilot"] is not pilot:
            bad.append(f"JSONL 불일치 {r[3]}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3 -I
"""W6 validate: spec V1~V11 검사. 위반 있으면 종료코드 1."""
import csv, json, os, re, sys
import openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "source", "korlec_354.xlsx")
TARGET = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "out", "korlec_354_v2.xlsx")
CARDS = os.path.join(BASE, "work", "cards.json")
QUOTES = "“”\"'‘’"
PREV = "앞 장면과 같은 인물·옷·장소를 이어서 그려요."
TAIL = ("가로 16:9, 따뜻한 수채화풍 생활한국어 교재 삽화, 깨끗한 윤곽으로 그려요. "
        "그림에는 글자, 자막, 말풍선, 워터마크를 넣지 않고, 종이·화면·간판에도 읽을 수 있는 글자나 숫자를 쓰지 않고 빈 면으로 그려요. "
        "한 장면만, 핵심 행동은 화면 중앙에 두고 하단 20%는 자막을 넣을 수 있게 비워 둬요.")
FORBID = ["한 위치", "해당 행동이 일어나는 장소", "장면에 실제로 필요한 소품", "배경과 소품은"]
LMIN, LMAX = 200, 450


def sq(s):
    return re.sub("[" + re.escape(QUOTES) + "]", "", s)


def rows(path, sheet="장면표"):
    ws = openpyxl.load_workbook(path)[sheet]
    return [tuple(c.value for c in r) for r in ws.iter_rows()]


def check_v12(bad, out, outdir):
    """V12: 생성목록 시트·CSV·JSONL 검증."""
    pat = re.compile(r"^\d{4}-00_\d{2}$")
    try:
        gl = rows(TARGET, "생성목록")
    except KeyError:
        bad.append("생성목록 시트 없음")
        return
    body = gl[1:]
    if gl[0] != ("순번", "no", "장면", "파일명", "폴더", "프롬프트", "상태", "비고"):
        bad.append("생성목록 헤더 불일치")
    if len(body) != 3232:
        bad.append(f"생성목록 행 수 {len(body)}")
    names, per = set(), {}
    for i, (r, s) in enumerate(zip(body, out[1:]), 1):
        seq, no, sc, fn, folder, pr, st, memo = r
        stem = fn[:-4] if isinstance(fn, str) and fn.endswith(".png") else str(fn)
        if (no, sc, pr) != (s[0], s[2], s[4]) or seq != i:
            bad.append(f"행{i} 장면표 대응 불일치")
        if not pat.match(stem):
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
        per.setdefault(no, []).append(int(stem[-2:]) if pat.match(stem) else -1)
    for no, ns in per.items():
        if ns != list(range(1, len(ns) + 1)):
            bad.append(f"{no} NN 연속 아님")
    if len(per) != 354 or len({r[4] for r in body}) != 354:
        bad.append(f"폴더 수 {len({r[4] for r in body})}")
    # 기존 두 시트 값 불변
    if rows(TARGET, "목차") != rows(SRC, "목차"):
        bad.append("목차 변경")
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
    else:
        lines = open(jp, encoding="utf-8").read().splitlines()
        if len(lines) != 3232:
            bad.append(f"JSONL 줄 수 {len(lines)}")
        else:
            for r, ln in zip(body, lines):
                d = json.loads(ln)
                if set(d) != {"custom_id", "prompt", "size", "path"} or d["custom_id"] != r[3][:-4] \
                        or d["prompt"] != r[5] or d["size"] != "1536x1024" or d["path"] != r[4] + r[3]:
                    bad.append(f"JSONL 불일치 {r[3]}")


def main():
    V = {f"V{i}": [] for i in range(1, 13)}
    cards = json.load(open(CARDS, encoding="utf-8"))
    out = rows(TARGET)
    src = rows(SRC)
    # V8
    if len(out) - 1 != 3232:
        V["V8"].append(f"행 수 {len(out)-1}")
    if out[0] != src[0]:
        V["V8"].append("헤더 불일치")
    if len(out) == len(src):
        for i, (a, b) in enumerate(zip(out, src), 1):
            if a[:4] != b[:4]:
                V["V8"].append(f"행{i} 앞 4컬럼 불일치")
    else:
        V["V8"].append("원본과 행 수 다름")
    if rows(TARGET, "목차") != rows(SRC, "목차"):
        V["V8"].append("목차 시트 불일치")
    tn = openpyxl.load_workbook(TARGET).sheetnames
    if [n for n in tn if n != "생성목록"] != openpyxl.load_workbook(SRC).sheetnames:
        V["V8"].append("시트 구성 불일치")

    seen = {}
    lengths = []
    for i, r in enumerate(out[1:], 2):
        no, _, scene, content, p = r
        tag = f"행{i}({no} {scene})"
        p = p if isinstance(p, str) else ""
        lengths.append(len(p))
        card = cards.get(no)
        dlg = "“" in content or "”" in content
        # V1
        for k in ["16:9", "글자, 자막, 말풍선, 워터마크", "하단 20%"]:
            if k not in p:
                V["V1"].append(f"{tag} '{k}' 없음")
        # V2
        if card is None:
            V["V2"].append(f"{tag} 카드 없음")
        elif dlg:
            d = card.get("dialogue_desc", {}).get(scene)
            if not d or d.rstrip(".") not in p:
                V["V2"].append(f"{tag} dialogue_desc 없음")
        elif sq(content).rstrip(".") + "." not in p and sq(content) not in p:
            V["V2"].append(f"{tag} 내용 없음")
        # V3
        if re.search(r"[{}]|None|nan", p):
            V["V3"].append(tag)
        # V4
        p_nc = p.replace(sq(content).rstrip("."), "")  # 내용 원문에 든 표현은 제외(V2와 충돌 방지)
        for k in FORBID:
            if k in p_nc:
                V["V4"].append(f"{tag} '{k}'")
        # V5
        if card is not None and card["characters_text"].rstrip(".") not in p:
            V["V5"].append(tag)
        # V6
        if not LMIN <= len(p) <= LMAX:
            V["V6"].append(f"{tag} 길이 {len(p)}")
        # V7
        if p in seen:
            V["V7"].append(f"{tag} == {seen[p]}")
        else:
            seen[p] = tag
        # V9
        if "두어요" in p and "둬요" in p:
            V["V9"].append(f"{tag} 둬요/두어요 혼용")
        elif "두어요" in p:
            V["V9"].append(f"{tag} 두어요 사용")
        # V10 / V9 해요체
        if not p.endswith(TAIL):
            V["V10"].append(f"{tag} 고정 문구 불일치")
        else:
            head = p[: -len(TAIL)].rstrip()
            first = scene == "장면1"
            if first and PREV in head:
                V["V10"].append(f"{tag} 장면1에 직전 문장")
            if not first:
                if not head.endswith(PREV):
                    V["V10"].append(f"{tag} 직전 문장 없음")
                else:
                    head = head[: -len(PREV)].rstrip()
            m = re.search(r"\. 지금 그릴 행동: (.+)$", head)
            if not m:
                V["V10"].append(f"{tag} 행동 문장 없음")
            else:
                pre = head[: m.start()] + "."
                if len(re.split(r"(?<=\.) ", pre)) != 3:
                    V["V10"].append(f"{tag} 장소/인물/소품 3문장 아님")
                act = m.group(1)
                if act[-1] not in ".?!" or ".." in act:
                    V["V10"].append(f"{tag} 행동 문장 끝 이상")
                if dlg is False and not act.strip():
                    V["V10"].append(f"{tag} 행동 비어 있음")
                for s in re.split(r"(?<=\.) ", pre)[1:]:  # 장소 문장은 명사구라 제외
                    if not s.rstrip(".").endswith("요"):
                        V["V9"].append(f"{tag} 해요체 아님: {s[-12:]}")
        # 이중 마침표
        if ".." in p:
            V["V10"].append(f"{tag} 마침표 중복")
        # V11
        if re.search("[" + re.escape(QUOTES) + "]", p):
            V["V11"].append(tag)
    check_v12(V["V12"], out, os.path.dirname(TARGET))
    for k, v in V.items():
        print(f"{k}: {len(v)}건")
        for x in v[:10]:
            print("   ", x)
        if len(v) > 10:
            print(f"    ... 외 {len(v)-10}건")
    if lengths:
        print(f"길이 min/max/avg: {min(lengths)}/{max(lengths)}/{sum(lengths)/len(lengths):.1f}")
    total = sum(len(v) for v in V.values())
    print("총 위반", total)
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3 -I
"""B build (spec 개정 v4): scenes_S1~S10 병합 -> scenes.json, 장면표 이미지프롬프트 교체, 생성 양식 산출물 일괄 생성."""
import csv, json, os, re, sys
import openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(BASE, "work")
SRC = os.path.join(BASE, "source", "korlec_354.xlsx")
OUTDIR = os.path.join(BASE, "out")
OUT = os.path.join(OUTDIR, "korlec_354_v2.xlsx")
HEAD = ["순번", "no", "장면", "파일명", "폴더", "프롬프트", "상태", "비고"]
TAIL = ("가로 16:9, 따뜻한 수채화풍 생활한국어 교재 삽화, 깨끗한 윤곽, 글자·말풍선·워터마크 없는 그림이에요. "
        "종이·화면·간판·표지판은 무늬 없는 빈 면으로 그려요. "
        "한 장면만, 핵심 행동은 화면 중앙에 두고 상단 10%와 하단 25%에는 중요한 인물·소품을 두지 않고 배경만 이어지게 해요.")
PILOT_NO = "1033-00"
PILOT_REF = f"images/{PILOT_NO}/{PILOT_NO}_01.png"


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


def main():
    scenes = merge_scenes()
    wb = openpyxl.load_workbook(SRC)
    ws = wb["장면표"]
    recs = []
    for n, row in enumerate(ws.iter_rows(min_row=2), 1):
        no, scene = row[0].value, row[2].value
        p = make_prompt(scenes[no], scenes[no]["scenes"][scene])
        row[4].value = p
        num = int(re.fullmatch(r"장면(\d+)", scene).group(1))
        recs.append([n, no, scene, f"{no}_{num:02d}.png", f"images/{no}/", p, "대기", ""])
    if "생성목록" in wb.sheetnames:
        del wb["생성목록"]
    g = wb.create_sheet("생성목록")
    g.append(HEAD)
    for r in recs:
        g.append(r)
    for col, w in zip("ABCDEFGH", [8, 10, 8, 20, 20, 80, 8, 20]):
        g.column_dimensions[col].width = w
    g.freeze_panes = "A2"
    os.makedirs(OUTDIR, exist_ok=True)
    wb.save(OUT)
    with open(os.path.join(OUTDIR, "생성목록.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(recs)
    with open(os.path.join(OUTDIR, "generation_batch.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in recs:
            d = {"custom_id": r[3][:-4], "prompt": r[5], "size": "1536x1024", "path": r[4] + r[3],
                 "mode": "generate", "ref": [], "pilot": False}
            if r[1] == PILOT_NO:
                d["pilot"] = True
                if r[2] != "장면1":
                    d["mode"], d["ref"] = "edit", [PILOT_REF]
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    print(f"scenes.json 354단원 3232컷 병합, {len(recs)}행 교체 -> {OUT}")


if __name__ == "__main__":
    main()

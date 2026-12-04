#!/usr/bin/env python3 -I
"""W6 build: cards_W1~W5 병합 -> cards.json, 원본 복사 후 이미지프롬프트만 교체."""
import json, os, re, sys
import openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(BASE, "work")
SRC = os.path.join(BASE, "source", "korlec_354.xlsx")
OUT = os.path.join(BASE, "out", "korlec_354_v2.xlsx")
QUOTES = "“”\"'‘’"
PREV = "앞 장면과 같은 인물·옷·장소를 이어서 그려요."
TAIL = ("가로 16:9, 따뜻한 수채화풍 생활한국어 교재 삽화, 깨끗한 윤곽으로 그려요. "
        "그림에는 글자, 자막, 말풍선, 워터마크를 넣지 않고, 종이·화면·간판에도 읽을 수 있는 글자나 숫자를 쓰지 않고 빈 면으로 그려요. "
        "한 장면만, 핵심 행동은 화면 중앙에 두고 하단 20%는 자막을 넣을 수 있게 비워 둬요.")


def strip_quotes(s):
    return re.sub("[" + re.escape(QUOTES) + "]", "", s)


def is_dialogue(content):
    return "“" in content or "”" in content


def clean(s):
    """공백 정리 + 끝 마침표 제거(조립 시 하나만 붙임)."""
    s = re.sub(r"\s+", " ", s).strip()
    return s.rstrip(".").strip()


def end_sentence(s):
    s = re.sub(r"\s+", " ", s).strip()
    return s if s and s[-1] in ".?!" else s + "."


def merge_cards():
    merged = {}
    for i in range(1, 6):
        p = os.path.join(WORK, f"cards_W{i}.json")
        with open(p, encoding="utf-8") as f:
            part = json.load(f)
        for k, v in part.items():
            if k in merged:
                sys.exit(f"오류: 중복 키 {k} (cards_W{i}.json)")
            merged[k] = v
    if len(merged) != 354:
        sys.exit(f"오류: 카드 수 {len(merged)} != 354")
    merged = dict(sorted(merged.items()))
    with open(os.path.join(WORK, "cards.json"), "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=1)
    return merged


def assemble(card, scene, content, first):
    place = card.get("place_by_scene", {}).get(scene) or card["place_text"]
    if is_dialogue(content):
        desc = card.get("dialogue_desc", {}).get(scene)
        if not desc:
            sys.exit(f"오류: dialogue_desc 없음 ({card.get('title')} {scene})")
        action = desc
    else:
        action = strip_quotes(content)
    parts = [clean(place) + ".", clean(card["characters_text"]) + ".", clean(card["props_text"]) + ".",
             "지금 그릴 행동: " + end_sentence(strip_quotes(action))]
    if not first:
        parts.append(PREV)
    parts.append(TAIL)
    text = " ".join(parts)
    return re.sub(r"\.{2,}", ".", text)


def main():
    cards = merge_cards()
    wb = openpyxl.load_workbook(SRC)
    ws = wb["장면표"]
    hdr = [c.value for c in ws[1]]
    assert hdr == ["no", "소제목", "장면", "내용", "이미지프롬프트"], hdr
    n = 0
    for row in ws.iter_rows(min_row=2):
        no, _, scene, content = (row[0].value, row[1].value, row[2].value, row[3].value)
        if no not in cards:
            sys.exit(f"오류: 카드 없음 {no}")
        row[4].value = assemble(cards[no], scene, content, scene == "장면1")
        n += 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print(f"cards.json 354개, 행 {n}개 교체 -> {OUT}")


if __name__ == "__main__":
    main()

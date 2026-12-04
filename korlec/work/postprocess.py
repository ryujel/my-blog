#!/usr/bin/env python3 -I
"""후처리: 1536x1024 PNG -> 중앙 1536x864 크롭 -> 1920x1080 리사이즈. (spec 개정 v6, 크롭 기준 U4)
사용법:
  python3 -I postprocess.py 입력.png 출력.png     # 변환(+ 상·하 여백 점검 결과 출력)
  python3 -I postprocess.py --check 이미지.png ... # 점검만(1920x1080 최종본 또는 1536x1024 원본)
점검 기준(두 가지를 모두 보고, 둘 다 거의 단색/저분산이어야 통과):
  원본 기준(1536x1024): 상단 17%(174px)·하단 25%(256px). 프롬프트의 "상단 17%와 하단 25%"에 대응.
  최종 기준(1920x1080): 상단 10%(108px)·하단 20%(216px, 자막 공간).
중앙 크롭이 위·아래 80px씩 자르므로 원본 상단 17%·하단 25%는 최종 상단 약 10%·하단 약 20%에 해당한다.
원본 입력은 원본 영역을 그대로, 최종본 입력은 같은 영역을 최종 좌표로 환산(상단 약 117px·하단 약 220px)해 점검한다.
"""
import sys

try:
    from PIL import Image, ImageStat
except ImportError:
    sys.exit("Pillow가 필요해요. 설치: pip install Pillow")

SRC_W, SRC_H = 1536, 1024
CROP_H = 864                 # 1536:864 = 16:9
CROP_TOP = (SRC_H - CROP_H) // 2  # 80 (위·아래 각각 잘리는 픽셀)
OUT_W, OUT_H = 1920, 1080
# 최종(1920x1080) 기준
BOTTOM_RATIO = 0.20          # 최종 하단 20% = 216px (자막 공간)
TOP_RATIO = 0.10             # 최종 상단 10% = 108px
# 원본(1536x1024) 기준(프롬프트의 "상단 17%와 하단 25%")
SRC_TOP_RATIO = 0.17         # 174px
SRC_BOTTOM_RATIO = 0.25      # 256px
STD_LIMIT = 28.0             # 밝기 표준편차가 이 값 이하면 저분산(통과)
EDGE_LIMIT = 0.06            # 강한 가장자리 픽셀 비율이 이 값 이하면 통과


def crop_resize(im):
    im = im.convert("RGB")
    if im.size != (SRC_W, SRC_H):
        raise ValueError(f"입력 크기는 {SRC_W}x{SRC_H}여야 해요(현재 {im.size[0]}x{im.size[1]})")
    return im.crop((0, CROP_TOP, SRC_W, CROP_TOP + CROP_H)).resize((OUT_W, OUT_H), Image.LANCZOS)


def _measure(im, box):
    band = im.crop(box).convert("L")
    std = ImageStat.Stat(band).stddev[0]
    px = band.load()
    bw, bh = band.size
    step = 2
    strong = total = 0
    for y in range(0, bh - step, step):
        for x in range(0, bw - step, step):
            total += 1
            if abs(px[x, y] - px[x + step, y]) > 40 or abs(px[x, y] - px[x, y + step]) > 40:
                strong += 1
    edge = strong / total if total else 0.0
    return (std <= STD_LIMIT and edge <= EDGE_LIMIT), std, edge


def check_all(im):
    """상·하 여백 간이 점검. 반환: [(라벨, 통과, std, edge), ...] (원본 기준 2개 + 최종 기준 2개)."""
    im = im.convert("RGB")
    w, h = im.size
    res = []
    if (w, h) == (SRC_W, SRC_H):
        src = im
        fin = crop_resize(im)
    elif (w, h) == (OUT_W, OUT_H):
        src = None
        fin = im
    else:
        raise ValueError(f"크기는 {SRC_W}x{SRC_H} 또는 {OUT_W}x{OUT_H}여야 해요(현재 {w}x{h})")
    if src is not None:
        res.append(("원본 상단17%", *_measure(src, (0, 0, SRC_W, int(SRC_H * SRC_TOP_RATIO)))))
        res.append(("원본 하단25%", *_measure(src, (0, SRC_H - int(SRC_H * SRC_BOTTOM_RATIO), SRC_W, SRC_H))))
    else:
        # 최종본: 원본 상단 17%/하단 25% 중 크롭에 남은 부분을 최종 좌표로 환산
        k = OUT_H / CROP_H
        t = round((int(SRC_H * SRC_TOP_RATIO) - CROP_TOP) * k)
        b = round((int(SRC_H * SRC_BOTTOM_RATIO) - CROP_TOP) * k)
        res.append((f"원본환산 상단17%(최종 {t}px)", *_measure(fin, (0, 0, OUT_W, t))))
        res.append((f"원본환산 하단25%(최종 {b}px)", *_measure(fin, (0, OUT_H - b, OUT_W, OUT_H))))
    res.append(("최종 상단10%", *_measure(fin, (0, 0, OUT_W, int(OUT_H * TOP_RATIO)))))
    res.append(("최종 하단20%", *_measure(fin, (0, int(OUT_H * (1 - BOTTOM_RATIO)), OUT_W, OUT_H))))
    return res


def check_bottom(im):
    """최종 하단 20% 간이 점검(호환용). (통과, std, edge)"""
    return check_all(im)[3][1:]


def check_top(im):
    """최종 상단 10% 간이 점검(호환용). (통과, std, edge)"""
    return check_all(im)[2][1:]


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--check":
        bad = 0
        for p in argv[1:]:
            for label, ok, std, edge in check_all(Image.open(p)):
                print(f"{'OK  ' if ok else 'WARN'} {p} {label} std={std:.1f} edge={edge:.3f}")
                bad += not ok
        return 1 if bad else 0
    if len(argv) != 2:
        print(__doc__)
        return 2
    src_im = Image.open(argv[0])
    out = crop_resize(src_im)
    out.save(argv[1], "PNG")
    parts = [f"{label} {'OK' if ok else 'WARN'} std={std:.1f} edge={edge:.3f}"
             for label, ok, std, edge in check_all(src_im)]
    print(f"저장 {argv[1]} {out.size[0]}x{out.size[1]} / " + " / ".join(parts))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3 -I
"""후처리: 1536x1024 PNG -> 중앙 1536x864 크롭 -> 1920x1080 리사이즈.
사용법:
  python3 -I postprocess.py 입력.png 출력.png     # 변환(+ 상단 10%·하단 20% 점검 결과 출력)
  python3 -I postprocess.py --check 이미지.png ... # 점검만(1920x1080 최종본 또는 1536x1024 원본), 상·하 모두 보고
하단 20%(최종 216px)와 상단 10%(최종 108px)가 거의 단색/저분산인지 간이 점검한다(자막 공간·여백 확보 여부).
원본(1536x1024)은 먼저 중앙 크롭한 뒤 최종본 기준으로 점검한다.
"""
import sys

try:
    from PIL import Image, ImageStat
except ImportError:
    sys.exit("Pillow가 필요해요. 설치: pip install Pillow")

SRC_W, SRC_H = 1536, 1024
CROP_H = 864                 # 1536:864 = 16:9
OUT_W, OUT_H = 1920, 1080
BOTTOM_RATIO = 0.20          # 최종 하단 20% = 216px
TOP_RATIO = 0.10             # 최종 상단 10% = 108px
STD_LIMIT = 28.0             # 밝기 표준편차가 이 값 이하면 저분산(통과)
EDGE_LIMIT = 0.06            # 강한 가장자리 픽셀 비율이 이 값 이하면 통과


def crop_resize(im):
    im = im.convert("RGB")
    if im.size != (SRC_W, SRC_H):
        raise ValueError(f"입력 크기는 {SRC_W}x{SRC_H}여야 해요(현재 {im.size[0]}x{im.size[1]})")
    top = (SRC_H - CROP_H) // 2  # 80
    return im.crop((0, top, SRC_W, top + CROP_H)).resize((OUT_W, OUT_H), Image.LANCZOS)


def _check_band(im, top):
    """상단(top=True) 10% 또는 하단 20% 간이 점검. (통과 여부, 밝기 표준편차, 가장자리 비율) 반환."""
    im = im.convert("RGB")
    w, h = im.size
    if (w, h) == (SRC_W, SRC_H):  # 원본이면 크롭 후 기준으로 점검
        im = crop_resize(im)
        w, h = im.size
    if top:
        box = (0, 0, w, int(h * TOP_RATIO))
    else:
        box = (0, int(h * (1 - BOTTOM_RATIO)), w, h)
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


def check_bottom(im):
    """하단 20% 간이 점검."""
    return _check_band(im, top=False)


def check_top(im):
    """상단 10% 간이 점검."""
    return _check_band(im, top=True)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--check":
        bad = 0
        for p in argv[1:]:
            im = Image.open(p)
            ok_b, std_b, edge_b = check_bottom(im)
            ok_t, std_t, edge_t = check_top(im)
            print(f"{'OK  ' if ok_b else 'WARN'} {p} 하단20% std={std_b:.1f} edge={edge_b:.3f}")
            print(f"{'OK  ' if ok_t else 'WARN'} {p} 상단10% std={std_t:.1f} edge={edge_t:.3f}")
            bad += (not ok_b) or (not ok_t)
        return 1 if bad else 0
    if len(argv) != 2:
        print(__doc__)
        return 2
    out = crop_resize(Image.open(argv[0]))
    out.save(argv[1], "PNG")
    ok, std, edge = check_bottom(out)
    ok_t, std_t, edge_t = check_top(out)
    print(f"저장 {argv[1]} {out.size[0]}x{out.size[1]} / 하단20% {'OK' if ok else 'WARN(자막 공간 부족 가능)'} std={std:.1f} edge={edge:.3f}"
          f" / 상단10% {'OK' if ok_t else 'WARN(상단 여백 부족 가능)'} std={std_t:.1f} edge={edge_t:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

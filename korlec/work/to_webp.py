"""png 원본 -> 손실압축 webp 변환 (이미지마다 화질 손실이 눈에 띄지 않는 가장 낮은 quality 탐색).

사용:  python3 -I work/to_webp.py 입력(파일|폴더) 출력폴더 [--ssim 0.985] [--min-q 60] [--max-q 98] [--sample N] [--report out.csv]
- 폴더 입력은 하위 폴더 구조(images/{no}/...)를 그대로 유지하고 확장자만 .webp로 바꾼다.
- 이미지마다 이분 탐색으로 SSIM(밝기 기준) >= --ssim 을 만족하는 최소 quality를 찾는다. 못 찾으면 --max-q 사용.
- --sample N: 앞쪽부터가 아니라 고르게 N장만 변환해 품질/용량 추정(전체 돌리기 전 목표값 확인용).
- 원본 png는 수정·삭제하지 않는다. Pillow, numpy 필요.
"""
import argparse, csv, os, sys
import numpy as np
from PIL import Image

def _box(a, k):
    c = np.cumsum(np.cumsum(np.pad(a, ((1, 0), (1, 0))), 0), 1)
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)

def ssim(x, y, k=7):
    x = x.astype(np.float64); y = y.astype(np.float64)
    mx, my = _box(x, k), _box(y, k)
    vx, vy = _box(x * x, k) - mx * mx, _box(y * y, k) - my * my
    cxy = _box(x * y, k) - mx * my
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    return float(np.mean(((2 * mx * my + c1) * (2 * cxy + c2)) / ((mx * mx + my * my + c1) * (vx + vy + c2))))

def luma(im):
    return np.asarray(im.convert("L"))

def encode(im, q, path):
    im.save(path, "WEBP", quality=q, method=6)

def convert(src, dst, target, lo, hi):
    im = Image.open(src)
    im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") and "transparency" in im.info or im.mode == "RGBA" else "RGB")
    ref = luma(im)
    best, bq = None, hi
    a, b = lo, hi
    while a <= b:
        m = (a + b) // 2
        encode(im, m, dst)
        s = ssim(ref, luma(Image.open(dst)))
        if s >= target:
            best, bq, b = s, m, m - 1
        else:
            a = m + 1
    encode(im, bq, dst)
    if best is None:
        best = ssim(ref, luma(Image.open(dst)))
    return bq, best

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--ssim", type=float, default=0.985)
    ap.add_argument("--min-q", type=int, default=60); ap.add_argument("--max-q", type=int, default=98)
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--report", default="")
    o = ap.parse_args()
    if os.path.isdir(o.src):
        fl = sorted(os.path.join(r, f) for r, _, fs in os.walk(o.src) for f in fs if f.lower().endswith(".png"))
        base = o.src
    else:
        fl, base = [o.src], os.path.dirname(o.src) or "."
    if o.sample and o.sample < len(fl):
        step = len(fl) / o.sample
        fl = [fl[int(i * step)] for i in range(o.sample)]
    rows, tin, tout = [], 0, 0
    for i, f in enumerate(fl, 1):
        dst = os.path.join(o.out, os.path.splitext(os.path.relpath(f, base))[0] + ".webp")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        q, s = convert(f, dst, o.ssim, o.min_q, o.max_q)
        a, b = os.path.getsize(f), os.path.getsize(dst)
        tin += a; tout += b
        rows.append([os.path.relpath(f, base), q, round(s, 4), a, b, round(b / a, 3)])
        print(f"[{i}/{len(fl)}] {rows[-1][0]} q={q} ssim={s:.4f} {a//1024}KB -> {b//1024}KB", flush=True)
    if o.report:
        with open(o.report, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh); w.writerow(["파일", "quality", "ssim", "원본바이트", "webp바이트", "비율"]); w.writerows(rows)
    if rows:
        qs = sorted(r[1] for r in rows)
        print(f"합계 {len(rows)}장: {tin/1048576:.1f}MB -> {tout/1048576:.1f}MB ({tout/tin:.1%}), quality 중앙값 {qs[len(qs)//2]} (최소 {qs[0]}, 최대 {qs[-1]})")

if __name__ == "__main__":
    sys.exit(main())

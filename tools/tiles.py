"""写真を少し重ねて 3×3 に分割し、拡大・明るさ補正したタイルとシートを作る（構造を読むための前処理）。

使い方: python3 tools/tiles.py photos/<id>   → photos/<id>/tiles/ に <写真名>_r1c1.png … と <写真名>_sheet.png
"""
import glob, os, sys
from PIL import Image, ImageOps, ImageEnhance, ImageDraw


def enhance(im):
    lut = [int(255 * ((i / 255) ** 0.55)) for i in range(256)] * 3   # 暗い革を持ち上げる
    g = ImageOps.autocontrast(im.convert("RGB").point(lut), cutoff=1)
    return ImageEnhance.Sharpness(g).enhance(1.6)


def tile_photo(src, out_dir, n=3, tile_w=420, overlap=0.08):
    im = Image.open(src).convert("RGB")
    W, H = im.size
    g = ImageOps.grayscale(im)
    bg = sorted(g.get_flattened_data() if hasattr(g, "get_flattened_data") else g.getdata())[int(W * H * 0.9)]
    bb = g.point(lambda v: 255 if v < bg - 18 else 0).getbbox() or (0, 0, W, H)
    bb = (max(0, bb[0] - 6), max(0, bb[1] - 6), min(W, bb[2] + 6), min(H, bb[3] + 6))
    im = im.crop(bb); W, H = im.size
    tw, th = W / n, H / n
    th_px = int(tile_w * th / tw)
    sheet = Image.new("RGB", (n * tile_w + (n - 1) * 6, n * th_px + (n - 1) * 6), "white")
    name = os.path.splitext(os.path.basename(src))[0]
    for r in range(n):
        for c in range(n):
            box = (int(max(0, (c - overlap) * tw)), int(max(0, (r - overlap) * th)),
                   int(min(W, (c + 1 + overlap) * tw)), int(min(H, (r + 1 + overlap) * th)))
            t = enhance(im.crop(box)).resize((tile_w, th_px), Image.LANCZOS)
            ImageDraw.Draw(t).text((6, 4), "%s r%dc%d" % (name, r + 1, c + 1), fill=(255, 40, 40))
            t.save(os.path.join(out_dir, "%s_r%dc%d.png" % (name, r + 1, c + 1)))
            sheet.paste(t, (c * (tile_w + 6), r * (th_px + 6)))
    sheet.save(os.path.join(out_dir, "%s_sheet.png" % name))
    return os.path.join(out_dir, "%s_sheet.png" % name)


def main(photo_dir):
    out = os.path.join(photo_dir, "tiles")
    os.makedirs(out, exist_ok=True)
    srcs = sorted(p for p in glob.glob(os.path.join(photo_dir, "*")) + glob.glob(os.path.join(photo_dir, "detail", "*"))
                  if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
    for s in srcs:
        print(tile_photo(s, out))


if __name__ == "__main__":
    main(sys.argv[1])

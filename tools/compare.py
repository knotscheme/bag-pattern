"""写真と3Dのシルエットを重ねて、ずれを数値で出す。

使い方: python3 tools/compare.py specs/tote01.json
  仕様書の "compare" に、写真と向き（front/back/left/right）の組を書いておく。
出力: output/<id>/比較/ に重ね合わせ画像と結果（比較.json）
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent

RENDER_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [, , html, out, dir] = process.argv;
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 900, height: 900 } });
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.__ready === true, null, { timeout: 90000 });
  await p.addStyleTag({ content: 'header,.bar{display:none!important}' });
  await p.evaluate((d) => window.__silhouette(d, false), dir);
  await p.waitForTimeout(500);
  await (await p.$('canvas')).screenshot({ path: out });
  await p.evaluate((d) => window.__silhouette(d, true), dir);          // 本体だけ（位置合わせ用）
  await p.waitForTimeout(300);
  await (await p.$('canvas')).screenshot({ path: out.replace(/\.png$/, '_body.png') });
  await b.close();
})();
"""


def mask_from_photo(path, margin=32, fill=True, thr=None):
    """背景（画像の縁の色）より margin 以上暗い所を本体とみなす。床の薄い影は除く。
    thr を指定すると、その明るさ未満を本体とする（床に模様や暗いグラデーションがある写真用）。
    fill=False なら持ち手の内側などの抜けを残す（表示用のシルエット）。"""
    g = np.asarray(Image.open(path).convert("L")).astype(int)
    if thr is not None:
        m = g < thr
    else:
        edge = np.concatenate([g[0], g[-1], g[:, 0], g[:, -1]])
        m = g < np.median(edge) - margin
    if fill:
        return fill_holes(m)
    im = Image.fromarray(np.where(m, 0, 255).astype("uint8")).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    im = im.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))    # 細かい点を消して穴をふさぐ
    m = np.asarray(im) < 128
    # 本体につながった部分だけ残す（床のしみなどの離れた点を消す）
    from collections import deque
    H_, W_ = m.shape
    lab = np.zeros_like(m, dtype=np.int32); best, best_n, cur = 0, 0, 0
    for y0, x0 in zip(*np.nonzero(m)):
        if lab[y0, x0]:
            continue
        cur += 1; n = 0; q = deque([(y0, x0)]); lab[y0, x0] = cur
        while q:
            y, x = q.popleft(); n += 1
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < H_ and 0 <= xx < W_ and m[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = cur; q.append((yy, xx))
        if n > best_n:
            best, best_n = cur, n
    return lab == best


def mask_from_render(path):
    g = np.asarray(Image.open(path).convert("L")).astype(int)
    return fill_holes(g < 128)


def fill_holes(m):
    """外側から背景を塗りつぶし、届かなかった穴（ファスナーの光りなど）を本体に含める。"""
    im = Image.fromarray(np.where(m, 0, 255).astype("uint8"))
    im = im.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))  # 細いノイズを消す
    pad = Image.new("L", (im.width + 2, im.height + 2), 255)
    pad.paste(im, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    a = np.asarray(pad)[1:-1, 1:-1]
    return a != 128


def body_box(m):
    """本体の範囲：幅が最大幅の 60% 以上ある行（持ち手の行を除く）。"""
    widths = m.sum(1)
    rows = np.where(widths >= widths.max() * 0.6)[0]
    top, bot = rows.min(), rows.max()
    cols = np.where(m[top:bot + 1].sum(0) >= (bot - top) * 0.5)[0]
    return top, bot, cols.min(), cols.max()


def measures(m):
    top, bot, left, right = body_box(m)
    bh, bw = bot - top, right - left
    ys, xs = np.where(m)
    above = m[:top]
    hx = np.where(above.any(0))[0] if above.any() else np.array([left, right])
    return {
        "本体 高さ/幅": bh / bw,
        "持ち手の高さ（本体高さ比）": (top - ys.min()) / bh,
        "持ち手の外幅（本体幅比）": (hx.max() - hx.min()) / bw if len(hx) else 0,
        "_box": (top, bot, left, right),
    }


def align(src, src_box, dst_shape, dst_box):
    """src を本体の高さと底中央で dst に合わせる。"""
    st, sb, sl, sr = src_box
    dt, db, dl, dr = dst_box
    k = (db - dt) / (sb - st)
    im = Image.fromarray((src * 255).astype("uint8"))
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.NEAREST)
    out = Image.new("L", (dst_shape[1], dst_shape[0]), 0)
    cx_s, cx_d = (sl + sr) / 2 * k, (dl + dr) / 2
    out.paste(im, (round(cx_d - cx_s), round(db - sb * k)))
    return np.asarray(out) > 127


def iou(a, b):
    u = (a | b).sum()
    return (a & b).sum() / u if u else 1.0


def main(spec_path, quiet=False):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    html = ROOT / "output" / spec["id"] / "3D_ビューア.html"
    out = ROOT / "output" / spec["id"] / "比較"
    out.mkdir(parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "r.js"
        js.write_text(RENDER_JS, encoding="utf-8")
        for item in spec["compare"]:
            photo, view = ROOT / item["photo"], item["view"]
            rpng = Path(td) / ("r_%s.png" % view)
            page = html
            if item.get("pose"):   # 持ち手の倒れ方など、写真ごとに違う「ポーズ」だけ上書きして描く
                import copy
                sys.path.insert(0, str(ROOT))
                from engine.viewer3d.build import write_viewer
                sp = copy.deepcopy(spec)
                for path_, v in item["pose"].items():
                    d = sp
                    ks = path_.split(".")
                    for k in ks[:-1]:
                        d = d.setdefault(k, {})
                    d[ks[-1]] = v
                page = Path(td) / ("v_%s.html" % view)
                write_viewer(sp, page)
            subprocess.run(["node", str(js), str(page), str(rpng), view], check=True, capture_output=True, timeout=180)
            pm, rm = mask_from_photo(photo, item.get("margin", 32)), mask_from_render(rpng)
            rb = mask_from_render(str(rpng).replace(".png", "_body.png"))   # 3Dは本体だけの描画から本体の範囲を取る
            ys_, xs_ = np.where(rb)
            mp, mr = measures(pm), measures(rm)
            mr["_box"] = (ys_.min(), ys_.max(), xs_.min(), xs_.max())
            mr["本体 高さ/幅"] = (ys_.max() - ys_.min()) / (xs_.max() - xs_.min())
            mr["持ち手の高さ（本体高さ比）"] = (ys_.min() - np.where(rm)[0].min()) / (ys_.max() - ys_.min())
            ra = align(rm, mr["_box"], pm.shape, mp["_box"])
            t, b_, _, _ = mp["_box"]
            body_rows = np.zeros_like(pm); body_rows[t:b_ + 1] = True
            res = {
                "写真": item["photo"], "向き": view,
                "全体の重なり（IoU）": round(float(iou(pm, ra)), 3),
                "本体の重なり（IoU）": round(float(iou(pm & body_rows, ra & body_rows)), 3),
                "持ち手の重なり（IoU）": round(float(iou(pm & ~body_rows & (np.arange(pm.shape[0])[:, None] < t), ra & ~body_rows & (np.arange(pm.shape[0])[:, None] < t))), 3),
            }
            for k in ("本体 高さ/幅", "持ち手の高さ（本体高さ比）", "持ち手の外幅（本体幅比）"):
                res[k] = {"写真": round(float(mp[k]), 3), "3D": round(float(mr[k]), 3), "差": "%+.0f%%" % ((mr[k] / mp[k] - 1) * 100 if mp[k] else 0)}
            # 重ね合わせ画像：写真（薄く）＋ 写真だけ＝青、3Dだけ＝赤
            base = np.asarray(Image.open(photo).convert("L")).astype(float)
            rgb = np.stack([base * 0.5 + 127] * 3, -1)
            rgb[pm & ~ra] = [40, 110, 230]
            rgb[ra & ~pm] = [230, 60, 40]
            Image.fromarray(rgb.clip(0, 255).astype("uint8")).save(out / ("重ね_%s.png" % view))
            sil = np.full(pm.shape + (3,), 255, dtype=np.uint8)          # 公開用：写真はシルエットだけ
            sil[pm & ra] = [120, 124, 130]; sil[pm & ~ra] = [40, 110, 230]; sil[ra & ~pm] = [230, 60, 40]
            Image.fromarray(sil).save(out / ("重ね_%s_シルエット.png" % view))
            results.append(res)
    score = round(float(np.mean([r["全体の重なり（IoU）"] for r in results])) * 100, 1)
    (out / "比較.json").write_text(json.dumps({"シルエット一致度（%）": score, "結果": results}, ensure_ascii=False, indent=2), encoding="utf-8")
    if not quiet:
        print("シルエット一致度: %.1f%%" % score)
        for r in results:
            print(json.dumps(r, ensure_ascii=False))
    return score


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "specs/tote01.json")

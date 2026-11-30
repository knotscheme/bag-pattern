"""写真と、同じ角度から描いた3Dを横に並べた比較画像を作る（目で見て違いを探す用）。

仕様書の "views" に写真ごとのカメラ位置を書く：{"photo": "...", "camera": [x,y,z], "target": [x,y,z]}
出力: output/<id>/比較/並べて比較.png
"""
import json, subprocess, sys, tempfile
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [, , html, outDir, viewsJson] = process.argv;
  const views = JSON.parse(viewsJson);
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 500, height: 600 } });
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.__ready === true, null, { timeout: 90000 });
  await p.addStyleTag({ content: 'header,.bar{display:none!important}' });
  for (let i = 0; i < views.length; i++) {
    await p.evaluate((o) => { if (window.__setOpen) window.__setOpen(!!o); }, views[i].open || false);
    await p.evaluate(([c, t]) => window.__view(c, t), [views[i].camera, views[i].target]);
    await p.waitForTimeout(800);
    await p.screenshot({ path: outDir + '/v' + i + '.png' });
  }
  await b.close();
})();
"""

def main(spec_path):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    views = spec["views"]
    html = ROOT / "output" / spec["id"] / "3D_ビューア.html"
    out = ROOT / "output" / spec["id"] / "比較"
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "s.js"; js.write_text(JS, encoding="utf-8")
        subprocess.run(["node", str(js), str(html), td, json.dumps(views)], check=True, capture_output=True, timeout=300)
        cols = 2
        rows = (len(views) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 1010, rows * 600), "white")
        sil_sheet = Image.new("RGB", (cols * 1010, rows * 600), "white")
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import compare
        for i, v in enumerate(views):
            src = Image.open(ROOT / v["photo"]).convert("RGB")
            src.thumbnail((500, 600))                      # 縦横比を保って枠に収める
            a = Image.new("RGB", (500, 600), "white"); a.paste(src, ((500 - src.width) // 2, (600 - src.height) // 2))
            b = Image.open(Path(td) / ("v%d.png" % i)).convert("RGB")
            tile = Image.new("RGB", (1010, 600), "white"); tile.paste(a, (0, 0)); tile.paste(b, (510, 0))
            if v.get("sil_poly"):                          # 背景に模様があり明るさで切り分けられない写真は、輪郭を手でなぞった多角形（写真の px）
                pim = Image.new("L", Image.open(ROOT / v["photo"]).size, 0)
                for poly in v["sil_poly"]:
                    ImageDraw.Draw(pim).polygon([tuple(q) for q in poly], fill=255)
                m = np.asarray(pim) > 0
            else:
                m = compare.mask_from_photo(ROOT / v["photo"], fill=False, thr=v.get("sil_thr"))                   # 公開用：写真の部分はシルエットだけ
            sm = Image.fromarray(np.where(m, 40, 245).astype("uint8")).convert("RGB"); sm.thumbnail((500, 600))
            sa = Image.new("RGB", (500, 600), (245, 245, 245)); sa.paste(sm, ((500 - sm.width) // 2, (600 - sm.height) // 2))
            st = Image.new("RGB", (1010, 600), "white"); st.paste(sa, (0, 0)); st.paste(b, (510, 0))
            ImageDraw.Draw(st).text((8, 8), "photo (silhouette)", fill=(200, 0, 0)); ImageDraw.Draw(st).text((518, 8), "3D", fill=(200, 0, 0))
            sil_sheet.paste(st, ((i % cols) * 1010, (i // cols) * 600))
            d = ImageDraw.Draw(tile); d.text((8, 8), Path(v["photo"]).name, fill=(200, 0, 0)); d.text((518, 8), "3D", fill=(200, 0, 0))
            sheet.paste(tile, ((i % cols) * 1010, (i // cols) * 600))
        sheet.save(out / "並べて比較.png")
        sil_sheet.save(out / "並べて比較_シルエット.png")
    print("並べて比較:", out / "並べて比較.png")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "specs/tote01.json")

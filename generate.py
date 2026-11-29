"""使い方: python3 generate.py specs/tote01.json  → output/tote01/ に出力"""
import json
import sys
from pathlib import Path

from engine.templates import build
from engine.render import write_svg, write_pdf, write_mini_pdf, bom
from engine.viewer3d.build import write_viewer, export_glb
from engine.portal import write_portal
from engine.manual import write_manual
from engine.catalog import write_catalog


def _write_pages_index(docs: Path):
    """docs/ にある型の一覧ページ（GitHub Pages のトップ）。"""
    items = []
    for d in sorted(p for p in docs.iterdir() if (p / "index.html").exists()):
        spec_file = Path(__file__).parent / "specs" / (d.name + ".json")
        name = json.loads(spec_file.read_text(encoding="utf-8"))["name"] if spec_file.exists() else d.name
        items.append('<li><a href="%s/">%s</a></li>' % (d.name, name))
    (docs / "index.html").write_text("""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>バッグ型紙 3D</title>
<style>body{margin:0;padding:24px 16px;font-family:system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif;background:#eceef0;color:#1d2127}
h1{font-size:18px;margin:0 0 12px}li{margin:8px 0}a{color:#1d2127}</style></head>
<body><h1>バッグ型紙 3D</h1><ul>%s</ul></body></html>
""" % "\n".join(items), encoding="utf-8")


def main(spec_path):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    pattern = build(spec)
    out = Path(__file__).parent / "output" / spec["id"]
    out.mkdir(parents=True, exist_ok=True)

    md, pdf_lines = bom(pattern)
    (out / "資材表.md").write_text(md, encoding="utf-8")
    w, h = write_svg(pattern, out / "型紙_原寸.svg")
    pages = write_pdf(pattern, out / "型紙_A4分割.pdf", pdf_lines)

    print("出力先:", out)
    for mpages in (2, 3):
        ms, mp = write_mini_pdf(pattern, out / "_tmp.pdf", max_pages=mpages, page_groups=None, expand_qty=True,
                                 exclude=tuple(p.pid for p in pattern.pieces if p.material == "テープ" or max(p.bbox()[2] - p.bbox()[0], p.bbox()[3] - p.bbox()[1]) > 700))
        name = "ミニチュア_全パーツ_縮尺1-%g_A4x%d.pdf" % (round(1 / ms, 2), mp)
        (out / "_tmp.pdf").rename(out / name)
        print("  %s" % name)
    print("  型紙_原寸.svg   %.0f × %.0f mm（Illustrator で編集）" % (w, h))
    print("  型紙_A4分割.pdf 全体図 + 原寸 %d ページ" % pages)
    print("  資材表.md")
    write_viewer(spec, out / "3D_ビューア.html")
    write_viewer(spec, out / "3D_共有ページ.html", artifact=True)   # claude.ai 公開用（保存ボタンなし・ダーク対応）
    ok = export_glb(out / "3D_ビューア.html", out / "3D_モデル.glb", out / "3D_プレビュー.png")
    print("  3D_ビューア.html" + ("  / 3D_モデル.glb / 3D_プレビュー.png" if ok else "（GLB はビューアの保存ボタンから）"))
    # 写真との比較（シルエット一致度・並べた画像）。仕様書に compare / views があるときだけ
    import subprocess as _sp
    if spec.get("compare"):
        _sp.run([sys.executable, str(Path(__file__).parent / "tools" / "compare.py"), spec_path], check=False)
    if spec.get("views"):
        _sp.run([sys.executable, str(Path(__file__).parent / "tools" / "sidebyside.py"), spec_path], check=False)
    docs = Path(__file__).parent / "docs"                                # GitHub Pages：資料と3Dを1ページに
    mh, mp_ = write_manual(pattern, out, docs / spec["id"])
    print("  組み立て説明書.html / .pdf" if mp_.exists() else "  組み立て説明書.html（PDF は作れませんでした）")
    page = write_portal(pattern, out, docs, "https://github.com/knotscheme/bag-pattern")
    write_catalog(Path(__file__).parent)
    print("  公開ページ:", page.relative_to(Path(__file__).parent))
    for name, ok, detail in pattern.checks:
        print("  [%s] %s: %s" % ("OK" if ok else "要確認", name, detail))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "specs/tote01.json")

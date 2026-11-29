"""商品企画リスト（GitHub Pages のトップ）。specs/*.json と各商品の出力から、仕様・状態・ダウンロードを一覧にする。"""
import json
from html import escape as e
from pathlib import Path

DL = [("pattern.svg", "型紙 SVG"), ("pattern_a4.pdf", "型紙 A4"), ("manual.pdf", "組み立て説明書"),
      ("mini_a4x2.pdf", "ミニチュア 1/2.5"), ("mini_a4x3.pdf", "ミニチュア 1/2"), ("model.glb", "3D GLB"), ("bom.md", "資材表")]


def _item(root: Path, spec_path: Path):
    sp = json.loads(spec_path.read_text(encoding="utf-8"))
    pid = sp["id"]
    page = root / "docs" / pid
    if not (page / "index.html").exists():
        return None
    d, plan = sp["dimensions_cm"], sp.get("plan", {})
    out = root / "output" / pid
    score = checks = None
    cj = out / "比較" / "比較.json"
    if cj.exists():
        score = json.loads(cj.read_text(encoding="utf-8")).get("シルエット一致度（%）")
    md = out / "資材表.md"
    if md.exists():
        t = md.read_text(encoding="utf-8")
        ok, ng = t.count("- OK "), t.count("**要確認**")
        checks = (ok, ok + ng)
    files = [(f, lab, (page / "files" / f).stat().st_size) for f, lab in DL if (page / "files" / f).exists()]
    return dict(sp=sp, plan=plan, d=d, score=score, checks=checks, files=files,
                thumb=(pid + "/files/preview.png") if (page / "files" / "preview.png").exists() else None)


def write_catalog(root: Path):
    items = [it for it in (_item(root, p) for p in sorted((root / "specs").glob("*.json")) if not p.name.startswith("_")) if it]
    cards = []
    for it in items:
        sp, plan, d = it["sp"], it["plan"], it["d"]
        size = "幅 %g × 高さ %g × マチ %g mm" % (d["width"] * 10, d["height"] * 10, d["gusset"] * 10)
        rows = [("サイズ", size), ("持ち手", "%g mm" % (d["handle_length"] * 10)) if d.get("handle_length") else
                ("ショルダー", "約 %g〜%g mm" % (sp["parts"]["strap"]["min_mm"], sp["parts"]["strap"]["max_mm"]) if "strap" in sp.get("parts", {}) else "—"),
                ("重量（公称）", "%g g" % d["weight_g"] if d.get("weight_g") else "—"),
                ("素材", plan.get("material", "—")), ("裏地", plan.get("lining", "—")), ("金具", plan.get("hardware", "—"))]
        spec_dl = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (e(k), e(v)) for k, v in rows)
        feats = "".join("<li>%s</li>" % e(f) for f in plan.get("features", []))
        qs = plan.get("open_questions", [])
        badges = []
        if it["checks"]:
            ok, n = it["checks"]
            badges.append('<span class="b %s">整合チェック %d/%d</span>' % ("ok" if ok == n else "ng", ok, n))
        if it["score"] is not None:
            badges.append('<span class="b">写真との一致 %.1f%%</span>' % it["score"])
        if qs:
            badges.append('<span class="b ng">要確認 %d件</span>' % len(qs))
        mb = lambda n: "%.1fMB" % (n / 1e6) if n > 1e6 else "%dKB" % max(1, n // 1000)
        dls = "".join('<a href="%s/files/%s" download>%s<small>%s</small></a>' % (sp["id"], f, e(lab), mb(sz)) for f, lab, sz in it["files"])
        thumb = '<img src="%s" alt="%sの3D" loading="lazy">' % (it["thumb"], e(sp["name"])) if it["thumb"] else '<div class="noimg">画像なし</div>'
        cards.append("""<article class="card">
<a class="th" href="{id}/">{thumb}</a>
<div class="main">
 <div class="top"><span class="cat">{cat}</span><span class="st">{status}</span><span class="pid">{id}</span></div>
 <h2><a href="{id}/">{name}</a></h2>
 <div class="badges">{badges}</div>
 <dl>{spec}</dl>
 {feats}
 {qs}
 <div class="dl">{dls}</div>
 <a class="go" href="{id}/">概要ページを開く →</a>
</div></article>""".format(id=e(sp["id"]), thumb=thumb, cat=e(plan.get("category", "")), status=e(plan.get("status", "")),
                           name=e(sp["name"]), badges="".join(badges), spec=spec_dl,
                           feats=('<ul class="feat">%s</ul>' % feats) if feats else "",
                           qs=('<details><summary>要確認（%d件）</summary><ul>%s</ul></details>' % (len(qs), "".join("<li>%s</li>" % e(q) for q in qs))) if qs else "",
                           dls=dls))
    html = PAGE.format(n=len(items), cards="\n".join(cards) or '<p class="empty">まだ商品がありません。specs/ に仕様書を置いて generate.py を実行してください。</p>')
    (root / "docs" / "index.html").write_text(html, encoding="utf-8")


PAGE = """<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>商品企画リスト</title>
<style>
/* 商品ごとのカード：左にサムネイル、右に仕様・状態・ダウンロード */
:root {{ --bg:#eef0f2; --panel:#fff; --ink:#1b1e22; --muted:#5d6570; --line:#d5d9df; --chip:#f3f4f6; --accent:#8a4b2a;
  --ok:#2f7a4d; --ok-bg:#e3f2e8; --ng:#a4471f; --ng-bg:#f9e6dc; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#17191c; --panel:#202327; --ink:#eceef1; --muted:#a3aab4; --line:#353a41; --chip:#2a2e34;
  --accent:#d39a73; --ok:#7fd1a0; --ok-bg:#1f3428; --ng:#f0a37f; --ng-bg:#3a261d; color-scheme:dark; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.7 "Hiragino Sans","Noto Sans JP",system-ui,sans-serif;
  padding-left:max(16px, env(safe-area-inset-left,0px)); padding-right:max(16px, env(safe-area-inset-right,0px)); }}
.wrap {{ max-width:1080px; margin:0 auto; padding-block:24px 56px; display:grid; gap:16px; }}
h1 {{ font-size:clamp(22px,4vw,28px); margin:0; }} .lead {{ margin:0; color:var(--muted); font-size:13px; }}
a {{ color:var(--accent); }}
.card {{ display:grid; grid-template-columns:240px minmax(0,1fr); gap:18px; background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:16px; }}
@media (max-width:720px) {{ .card {{ grid-template-columns:1fr; }} }}
.th img {{ width:100%; aspect-ratio:4/5; object-fit:cover; border-radius:8px; background:#e4e7ea; display:block; }}
.noimg {{ aspect-ratio:4/5; border-radius:8px; background:var(--chip); display:grid; place-items:center; color:var(--muted); }}
.main {{ display:grid; gap:10px; align-content:start; min-width:0; }}
.top {{ display:flex; flex-wrap:wrap; gap:6px; font-size:12px; }}
.cat, .st, .pid {{ padding:1px 10px; border-radius:999px; background:var(--chip); }}
.st {{ background:var(--ink); color:var(--panel); }} .pid {{ font-family:ui-monospace,Menlo,monospace; color:var(--muted); }}
h2 {{ font-size:19px; margin:0; text-wrap:balance; }} h2 a {{ color:var(--ink); text-decoration:none; }}
.badges {{ display:flex; flex-wrap:wrap; gap:6px; }}
.b {{ font-size:12px; padding:2px 10px; border-radius:4px; background:var(--chip); font-variant-numeric:tabular-nums; }}
.b.ok {{ background:var(--ok-bg); color:var(--ok); }} .b.ng {{ background:var(--ng-bg); color:var(--ng); }}
dl {{ margin:0; display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr)); gap:4px 18px; font-size:13px; }}
dl div {{ display:grid; grid-template-columns:6.5em minmax(0,1fr); gap:8px; border-bottom:1px dashed var(--line); padding-block:3px; }}
dt {{ color:var(--muted); }} dd {{ margin:0; }}
.feat {{ margin:0; padding-left:1.2em; font-size:13px; columns:2 240px; }}
details {{ font-size:13px; }} summary {{ cursor:pointer; color:var(--ng); }}
.dl {{ display:flex; flex-wrap:wrap; gap:6px; }}
.dl a {{ font-size:12px; text-decoration:none; color:var(--ink); border:1px solid var(--line); border-radius:6px; padding:4px 10px; display:inline-flex; gap:6px; align-items:baseline; }}
.dl small {{ color:var(--muted); font-size:11px; }}
.go {{ justify-self:start; font-weight:600; text-decoration:none; }}
a:focus-visible {{ outline:2px solid var(--accent); outline-offset:2px; }}
.empty {{ color:var(--muted); }}
</style></head><body><div class="wrap">
<header><h1>商品企画リスト</h1><p class="lead">{n} 件 ／ 型紙・組み立て説明書・ミニチュア・3D を写真と寸法から生成</p></header>
{cards}
</div></body></html>
"""

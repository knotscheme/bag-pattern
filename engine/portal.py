"""1つのページに 3D・型紙・資材表・整合チェック・縫製手順・読み取った構造・ダウンロードをまとめる（GitHub Pages 用）。"""
import json
import shutil
from html import escape
from pathlib import Path

from .model import Pattern
from .viewer3d.build import spec3d

HERE = Path(__file__).parent

# 公開ページに置くファイル（出力ファイル名 → 公開名）。日本語名は URL で扱いにくいので英数字にする
FILES = [
    ("型紙_原寸.svg", "pattern.svg", "型紙（原寸 SVG）", "Illustrator で開いて編集。原寸・mm"),
    ("型紙_A4分割.pdf", "pattern_a4.pdf", "型紙（A4 分割 PDF）", "全体図＋原寸を A4 に分けて印刷"),
    ("ミニチュア_全パーツ_縮尺1-2.5_A4x2.pdf", "mini_a4x2.pdf", "ミニチュア 1/2.5（A4×2）", "紙で組み立てる試作用。全パーツを枚数分"),
    ("ミニチュア_全パーツ_縮尺1-2_A4x3.pdf", "mini_a4x3.pdf", "ミニチュア 1/2（A4×3）", "同じく縮尺 1/2"),
    ("3D_モデル.glb", "model.glb", "3D モデル（GLB）", "Blender などで開ける"),
    ("資材表.md", "bom.md", "資材表（Markdown）", "パーツ・副資材・手順のテキスト"),
    ("組み立て説明書.pdf", "manual.pdf", "組み立て説明書（A4 PDF）", "工程ごとの指示・部品図・断面図。印刷して工房で使う"),
]

RESEARCH = [
    ("写真と3Dを重ねて、ずれを数値で測る", "商品写真と同じ角度から3Dを描いて輪郭を重ね、再現度を％で出す。どこがずれているかも見える。", []),
    ("写真の中の金具を物差しにして採寸する", "単一画像計測（Single View Metrology）。大きさの決まった物が同じ面に写っていれば実寸を推定できる（参照物を使う計測アプリで ±5mm 程度の報告）。",
     [("Criminisi ほか", "https://www.doi.org/10.1023/A:1026598000963"), ("Single View Metrology in the Wild", "https://par.nsf.gov/servlets/purl/10280013"), ("arXiv 1609.07597", "https://arxiv.org/pdf/1609.07597.pdf")]),
    ("型紙を物理シミュレーションで縫い合わせて3Dにする", "Blender の縫製スプリング（無料）や CLO3D / Marvelous Designer。3D が型紙の結果になり、型紙の検証に使える。",
     [("Blender マニュアル", "https://docs.blender.org/manual/en/5.2/physics/cloth/introduction.html"), ("80.lv 作例", "https://80.lv/articles/making-a-dress-and-a-leather-jacket-in-marvelous-designer/")]),
    ("実物の革をスマホで撮って質感を作る", "フラッシュ撮影とフォトメトリックステレオで、色と凹凸のテクスチャを作る。",
     [("低コストの材質スキャナー", "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12808603/"), ("弱校正フォトメトリックステレオ", "https://export.arxiv.org/pdf/2104.06397")]),
    ("紙の試作で確かめて直す", "紙で組み、実物と比べて寸法と形を直してから革を裁つ。", [("型紙の作り方", "https://www.ne.jp/asahi/tuzie/craft/27kiso/27-11katagami.html")]),
]


def _size(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return max(xs) - min(xs), max(ys) - min(ys)


def write_portal(pattern: Pattern, out_dir: Path, docs_dir: Path, repo_url: str = ""):
    spec = pattern.spec
    page = docs_dir / spec["id"]
    files = page / "files"
    assets = docs_dir / "assets"
    for d in (files, assets):
        d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "viewer3d" / "three_bundle.js", assets / "three_bundle.js")
    shutil.copyfile(HERE / "viewer3d" / "viewer.js", assets / "viewer.js")
    shutil.copyfile(HERE / "viewer3d" / "viewer_pouch.js", assets / "viewer_pouch.js")
    dl = []
    for src, dst, label, note in FILES:
        if (out_dir / src).exists():
            shutil.copyfile(out_dir / src, files / dst)
            size = (files / dst).stat().st_size
            dl.append((dst, label, note, size))
    frag = out_dir / "組み立て説明書_埋め込み.html"
    manual_html = ""
    if frag.exists():
        from .manual import EMBED_CSS
        manual_html = ('<section id="manual"><h2>組み立て説明書 <small>革職人向け・工程ごとの図と断面図'
                       '（<a href="files/manual.pdf">A4 PDF で印刷</a>）</small></h2><style>%s</style>%s</section>'
                       % (EMBED_CSS, frag.read_text(encoding="utf-8")))
    cmp_json = out_dir / "比較" / "比較.json"
    photo_ok = bool(spec.get("publish_photo_comparisons"))           # 既定：写真の部分はシルエットだけ公開
    suffix = "" if photo_ok else "_シルエット"
    cards, score_txt = [], ""
    if cmp_json.exists():
        cj = json.loads(cmp_json.read_text(encoding="utf-8"))
        score_txt = "シルエット一致度 %.1f%%（青＝写真だけ、赤＝3Dだけ、灰＝重なり）" % cj["シルエット一致度（%）"]
        for r in cj["結果"]:
            src = out_dir / "比較" / ("重ね_%s%s.png" % (r["向き"], suffix))
            if src.exists():
                shutil.copyfile(src, files / ("compare_%s.png" % r["向き"]))
            label = {"back": "背面", "front": "正面", "right": "側面（ファスナー）", "left": "側面"}.get(r["向き"], r["向き"])
            rows_ = "".join('<li><span>%s</span><b>写真 %s ／ 3D %s（%s）</b></li>' % (escape(k), r[k]["写真"], r[k]["3D"], r[k]["差"])
                            for k in ("本体 高さ/幅", "持ち手の高さ（本体高さ比）", "持ち手の外幅（本体幅比）"))
            img = ('<img src="files/compare_%s.png" alt="%sの写真と3Dの重ね合わせ" loading="lazy">' % (r["向き"], label)) if src.exists() else ""
            cards.append('<figure>' + img + '<figcaption><h3>%s　全体 %.1f%%</h3>'
                         '<ul class="kv"><li><span>本体の重なり</span><b>%.1f%%</b></li><li><span>持ち手の重なり</span><b>%.1f%%</b></li>%s</ul></figcaption></figure>'
                         % (label, r["全体の重なり（IoU）"] * 100, r["本体の重なり（IoU）"] * 100, r["持ち手の重なり（IoU）"] * 100, rows_))
    sbs = out_dir / "比較" / ("並べて比較%s.png" % suffix)
    sbs_html = ""
    if sbs.exists():
        shutil.copyfile(sbs, files / "side_by_side.png")
        sbs_html = ('<figure class="sbs"><img src="files/side_by_side.png" alt="写真（左）と同じ角度の3D（右）" loading="lazy">'
                    '<figcaption class="hint">左が%s、右が同じ角度から見た3D</figcaption></figure>' % ("写真" if photo_ok else "写真のシルエット（写真そのものは載せていません）"))
    compare_html = ""
    if cards or sbs_html:
        compare_html = ('<section id="compare"><h2>写真との比較 <small>%s</small></h2>%s<div class="cmp">%s</div>%s</section>'
                        % (score_txt, sbs_html, "".join(cards),
                           '<p class="hint">持ち手の倒れ方は写真ごとに違うため、側面は写真に合わせた姿勢で比べています。</p>' if cards else ""))
    preview = out_dir / "3D_完成図.png"            # 説明書用に描いた、操作ボタンの写り込まない完成図
    if not preview.exists():
        preview = out_dir / "3D_プレビュー.png"
    if preview.exists():
        shutil.copyfile(preview, files / "preview.png")

    d, s = spec["dimensions_cm"], spec["settings"]
    # 資材の計算（資材表と同じ式）
    area, rows = {}, []
    for p in pattern.pieces:
        a1 = p.cut_area_cm2()
        area[p.material] = area.get(p.material, 0) + a1 * p.qty
        fw, fh = _size(p.finished); cw, ch = _size(p.cut)
        rows.append((p.name, p.material, p.qty, "%g × %g" % (round(fw, 1), round(fh, 1)), "%g × %g" % (round(cw, 1), round(ch, 1)), a1 * p.qty))
    from .model import estimate_weight
    wtxt, total = estimate_weight(spec, area)
    ok_n = sum(1 for _, ok, _ in pattern.checks if ok)

    e = escape
    chips = "".join('<li><span>%s</span><b>%s</b></li>' % (e(k), e(v)) for k, v in [
        ("幅", "%g mm" % (d["width"] * 10)), ("高さ", "%g mm" % (d["height"] * 10)), ("マチ", "%g mm" % (d["gusset"] * 10)),
        ("持ち手" if "handle_length" in d else "ショルダー", "%g mm" % (d["handle_length"] * 10) if "handle_length" in d
         else ("約 %g〜%g mm" % (spec["parts"]["strap"]["min_mm"], spec["parts"]["strap"]["max_mm"]) if "strap" in spec["parts"] else "—")),
        ("重量（公称）", "%g g" % d["weight_g"] if d.get("weight_g") else "—"),
        ("整合チェック", "%d / %d OK" % (ok_n, len(pattern.checks)))])
    parts = "".join('<tr><td>%s</td><td><span class="mat mat-%s">%s</span></td><td class="n">%d</td><td class="n">%s</td><td class="n">%s</td><td class="n">%.0f</td></tr>'
                    % (e(n), {"表革": "l", "表地": "l", "裏地": "f"}.get(m, "o"), e(m), q, fs, cs, a) for n, m, q, fs, cs, a in rows)
    hw = "".join('<tr><td>%s</td><td class="n">%d</td><td>%s</td><td>%s</td></tr>' % (e(h["name"]), h["qty"], e(h["spec"]), e(h["use"])) for h in pattern.hardware)
    areas = "".join('<li><span>%s</span><b>%.0f cm²</b></li>' % (e(k), v) for k, v in area.items())
    checks = "".join('<li class="%s"><span class="st">%s</span><span>%s</span><span class="dt">%s</span></li>'
                     % ("ok" if ok else "ng", "OK" if ok else "要確認", e(n), e(dt)) for n, ok, dt in pattern.checks)
    steps = "".join("<li>%s</li>" % e(t) for t in pattern.steps)
    conf = {"高": "hi", "中": "mid", "低": "lo"}
    obs = "".join('<li><span class="conf %s">確度 %s</span><div><p>%s</p><small>%s</small></div></li>'
                  % (conf.get(o["confidence"], "mid"), e(o["confidence"]), e(o["item"]), e(o["evidence"])) for o in spec.get("observations", []))
    notes = "".join("<p class=\"note\">%s</p>" % e(t) for t in [spec.get("dimension_notes", ""), spec.get("construction_notes", "")] if t)
    research = "".join('<li><h3>%s</h3><p>%s</p>%s</li>' % (e(t), e(b), ('<p class="src">' + " ・ ".join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (u, e(lb)) for lb, u in links) + "</p>") if links else "")
                       for t, b, links in RESEARCH)

    def mb(n):
        return "%.1f MB" % (n / 1e6) if n > 1e6 else "%d KB" % max(1, n // 1000)
    downloads = "".join('<li><a href="files/%s" download><b>%s</b><span>%s</span><em>%s</em></a></li>' % (f, e(lb), e(nt), mb(sz)) for f, lb, nt, sz in dl)
    settings = "".join('<li><span>%s</span><b>%s</b></li>' % (e(k), e(str(v))) for k, v in s.items())

    html = PAGE.format(
        name=e(spec["name"]), chips=chips, parts=parts, hw=hw, areas=areas, checks=checks, steps=steps, obs=obs, notes=notes,
        research=research, downloads=downloads, settings=settings, compare=compare_html, manual=manual_html,
        ver=__import__("hashlib").md5((HERE / "viewer3d" / ("viewer_pouch.js" if spec.get("template") == "sacoche_fold_pouch" else "viewer.js")).read_bytes()).hexdigest()[:8],
        viewerjs=("viewer_pouch.js" if spec.get("template") == "sacoche_fold_pouch" else "viewer.js"),
        weight=("%s ＝ <b>約 %.0f g</b>" % (e(wtxt), total)) + ("（公称 %g g、差 %+.0f g）" % (d["weight_g"], total - d["weight_g"]) if d.get("weight_g") else ""),
        spec3d=json.dumps(spec3d(spec), ensure_ascii=False),
        repo=('<a href="%s">%s</a>' % (repo_url, e(repo_url))) if repo_url else "",
    )
    (page / "index.html").write_text(html, encoding="utf-8")
    return page / "index.html"


PAGE = """<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{name}｜型紙と3D</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@500;700&family=Noto+Sans+JP:wght@400;500&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* 工房の作業台：左に読む情報、3Dと型紙は全幅。数値は等幅、状態はチップで */
:root {{
  --bg:#eef0f2; --panel:#ffffff; --stage:#e4e7ea; --ink:#1b1e22; --muted:#5d6570; --line:#d5d9df;
  --accent:#8a4b2a; --ok:#2f7a4d; --ok-bg:#e3f2e8; --ng:#a4471f; --ng-bg:#f9e6dc; --chip:#f3f4f6;
  --f-head:"Zen Kaku Gothic New","Hiragino Sans","Noto Sans JP",system-ui,sans-serif;
  --f-body:"Noto Sans JP","Hiragino Sans",system-ui,sans-serif;
  --f-num:"IBM Plex Mono",ui-monospace,Menlo,monospace;
}}
@media (prefers-color-scheme: dark) {{ :root {{
  --bg:#17191c; --panel:#202327; --stage:#c9cdd2; --ink:#eceef1; --muted:#a3aab4; --line:#353a41;
  --accent:#d39a73; --ok:#7fd1a0; --ok-bg:#1f3428; --ng:#f0a37f; --ng-bg:#3a261d; --chip:#2a2e34; color-scheme:dark; }} }}
* {{ box-sizing:border-box; }}
html {{ -webkit-text-size-adjust:100%; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.7 var(--f-body);
  padding-left:max(16px, env(safe-area-inset-left,0px)); padding-right:max(16px, env(safe-area-inset-right,0px)); }}
.wrap {{ max-width:1080px; margin:0 auto; padding-block:20px 64px; display:grid; gap:20px; }}
h1,h2,h3 {{ font-family:var(--f-head); text-wrap:balance; margin:0; }}
h1 {{ font-size:clamp(22px,4vw,30px); }}
h2 {{ font-size:19px; display:flex; align-items:baseline; gap:10px; }}
h2 small {{ font:12px var(--f-body); color:var(--muted); }}
h3 {{ font-size:15px; }}
a {{ color:var(--accent); }}
.eyebrow {{ font-size:12px; letter-spacing:.08em; color:var(--muted); }}
nav {{ position:sticky; top:env(safe-area-inset-top,0px); z-index:5; background:var(--bg); padding-block:8px;
  display:flex; gap:6px; overflow-x:auto; scrollbar-width:none; }}
nav a {{ flex:none; font-size:13px; text-decoration:none; color:var(--ink); background:var(--panel); border:1px solid var(--line);
  border-radius:999px; padding:4px 12px; }}
section {{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:18px; display:grid; gap:14px; min-width:0; scroll-margin-top:56px; }}
.chips {{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:8px; }}
.chips li {{ background:var(--chip); border-radius:8px; padding:8px 12px; display:grid; }}
.chips span {{ font-size:12px; color:var(--muted); }}
.chips b {{ font:500 17px var(--f-num); font-variant-numeric:tabular-nums; }}
#view {{ position:relative; width:100%; aspect-ratio:4/3; max-height:70vh; min-height:320px; background:var(--stage); border-radius:8px; overflow:hidden; }}
#view canvas {{ display:block; touch-action:none; }}
.bar {{ display:flex; flex-wrap:wrap; gap:6px; align-items:center; }}
.bar .sp {{ flex:1; }}
button, .btn {{ font:inherit; font-size:13px; padding:6px 12px; border:1px solid var(--line); background:var(--panel); color:var(--ink);
  border-radius:6px; cursor:pointer; text-decoration:none; }}
button:focus-visible, a:focus-visible, input:focus-visible {{ outline:2px solid var(--accent); outline-offset:2px; }}
button[aria-pressed="true"] {{ background:var(--ink); color:var(--panel); border-color:var(--ink); }}
.hint {{ font-size:12px; color:var(--muted); margin:0; }}
.svgbox {{ overflow:auto; background:#fff; border:1px solid var(--line); border-radius:8px; max-height:75vh; }}
.svgbox img {{ display:block; width:100%; max-width:none; }}
.zoom {{ display:flex; align-items:center; gap:10px; font-size:13px; }}
.zoom input {{ flex:1; max-width:260px; }}
.legend {{ display:flex; flex-wrap:wrap; gap:6px 14px; font-size:12px; color:var(--muted); margin:0; padding:0; list-style:none; }}
.legend i {{ display:inline-block; width:22px; height:0; border-top:2px solid; vertical-align:middle; margin-right:6px; }}
.tbl {{ overflow-x:auto; }}
table {{ border-collapse:collapse; width:100%; font-size:13px; }}
th, td {{ text-align:left; padding:7px 8px; border-bottom:1px solid var(--line); vertical-align:top; }}
th {{ font-weight:500; color:var(--muted); font-size:12px; white-space:nowrap; }}
td.n {{ font-family:var(--f-num); font-variant-numeric:tabular-nums; white-space:nowrap; text-align:right; }}
.mat {{ font-size:11px; padding:1px 8px; border-radius:999px; white-space:nowrap; background:var(--chip); }}
.mat-l {{ background:var(--ink); color:var(--panel); }}
.grid2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr)); gap:20px; }}
.grid2 > * {{ min-width:0; display:grid; gap:10px; align-content:start; }}
.kv {{ list-style:none; margin:0; padding:0; display:grid; gap:4px; font-size:13px; }}
.kv li {{ display:flex; justify-content:space-between; gap:12px; border-bottom:1px dashed var(--line); padding-block:3px; }}
.kv b {{ font:500 13px var(--f-num); font-variant-numeric:tabular-nums; }}
.checks {{ list-style:none; margin:0; padding:0; display:grid; gap:6px; font-size:13px; }}
.checks li {{ display:grid; grid-template-columns:auto 1fr; gap:2px 10px; align-items:baseline; }}
.checks .st {{ font:500 11px var(--f-num); padding:1px 8px; border-radius:4px; grid-row:span 2; }}
.checks .ok .st {{ background:var(--ok-bg); color:var(--ok); }}
.checks .ng .st {{ background:var(--ng-bg); color:var(--ng); }}
.checks .dt {{ grid-column:2; color:var(--muted); font-family:var(--f-num); font-size:12px; }}
ol.steps {{ margin:0; padding-left:1.6em; display:grid; gap:6px; }}
ol.steps li::marker {{ font-family:var(--f-num); color:var(--accent); }}
.obs {{ list-style:none; margin:0; padding:0; display:grid; gap:10px; }}
.obs li {{ display:grid; grid-template-columns:auto 1fr; gap:10px; align-items:start; }}
.obs p {{ margin:0; }} .obs small {{ color:var(--muted); }}
.conf {{ font-size:11px; padding:1px 8px; border-radius:4px; white-space:nowrap; }}
.conf.hi {{ background:var(--ok-bg); color:var(--ok); }} .conf.mid {{ background:var(--chip); color:var(--muted); }} .conf.lo {{ background:var(--ng-bg); color:var(--ng); }}
.note {{ margin:0; font-size:13px; padding:10px 12px; border-left:3px solid var(--accent); background:var(--chip); border-radius:0 6px 6px 0; }}
.dl {{ list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr)); gap:8px; }}
.dl a {{ display:grid; gap:2px; padding:10px 12px; border:1px solid var(--line); border-radius:8px; text-decoration:none; color:var(--ink); background:var(--panel); }}
.dl span {{ font-size:12px; color:var(--muted); }} .dl em {{ font:normal 11px var(--f-num); color:var(--muted); }}
.research {{ list-style:none; margin:0; padding:0; display:grid; gap:12px; }}
.research p {{ margin:2px 0 0; font-size:13px; }} .research .src {{ font-size:12px; }}
footer {{ font-size:12px; color:var(--muted); }}
.cmp {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr)); gap:16px; }}
.sbs {{ margin:0; overflow-x:auto; }} .sbs img {{ width:100%; min-width:640px; border-radius:8px; border:1px solid var(--line); }}
.cmp figure {{ margin:0; display:grid; gap:8px; min-width:0; }}
.cmp img {{ width:100%; height:auto; border-radius:8px; border:1px solid var(--line); background:#fff; }}
.cmp figcaption {{ display:grid; gap:6px; }}
@media (prefers-reduced-motion: reduce) {{ * {{ scroll-behavior:auto !important; }} }}
</style></head><body>
<div class="wrap">
<header><div class="eyebrow"><a href="../">← 商品企画リスト</a>　革小物の型紙・試作・3D</div><h1>{name}</h1></header>
<nav aria-label="目次"><a href="#d3">3D</a><a href="#compare">写真との比較</a><a href="#pattern">型紙</a><a href="#bom">資材表</a><a href="#checks">チェック・手順</a><a href="#obs">読み取った構造</a><a href="#manual">組み立て説明書</a><a href="#files">ダウンロード</a><a href="#next">再現度を上げるには</a></nav>
<ul class="chips">{chips}</ul>

<section id="d3"><h2>3D <small>ドラッグで回転・ピンチ／ホイールで拡大</small></h2>
<div id="view"></div>
<div class="bar"><span id="views" style="display:contents"></span><span class="sp"></span>
<button id="toggle-rotate" aria-pressed="false">自動回転</button></div>
<p class="hint">寸法は仕様書どおり。ふくらみ・しわ・革の質感は見た目のための演出です。</p></section>

{compare}

<section id="pattern"><h2>型紙 <small>原寸 SVG のプレビュー（Illustrator 用ファイルはダウンロードから）</small></h2>
<div class="zoom"><label for="z">拡大</label><input id="z" type="range" min="100" max="500" value="100" step="10"><output id="zo" for="z">100%</output></div>
<div class="svgbox"><img id="svg" src="files/pattern.svg" alt="型紙の全パーツ（原寸）"></div>
<ul class="legend"><li><i style="border-color:#000"></i>裁断線</li><li><i style="border-color:#1F5FBF;border-top-style:dashed"></i>仕上がり線</li>
<li><i style="border-color:#C0392B;border-top-style:dashed"></i>折り線</li><li><i style="border-color:#8E44AD;border-top-style:dotted"></i>ステッチ</li>
<li><i style="border-color:#D68910;border-top-style:dashed"></i>漉き幅</li><li><i style="border-color:#2E8B57;border-top-style:dashed"></i>付け位置</li><li><i style="border-color:#7A7A7A;border-top-style:dotted"></i>基準線</li></ul></section>

<section id="bom"><h2>資材表</h2>
<div class="tbl"><table><thead><tr><th>パーツ</th><th>素材</th><th>枚数</th><th>仕上がり mm</th><th>裁断 mm</th><th>面積 cm²</th></tr></thead><tbody>{parts}</tbody></table></div>
<div class="grid2">
<div><h3>副資材</h3><div class="tbl"><table><thead><tr><th>品名</th><th>数</th><th>仕様</th><th>用途</th></tr></thead><tbody>{hw}</tbody></table></div></div>
<div><h3>必要面積（ロス含まず）</h3><ul class="kv">{areas}</ul><h3>重量の見積もり</h3><p class="hint">{weight}</p>
<h3>仕立て設定</h3><ul class="kv">{settings}</ul></div></div></section>

<section id="checks"><div class="grid2">
<div><h2>整合チェック</h2><ul class="checks">{checks}</ul></div>
<div><h2>縫製手順 <small>案</small></h2><ol class="steps">{steps}</ol></div></div></section>

<section id="obs"><h2>写真から読み取った構造</h2>{notes}<ul class="obs">{obs}</ul></section>

{manual}

<section id="files"><h2>ダウンロード</h2><ul class="dl">{downloads}</ul>
<p class="hint">ミニチュアは「実際のサイズ」（拡大縮小なし）で印刷。各ページ右上のバーで縮尺を確認できます。</p></section>

<section id="next"><h2>再現度を上げるには <small>調査メモ</small></h2><ul class="research">{research}</ul></section>
<footer>{repo}</footer>
</div>
<script>window.SPEC3D = {spec3d};</script>
<script src="../assets/three_bundle.js?v={ver}"></script>
<script src="../assets/{viewerjs}?v={ver}"></script>
<script>
(function () {{
  var z = document.getElementById('z'), zo = document.getElementById('zo'), img = document.getElementById('svg');
  z.addEventListener('input', function () {{ img.style.width = z.value + '%'; zo.textContent = z.value + '%'; }});
}})();
</script>
</body></html>
"""

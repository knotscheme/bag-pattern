"""型紙の仕様から 3D ビューア（単体で開ける HTML）と GLB を出力する。"""
import base64
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).parent


VIEWER_JS = {"pouch": "viewer_pouch.js", "dopp": "viewer_dopp.js", "wallet": "viewer_wallet.js"}      # 3D の種類 → ビューアのスクリプト
TEMPLATE_VIEWER = {"sacoche_fold_pouch": "viewer_pouch.js", "dopp_kit": "viewer_dopp.js", "card_wallet_spring": "viewer_wallet.js"}


def spec3d(spec: dict) -> dict:
    d, s, P = spec["dimensions_cm"], spec["settings"], spec["parts"]
    if spec.get("template") == "dopp_kit":
        zp, hd, ip, lp = P["zip_panel"], P["handle"], P["inner_pocket"], P["inner_loop"]
        return {"kind": "dopp", "id": spec["id"], "name": spec["name"],
                "W": d["width"] * 10, "H": d["height"] * 10, "D": d["gusset"] * 10, "R": spec.get("look3d", {}).get("edge_radius_mm", s.get("corner_radius_mm", 12)),
                "color": spec.get("look3d", {}).get("color", "#1e1f21"),
                "band": zp["band_mm"], "zipW": zp["zip_mm"],
                "handleW": hd["width_mm"], "handleOut": hd["loop_out_mm"], "handleBottom": hd["from_bottom_mm"],
                "pocketW": ip["opening_mm"], "pocketFromTop": ip["from_top_mm"],
                "loopW": lp["width_mm"], "loopL": lp["length_mm"], "loopTop": lp["from_top_mm"]}
    if spec.get("template") == "card_wallet_spring":
        o, cp, cn, sp_, sn = P["outer"], P["card_pocket"], P["coin_pocket"], P["spring"], P["snaps"]
        return {"kind": "wallet", "id": spec["id"], "name": spec["name"],
                "W": d["width"] * 10, "H": d["height"] * 10, "D": d["gusset"] * 10, "t": s.get("leather_thickness_mm", 1.4),
                "color": spec.get("look3d", {}).get("color", "#5d7d3a"),
                "leaf": o["leaf_mm"], "foldL": o["fold_left_mm"], "foldR": o["fold_right_mm"], "flap": o["flap_mm"],
                "rc": o["corner_mm"], "rf": o["flap_corner_mm"], "st": s["stitch_inset_mm"],
                "pocketH": cp["height_mm"], "notchW": cp["notch_w_mm"], "notchD": cp["notch_d_mm"],
                "channel": cn["channel_mm"], "openEnds": cn["open_ends_mm"], "bulge": cn["bulge_mm"],
                "springW": sp_["width_mm"], "springL": sp_["length_mm"], "channelLen": cn.get("channel_len_mm", 84), "snapEdge": sn["from_flap_edge_mm"], "snapTop": sn["from_top_mm"], "snapCap": sn["cap_mm"]}
    if spec.get("template") == "sacoche_fold_pouch":
        fl = P["flap"]
        return {"kind": "pouch", "id": spec["id"], "name": spec["name"],
                "W": d["width"] * 10, "H": d["height"] * 10, "D": P.get("layers", {}).get("pouch_mm", d["gusset"] * 10),
                "FT": P.get("layers", {}).get("flap_mm", 6), "DT": d["gusset"] * 10,
                "color": spec.get("look3d", {}).get("color", "#202124"),
                "fpTop": P["front_pocket"]["from_top_mm"], "fpW": P["front_pocket"]["opening_mm"],
                "slipTops": P["slip_pockets"]["tops_mm"], "band": P["slip_pockets"]["band_mm"], "magnet": P["magnet"]["d_mm"],
                "backPocket": fl["back_pocket_from_top_mm"], "topBand": fl["top_band_mm"], "hingeBand": fl["hinge_band_mm"],
                "hingeW": P["fold_tape"]["width_mm"], "strapW": P["strap"]["width_mm"], "strapMax": P["strap"]["max_mm"],
                "logoW": P["logo"]["w_mm"], "logoH": P["logo"]["h_mm"], "logoBottom": P["logo"]["from_bottom_mm"]}
    return {
        "id": spec["id"], "name": spec["name"],
        "W": d["width"] * 10, "H": d["height"] * 10, "G": d["gusset"] * 10,
        "thickness": max(s.get("leather_thickness_mm", 1.0), 1.0),
        "stitch": s.get("stitch_inset_mm", 3),
        "flap": s.get("gusset_bottom_flap_mm", 15),
        "facing": s.get("facing_depth_mm", 15),
        "zipLen": P["gusset_zip"]["zipper"]["teeth_length_mm"],
        "zipGap": P["gusset_zip"]["zipper_gap_mm"],
        "stopW": P["gusset_zip"]["stop_tab"]["width_mm"], "stopL": P["gusset_zip"]["stop_tab"]["length_mm"],
        "pocketW": P["inner_pocket"]["opening_mm"], "pocketFromTop": P["inner_pocket"]["from_top_mm"],
        "tabW": P["handle_tab"]["width_mm"], "tabAbove": P["handle_tab"]["above_rim_mm"],
        "tabSewn": P["handle_tab"]["sewn_length_mm"], "tabRatio": P["handle"]["tab_centers_ratio"],
        "handleLen": d["handle_length"] * 10, "flatEnd": P["handle"].get("flat_end_mm", 0),
        "handleR": P["handle"].get("section_t_mm", 10) / 2,
        "handleLean": P["handle"].get("lean_deg", 0),
        "handleW": P["handle"].get("sleeve_diameter_mm", P["handle"].get("section_w_mm", 13)),
        "handleT": P["handle"].get("sleeve_diameter_mm", P["handle"].get("section_t_mm", 10)),
        "sleeveLen": P["handle"].get("sleeve_length_mm"),
        "zipSliders": P["gusset_zip"]["zipper"].get("sliders", 1),
        "bellDrop": P["clochette"].get("hang_drop_mm", 53),
        "finish": spec.get("look3d", {}).get("finish", "matte_grain"),
        "zipSlider": spec.get("look3d", {}).get("zip_slider", "bottom"),
        "gussetFlare": spec.get("look3d", {}).get("gusset_flare_mm", 2.4),
        "bellW": P["clochette"]["width_mm"], "bellH": P["clochette"]["height_mm"],
        "rivetFromBottom": P["clochette"]["rivet_from_bottom_mm"],
    }


PAGE = """<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s 3D</title>
<style>
  :root { --bg:#eceef0; --fg:#1f2328; --muted:#5b6370; --btn:#ffffff; --line:#c9ced6; }
  * { box-sizing:border-box; }
  html,body { margin:0; height:100%%; background:var(--bg); color:var(--fg);
    font-family: system-ui, -apple-system, "Hiragino Sans", "Noto Sans JP", sans-serif; }
  #view { position:fixed; inset:0; background:#dfe2e6; }  /* 3D は暗い色の鞄が見えるよう、ダーク表示でも明るい背景 */
  header { position:fixed; left:16px; top:14px; right:16px; pointer-events:none; }
  h1 { font-size:16px; margin:0 0 2px; font-weight:600; }
  .dim { font-size:12px; color:var(--muted); }
  .bar { position:fixed; left:16px; right:16px; bottom:16px; display:flex; flex-wrap:wrap; gap:6px; }
  button { font:inherit; font-size:12px; padding:6px 10px; border:1px solid var(--line); background:var(--btn);
    border-radius:6px; cursor:pointer; color:var(--fg); }
  button[aria-pressed="true"] { background:#1f2328; color:#fff; }
  .sp { flex:1; }
</style></head><body>
<div id="view"></div>
<header><h1>%(title)s</h1>
<div class="dim">幅 %(W)g × 高さ %(H)g × マチ %(G)g mm ／ ドラッグで回転・ホイールで拡大</div></header>
<div class="bar"><span id="views" style="display:contents"></span><span class="sp"></span>
<button id="toggle-rotate" aria-pressed="false">自動回転</button><button id="save-glb">GLB を保存</button></div>
<script>window.SPEC3D = %(spec)s;</script>
<script>%(three)s</script>
<script>%(viewer)s</script>
</body></html>
"""


ARTIFACT_PAGE = """<title>%(title)s 3D</title>
<meta name="claude:viewport-fit-sides" content="cover">
<style>
  /* 全画面の3Dキャンバス。上に名前と寸法、下に視点ボタン */
  :root { --bg:#eceef0; --fg:#1d2127; --muted:#59616d; --btn:#ffffff; --btn-fg:#1d2127; --line:#c8cdd5; --on:#1d2127; --on-fg:#ffffff; }
  @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
    --bg:#2a2d33; --fg:#eef0f3; --muted:#a7adb7; --btn:#363a41; --btn-fg:#eef0f3; --line:#4a4f58; --on:#eef0f3; --on-fg:#1d2127; color-scheme: dark } }
  :root[data-theme="dark"] { --bg:#2a2d33; --fg:#eef0f3; --muted:#a7adb7; --btn:#363a41; --btn-fg:#eef0f3; --line:#4a4f58; --on:#eef0f3; --on-fg:#1d2127; color-scheme: dark }
  html, body { height:100%%; }
  body { background:var(--bg); color:var(--fg); font-family: system-ui, -apple-system, "Hiragino Sans", "Noto Sans JP", sans-serif; }
  #view { position:fixed; inset:0; background:#dfe2e6; }  /* 3D は暗い色の鞄が見えるよう、ダーク表示でも明るい背景 */
  #view canvas { display:block; touch-action:none; }
  header { position:fixed; top:calc(env(safe-area-inset-top, 0px) + 14px);
    left:max(16px, env(safe-area-inset-left, 0px)); right:max(16px, env(safe-area-inset-right, 0px)); pointer-events:none; }
  h1 { font-size:16px; margin:0 0 4px; font-weight:600; text-wrap:balance; }
  .dim { font-size:12px; color:var(--muted); font-variant-numeric: tabular-nums; }
  .bar { position:fixed; bottom:calc(env(safe-area-inset-bottom, 0px) + 16px);
    left:max(16px, env(safe-area-inset-left, 0px)); right:max(16px, env(safe-area-inset-right, 0px));
    display:flex; flex-wrap:wrap; gap:6px; }
  button { font:inherit; font-size:12px; padding:7px 11px; border:1px solid var(--line); background:var(--btn); color:var(--btn-fg);
    border-radius:6px; cursor:pointer; }
  button:focus-visible { outline:2px solid var(--fg); outline-offset:2px; }
  button[aria-pressed="true"] { background:var(--on); color:var(--on-fg); border-color:var(--on); }
  .sp { flex:1; }
</style>
<div id="view"></div>
<header><h1>%(title)s</h1>
<div class="dim">幅 %(W)g × 高さ %(H)g × マチ %(G)g mm ／ ドラッグで回転・ピンチやホイールで拡大</div></header>
<div class="bar"><span id="views" style="display:contents"></span><span class="sp"></span>
<button id="toggle-rotate" aria-pressed="false">自動回転</button></div>
<script>window.SPEC3D = %(spec)s;</script>
<script>%(three)s</script>
<script>%(viewer)s</script>
"""


def write_viewer(spec: dict, out_html: Path, artifact: bool = False):
    s3 = spec3d(spec)
    html = (ARTIFACT_PAGE if artifact else PAGE) % {
        "title": spec["name"], "W": s3["W"], "H": s3["H"], "G": s3.get("G", s3.get("D")),
        "spec": json.dumps(s3, ensure_ascii=False),
        "three": (HERE / "three_bundle.js").read_text(encoding="utf-8"),
        "viewer": (HERE / VIEWER_JS.get(s3.get("kind"), "viewer.js")).read_text(encoding="utf-8"),
    }
    out_html.write_text(html, encoding="utf-8")


EXPORT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [, , html, out, png] = process.argv;
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://' + html);
  await p.waitForFunction(() => window.__ready === true, null, { timeout: 30000 });
  await p.waitForTimeout(600);
  const b64 = await p.evaluate(async () => {
    const buf = await window.exportGLB();
    let s = ''; const u = new Uint8Array(buf);
    for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
    return btoa(s);
  });
  require('fs').writeFileSync(out, Buffer.from(b64, 'base64'));
  if (png) await p.screenshot({ path: png });
  if (errs.length) console.error(errs.join('\n'));
  await b.close();
})();
"""


def export_glb(html: Path, out_glb: Path, png: Path | None = None) -> bool:
    """ヘッドレスブラウザでビューアを開いて GLB を書き出す（node + playwright がある場合のみ）。"""
    if not shutil.which("node"):
        return False
    with tempfile.TemporaryDirectory() as td:
        js = Path(td) / "export.js"
        js.write_text(EXPORT_JS, encoding="utf-8")
        r = subprocess.run(["node", str(js), str(html.resolve()), str(out_glb.resolve()), str(png.resolve()) if png else ""],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0 or r.stderr.strip():
            print("  3D 書き出しの警告:", (r.stderr or r.stdout).strip()[:500])
        return out_glb.exists()

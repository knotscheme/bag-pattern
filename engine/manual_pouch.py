"""組み立て説明書：折りたたみスマホショルダー（sacoche_fold_pouch）の工程・図。"""
from .manual import piece_svg, sec_zip_window, _svg, _t, _stitch_v, INK, MUTE, LEATHER, LINING, STITCH, JOIN

FAB = "#3b3f45"


def sec_binding(BT):
    b = ['<path d="M20,50 H150" stroke="%s" stroke-width="4"/>' % FAB,
         '<path d="M20,62 H150" stroke="%s" stroke-width="4"/>' % FAB,
         '<path d="M175,44 H160 Q150,44 150,56 Q150,68 160,68 H175" fill="none" stroke="%s" stroke-width="3" transform="translate(-14,0)"/>' % "#6b7079",
         _stitch_v(140, 38, 74),
         _t(24, 42, "表地（2枚を外表 or 中表で重ねる）"),
         _t(150, 92, "バインダー %g mm で縫い代を包み、端から 2 mm で押さえる" % BT, anchor="middle")]
    return _svg(300, 112, "".join(b), "縁の始末（バインダー）")


def sec_hinge(hw):
    b = ['<path d="M30,60 H140" stroke="%s" stroke-width="4"/>' % FAB, '<path d="M150,60 H260" stroke="%s" stroke-width="4"/>' % FAB,
         '<rect x="110" y="48" width="70" height="7" fill="#55595f"/>',
         _stitch_v(118, 40, 70), _stitch_v(172, 40, 70),
         _t(85, 82, "前ポーチの上端", anchor="middle"), _t(205, 82, "フラップの上端", anchor="middle"),
         _t(145, 38, "ウェビング %g mm を重ねて2本縫う" % hw, anchor="middle")]
    return _svg(290, 108, "".join(b), "ヒンジの断面")


def sec_slips():
    b = ['<path d="M20,90 H260" stroke="%s" stroke-width="4"/>' % FAB,
         '<path d="M60,80 H260" stroke="#6b7079" stroke-width="3"/>', '<path d="M100,70 H260" stroke="#8a8f97" stroke-width="3"/>',
         '<rect x="220" y="62" width="40" height="34" fill="none" stroke="%s" stroke-width="2"/>' % INK,
         _stitch_v(226, 60, 100),
         _t(20, 108, "内パネル"), _t(60, 66, "ポケット1（深い）"), _t(100, 56, "ポケット2（浅い）"), _t(226, 118, "底バンドで下端を押さえる", anchor="middle")]
    return _svg(290, 130, "".join(b), "スリットポケットの重なり（横から）")


def sec_strap(sw):
    b = ['<path d="M20,50 H220" stroke="%s" stroke-width="5"/>' % FAB,
         '<rect x="200" y="40" width="14" height="20" rx="3" fill="none" stroke="%s" stroke-width="2"/>' % INK,
         '<path d="M10,40 q-8,10 0,20" fill="none" stroke="%s" stroke-width="3"/>' % INK,
         '<path d="M230,40 q8,10 0,20" fill="none" stroke="%s" stroke-width="3"/>' % INK,
         _t(10, 30, "ナスカン"), _t(207, 30, "コキ", anchor="middle"), _t(238, 30, "ナスカン"),
         _t(120, 82, "幅 %g mm。片端は折り返して縫い止め、もう片端はコキで長さ調節" % sw, anchor="middle")]
    return _svg(290, 100, "".join(b), "ショルダー")


def overview(W, H):
    k = 0.9
    x0, w, h = 120, W * k, H * k
    o = ['<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="開いた状態の関係図">' % (x0 * 2 + w, 2 * h + 60, x0 * 2 + w, 2 * h + 60)]
    y = 20
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (x0, y, w, h, INK))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#cfd3d8" stroke="%s" stroke-dasharray="3 2"/>' % (x0 + 6, y + 27, w - 12, h - 54, MUTE))
    o.append(_t(x0 + w / 2, y + h / 2, "フラップ内側：メッシュポケット", 10, "middle"))
    o.append('<circle cx="%.1f" cy="%.1f" r="7" fill="none" stroke="%s" stroke-width="2"/>' % (x0 + w / 2, y + 13, JOIN[0]))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="12" fill="#55595f"/>' % (x0 - 18, y + h - 6, w + 36))
    o.append(_t(x0 + w + 24, y + h + 4, "ヒンジ（ウェビング・両端Dカン）", 9))
    y2 = y + h + 6
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (x0, y2, w, h, INK))
    for f in (60, 85):
        o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="4 2"/>' % (x0, y2 + f * k, x0 + w, MUTE))
    o.append(_t(x0 + w / 2 + 8, y2 + h * 0.72, "前ポーチ内面：", 10, "middle"))
    o.append(_t(x0 + w / 2 + 8, y2 + h * 0.72 + 13, "スリットポケット2段", 10, "middle"))
    o.append('<circle cx="%.1f" cy="%.1f" r="7" fill="none" stroke="%s" stroke-width="2"/>' % (x0 + w / 2, y2 + h - 13, JOIN[0]))
    o.append('<path d="M%.1f,%.1f V%.1f" stroke="%s" stroke-width="5"/>' % (x0, y2 + 10, y2 + h - 10, JOIN[2]))
    o.append(_t(x0 - 8, y2 + h * 0.35, "サイドファスナー", 9, "end", JOIN[2]))
    o.append(_t(x0 + w + 10, y + 16, "マグネット凹", 9, col=JOIN[0]))
    o.append(_t(x0 + w + 10, y2 + h - 10, "マグネット凸", 9, col=JOIN[0]))
    o.append(_t(x0 + w / 2, 2 * h + 50, "閉じるときはフラップを前ポーチの後ろへ折り、先端のマグネット同士を合わせる", 9, "middle"))
    o.append("</svg>")
    return "".join(o)


def spec_items(sp):
    s = sp["settings"]
    return [("縫い代", "%g mm" % s["seam_allowance_mm"]), ("ステッチ幅", "縁から %g mm" % s["stitch_inset_mm"]),
            ("縁始末", "バインダー %g mm" % s.get("binding_width_mm", 12)), ("表地", sp.get("plan", {}).get("material", "")),
            ("ミシン針・糸", "ナイロン用（#14・#30 程度）"), ("ファスナー", "樹脂 3号 ×3")]


def build_steps(pattern):
    sp = pattern.spec
    s, P, d = sp["settings"], sp["parts"], sp["dimensions_cm"]
    W, H, D = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    SA, ST, BT = s["seam_allowance_mm"], s["stitch_inset_mm"], s.get("binding_width_mm", 12)
    fp, sl, fl, hg, stp, mag = P["front_pocket"], P["slip_pockets"], P["flap"], P["hinge"], P["strap"], P["magnet"]
    pc = {p.pid: p for p in pattern.pieces}
    num = {p.pid: i for i, p in enumerate(pattern.pieces, 1)}
    ref = lambda pid: "【%d】%s" % (num[pid], pc[pid].name)
    A, B, C, Dc = JOIN[:4]
    LG = W + H + W
    return [
        dict(title="裁断・印つけ", parts=list(pc),
             text=["全パーツを裁断線で裁つ（縫い代 %g mm 込み。フラップの3枚とヒンジ側バンドは縫い代なし）。" % SA,
                   "合印：前パネル・内パネルの左右の中央、通しマチの角（2か所）。",
                   "印つけ：前ポケットの窓、スリットポケットの口、マグネット位置、ロゴ・織りネーム位置。",
                   "ナイロンは熱でほつれ止めできる（ホットカッター推奨）。ステッチは全工程で縁から %g mm。" % ST],
             figs=[piece_svg(pc["front_panel"], max_h=170), sec_binding(BT)],
             check=["前パネルと内パネル、フラップ3枚が同じ大きさ（%g × %g mm）" % (W, H)]),
        dict(title="前ポケット（窓ファスナー）", parts=["front_panel", "front_pocket_bag", "zip_front"],
             text=["%s の窓（%g × 10 mm、上から %g mm）を切り、Y字の切り込みで両端を処理して裏へ折る。" % (ref("front_panel"), fp["opening_mm"], fp["from_top_mm"]),
                   "%s を裏から当て、窓の周りを縫う。引き手は左。" % ref("zip_front"),
                   "%s の片端を窓の上側テープ、もう片端を下側テープに縫い、袋にする（両脇を縫う）。" % ref("front_pocket_bag")],
             figs=[piece_svg(pc["front_panel"], hl=[([(  (W - fp["opening_mm"]) / 2, fp["from_top_mm"]), ((W + fp["opening_mm"]) / 2, fp["from_top_mm"])], A, "窓")], max_h=170),
                   sec_zip_window(10)],
             check=["窓の上下の折り幅が同じ", "袋布が窓より下に %g mm 以上ある" % (fp["depth_mm"] - 10)]),
        dict(title="ロゴ", parts=["front_panel"],
             text=["前パネル右下のロゴ位置（下から %g mm）にロゴを付ける（ラバーなら縫い付け、プリントならここで印刷）。" % P["logo"]["from_bottom_mm"]],
             figs=[], check=["ロゴが前ポケットの袋布に重ならない"]),
        dict(title="内パネル：スリットポケット・底バンド", parts=["front_inner", "slip_pocket_1", "slip_pocket_2", "bottom_band"],
             text=["%s と %s をそれぞれ口（わ）で二つ折りにし、口から %g mm にステッチ。" % (ref("slip_pocket_1"), ref("slip_pocket_2"), ST + 6),
                   "%s のポケット口の線（ヒンジ側から %g mm・%g mm）に合わせて重ね、左右を縫い代の中で仮止めする。" % (ref("front_inner"), sl["tops_mm"][0], sl["tops_mm"][1]),
                   "%s にマグネット（凸・φ%g）を入れて円形に縫い、内パネルの下端に重ねてポケットの下端を押さえる。" % (ref("bottom_band"), mag["d_mm"]),
                   "織りネームを右上に付ける。"],
             figs=[piece_svg(pc["front_inner"], max_h=170), sec_slips()],
             check=["2段のポケットの口が平行", "マグネットの位置が中心から左右対称"]),
        dict(title="マチとサイドファスナー", parts=["gusset_zip", "zip_side", "gusset_u"],
             text=["%s 2枚で %s を挟んで縫い、ファスナーマチ（幅 %g mm）にする。" % (ref("gusset_zip"), ref("zip_side"), D),
                   "その両端を %s の両端（長さ %g mm）と縫い合わせ、輪にする。" % (ref("gusset_u"), LG)],
             figs=[piece_svg(pc["gusset_u"], hl=[([(0, 0), (W, 0)], A, "A"), ([(W, 0), (W + H, 0)], B, "B"), ([(W + H, 0), (LG, 0)], C, "C")], max_w=320, max_h=60),
                   piece_svg(pc["gusset_zip"], hl=[("top", Dc, "D")], max_w=260, max_h=50)],
             check=["輪の全長が前パネルの外周 %g mm と同じ" % (2 * (W + H))]),
        dict(title="前ポーチを組む", parts=["front_panel", "front_inner", "gusset_u", "gusset_zip"],
             text=["前パネルの上辺＝A、右辺＝B、下辺＝C、左辺＝D をマチの同じ文字に合わせ、中表で縫う（角の合印をそろえる）。",
                   "内パネルも同じように反対側の辺に縫う。ファスナーを開けておく。",
                   "縫い代をバインダー（%g mm）で包んで押さえ、ファスナーの口から表に返す。" % BT],
             figs=[piece_svg(pc["front_panel"], hl=[("top", A, "A"), ("right", B, "B"), ("bottom", C, "C"), ("left", Dc, "D")], max_h=170), sec_binding(BT)],
             check=["4つの角がつれていない", "サイドファスナーが端まで開閉する"]),
        dict(title="フラップの内側（メッシュポケット）", parts=["flap_inner", "mesh_pocket", "hinge_band", "zip_mesh"],
             text=["%s の先端側にマグネット（凹）を入れて円形に縫う（凸と同じく端から %g mm の中心）。" % (ref("flap_inner"), fl["top_band_mm"] / 2),
                   "%s を先端側のバンドの下に付け、%s の上端をファスナーのもう一方のテープに縫う。" % (ref("zip_mesh"), ref("mesh_pocket")),
                   "メッシュの残り3辺を台に重ねて仮止めし、ヒンジ側の端を %s で覆って縫う。" % ref("hinge_band")],
             figs=[piece_svg(pc["flap_inner"], max_h=170)],
             check=["メッシュがたるまず、ファスナーが全幅で開く"]),
        dict(title="フラップを仕立てる", parts=["flap_outer", "back_pocket", "flap_inner"],
             text=["%s の口を 20 mm 折り返して縫い、%s に重ねる（口は上から %g mm）。" % (ref("back_pocket"), ref("flap_outer"), fl["back_pocket_from_top_mm"]),
                   "外パネルと内パネルを外表に重ね、ヒンジ側以外の3辺をバインダーで包んで縫う。角は小さく丸める。"],
             figs=[piece_svg(pc["flap_outer"], max_h=170), sec_binding(BT)],
             check=["バインダーの幅が全周でそろっている"]),
        dict(title="ヒンジでつなぐ", parts=["hinge_webbing", "front_panel", "flap_outer"],
             text=["前ポーチの上端（マチの A の側）とフラップのヒンジ側の端を突き合わせる。",
                   "%s（幅 %g mm）を中央に重ね、両側を縫う。ウェビングの両端 %g mm に Dカンを通して折り返し、縫い止める。" % (ref("hinge_webbing"), hg["webbing_mm"], hg["loop_mm"]),
                   "閉じたときにフラップが前ポーチの後ろにぴったり重なり、マグネットが合うことを確かめる。"],
             figs=[piece_svg(pc["hinge_webbing"], max_w=300, max_h=50), sec_hinge(hg["webbing_mm"])],
             check=["開いたときに1枚にまっすぐ広がる", "閉じたときにマグネットが合う"]),
        dict(title="ショルダー", parts=["strap"],
             text=["%s（幅 %g × %g mm）の片端にナスカンを通して折り返し、縫い止める。" % (ref("strap"), stp["webbing_mm"], stp["cut_length_mm"]),
                   "もう片端にコキ → ナスカン → コキの順に通し、端を縫い止める。",
                   "両方のナスカンをヒンジの Dカンに掛ける。長さ約 %g〜%g mm に調節できること。" % (stp["min_mm"], stp["max_mm"])],
             figs=[piece_svg(pc["strap"], max_w=320, max_h=40), sec_strap(stp["webbing_mm"])],
             check=["最短・最長の長さを測る（寸法表 約 %g〜%g cm）" % (stp["min_mm"] / 10, stp["max_mm"] / 10)]),
    ]

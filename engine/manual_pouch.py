"""組み立て説明書：折りたたみスマホショルダー（sacoche_fold_pouch）の工程・図。"""
from .manual import piece_svg, sec_zip_window, _svg, _t, _stitch_v, INK, MUTE, LEATHER, LINING, STITCH, JOIN

FAB = "#3b3f45"


def sec_koba(ST):
    b = ['<path d="M20,50 H150" stroke="%s" stroke-width="4"/>' % FAB,
         '<path d="M20,58 H150" stroke="%s" stroke-width="4"/>' % FAB,
         '<rect x="148" y="46" width="6" height="16" rx="3" fill="#8a4b2a"/>',
         _stitch_v(150 - ST * 4, 40, 68),
         _t(24, 40, "革2枚を裏同士で貼り合わせる"),
         _t(160, 56, "コバを磨く", 9, col="#8a4b2a"),
         _t(150, 92, "縁から %g mm を縫い、コバを整えて磨く" % ST, anchor="middle")]
    return _svg(300, 112, "".join(b), "縁の始末（貼り合わせ・コバ仕上げ）")


def sec_fold(hw):
    b = ['<path d="M40,120 V50 Q40,20 70,20 Q100,20 100,50 V120" fill="none" stroke="%s" stroke-width="4"/>' % FAB,
         '<path d="M46,118 V52 Q46,28 70,28 Q94,28 94,52 V118" fill="none" stroke="#6b7079" stroke-width="2" stroke-dasharray="3 2"/>',
         '<rect x="92" y="34" width="14" height="%d" fill="#55595f"/>' % 6,
         _t(112, 40, "折り山の革テープ（幅 %g・両端Dカン）" % hw),
         _t(20, 100, "フラップ", 9, "end"), _t(120, 100, "前ポーチ"),
         _t(70, 140, "芯を入れず柔らかく折る（蓋のように角を立てない）", anchor="middle")]
    return _svg(320, 156, "".join(b), "折り山の断面")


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


JOINNOTE = "開いた状態。内側は1枚の通しパネルで、中央の折り山で柔らかく折れる。"


def overview(W, H, *_):
    k = 0.9
    x0, w, h = 120, W * k, H * k
    o = ['<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="開いた状態の関係図">' % (x0 * 2 + w, 2 * h + 60, x0 * 2 + w, 2 * h + 60)]
    y = 20
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (x0, y, w, h, INK))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#cfd3d8" stroke="%s" stroke-dasharray="3 2"/>' % (x0 + 6, y + 27, w - 12, h - 54, MUTE))
    o.append(_t(x0 + w / 2, y + h / 2, "フラップ内側：メッシュポケット", 10, "middle"))
    o.append('<circle cx="%.1f" cy="%.1f" r="7" fill="none" stroke="%s" stroke-width="2"/>' % (x0 + w / 2, y + 13, JOIN[0]))
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="12" fill="#55595f"/>' % (x0 - 18, y + h - 6, w + 36))
    o.append(_t(x0 + w + 24, y + h + 4, "折り山（革テープ・両端Dカン）", 9))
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
    o.append(_t(x0 + w / 2, 2 * h + 50, "閉じるときはフラップを裏面から前ポーチに覆いかぶせ、先端のマグネットを合わせる", 9, "middle"))
    o.append("</svg>")
    return "".join(o)


def spec_items(sp):
    s = sp["settings"]
    return [("素材", sp.get("plan", {}).get("material", "")), ("革の厚み", "%g mm" % s["leather_thickness_mm"]),
            ("縫製", "外表縫い（縫い代なし）"), ("ステッチ幅", "縁から %g mm" % s["stitch_inset_mm"]),
            ("縁始末", s.get("edge_finish", "コバ磨き")), ("接着", "ゴム系"), ("ファスナー", "3号 ×3")]


def build_steps(pattern):
    sp = pattern.spec
    s, P, d = sp["settings"], sp["parts"], sp["dimensions_cm"]
    W, H, D = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    ST = s["stitch_inset_mm"]
    fp, sl, fl, ft, stp, mag = P["front_pocket"], P["slip_pockets"], P["flap"], P["fold_tape"], P["strap"], P["magnet"]
    pc = {p.pid: p for p in pattern.pieces}
    num = {p.pid: i for i, p in enumerate(pattern.pieces, 1)}
    ref = lambda pid: "【%d】%s" % (num[pid], pc[pid].name)
    A, B, C, Dc = JOIN[:4]
    LG = W + H + W
    return [
        dict(title="裁断・漉き・印つけ", parts=list(pc),
             text=["全パーツを型紙どおりに裁つ（外表縫いなので縫い代なし）。ショルダーは長尺なので直線で裁つ。",
                   "漉き：貼り合わせる縁は 10 mm 幅で端 0.6 mm。%s の折り山の前後 20 mm は全体を 0.8 mm に漉いて柔らかく折れるようにする。" % ref("inner_long"),
                   "印つけ：前ポケットの窓、スリットポケットの口、マグネット位置、折り山、ロゴ・ネーム位置。",
                   "ステッチは全工程で縁から %g mm。" % ST],
             figs=[piece_svg(pc["inner_long"], max_w=130, max_h=240), sec_koba(ST)],
             check=["内側通しパネルの長さ = %g mm（フラップ %g ＋ 前ポーチ %g）" % (2 * H, H, H)]),
        dict(title="前ポケット（窓ファスナー）とロゴ", parts=["front_panel", "front_pocket_bag", "zip_front"],
             text=["%s の窓（%g × 8 mm、上から %g mm）を切り抜き、コバを整える。" % (ref("front_panel"), fp["opening_mm"], fp["from_top_mm"]),
                   "%s を裏から貼って窓の周りを縫う。" % ref("zip_front"),
                   "%s をファスナーテープの上下に縫い、袋にする。右下にロゴを型押しする。" % ref("front_pocket_bag")],
             figs=[piece_svg(pc["front_panel"], max_h=170), sec_zip_window(8)],
             check=["窓の四隅がきれいに切れている"]),
        dict(title="内側通しパネル：前ポーチの内面", parts=["inner_long", "slip_pocket_1", "slip_pocket_2", "bottom_band"],
             text=["%s と %s の口にステッチ。" % (ref("slip_pocket_1"), ref("slip_pocket_2")),
                   "内側通しパネルの下半分（折り山から %g mm・%g mm の線）に重ねる。" % tuple(sl["tops_mm"]),
                   "%s の裏にマグネット（凸・φ%g）を貼り、下端に重ねてポケットの下端を押さえ、円形にステッチ。" % (ref("bottom_band"), mag["d_mm"]),
                   "ネームを付ける。"],
             figs=[piece_svg(pc["inner_long"], max_w=130, max_h=240), sec_slips()],
             check=["2段のポケットの口が平行"]),
        dict(title="内側通しパネル：フラップの内側", parts=["inner_long", "mesh_pocket", "mesh_band", "zip_mesh"],
             text=["先端（上端）に マグネット（凹）を貼り、円形にステッチ（凸と折り山から同じ距離）。",
                   "%s を先端側に付け、%s の上端をファスナーテープに縫う。" % (ref("zip_mesh"), ref("mesh_pocket")),
                   "メッシュの折り山側の端を %s で覆って縫う。" % ref("mesh_band")],
             figs=[], check=["メッシュがたるまず、ファスナーが全幅で開く"]),
        dict(title="折り山の革テープとDカン", parts=["fold_tape", "inner_long"],
             text=["%s 2枚を貼り合わせて周囲を縫う。" % ref("fold_tape"),
                   "内側通しパネルの折り山に重ねて上下を縫う。両端 %g mm に Dカンを通して折り返し、縫い止める。" % ft["loop_mm"],
                   "折り山は芯を入れず柔らかく折る。フラップが蓋のように角張らず、裏面から前ポーチを包むように閉じること。"],
             figs=[piece_svg(pc["fold_tape"], max_w=300, max_h=50), sec_fold(ft["width_mm"])],
             check=["開いたときにまっすぐ1枚に広がる"]),
        dict(title="フラップを仕立てる（背面）", parts=["back_panel", "back_pocket", "inner_long"],
             text=["%s を %s に重ね、口から下を一緒に扱う（口は上から %g mm）。" % (ref("back_pocket"), ref("back_panel"), fl["back_pocket_from_top_mm"]),
                   "背面パネルを内側通しパネルの上半分に裏同士で貼り合わせ、折り山側以外の3辺を縫う。"],
             figs=[piece_svg(pc["back_panel"], max_h=170), sec_koba(ST)],
             check=["フラップの縁がずれていない"]),
        dict(title="マチとサイドファスナー", parts=["gusset_zip", "zip_side", "gusset_u"],
             text=["%s 2枚で %s を挟んで縫う。" % (ref("gusset_zip"), ref("zip_side")),
                   "その両端を %s（%g mm）の両端とつないで輪にする。" % (ref("gusset_u"), LG)],
             figs=[piece_svg(pc["gusset_u"], hl=[([(0, 0), (W, 0)], A, "A"), ([(W, 0), (W + H, 0)], B, "B"), ([(W + H, 0), (LG, 0)], C, "C")], max_w=320, max_h=60)],
             check=["輪の全長が表パネルの外周 %g mm と同じ" % (2 * (W + H))]),
        dict(title="前ポーチを組む", parts=["front_panel", "gusset_u", "gusset_zip", "inner_long"],
             text=["表パネルの上辺＝A、右辺＝B、下辺＝C、左辺＝D をマチの同じ文字に合わせ、外表に縫う。",
                   "マチのもう一方の縁を、内側通しパネルの下半分（折り山から下）に外表に縫う。上辺 A は折り山のすぐ下に合わせる。",
                   "全体のコバを磨く。"],
             figs=[piece_svg(pc["front_panel"], hl=[("top", A, "A"), ("right", B, "B"), ("bottom", C, "C"), ("left", Dc, "D")], max_h=170), sec_koba(ST)],
             check=["閉じたときフラップのマグネットが前ポーチの底バンドに合う"]),
        dict(title="ショルダー（ウェビング）", parts=["strap"],
             text=["%s（幅 %g × %g mm）の両端をホットカッターで切り、ほつれ止めする。" % (ref("strap"), stp["width_mm"], stp["cut_length_mm"]),
                   "片端にナスカンを通して折り返し、縫い止める（ボックスステッチ）。",
                   "もう片端にコキ → ナスカン → コキの順に通し、端を縫い止める。長さ約 %g〜%g mm に調節できること。" % (stp["min_mm"], stp["max_mm"]),
                   "ナスカンを折り山の Dカンに掛ける。"],
             figs=[piece_svg(pc["strap"], max_w=320, max_h=40), sec_strap(stp["width_mm"])],
             check=["最短・最長の長さ（寸法表 約 %g〜%g cm）" % (stp["min_mm"] / 10, stp["max_mm"] / 10)]),
    ]

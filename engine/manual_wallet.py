"""組み立て説明書：カードサイズ ミニウォレット（card_wallet_spring）の工程・図。"""
from .manual import piece_svg, _svg, _t, INK, MUTE, LEATHER, STITCH, JOIN

JOINNOTE = ("閉じたときの重なり（上から見た断面）。外装の帯がリーフ → 左の折り → 背面 → 右の折り → フラップと回る。"
            "リーフの外側に独立した小銭入れの袋（口は左端・板バネ）、内側にカードポケット（前＋台）を直接付ける。"
            "二つ折りの札は左の折りをまたぎ、片側を台の下に差して固定、もう片側は背面に重なる。フラップはホックで小銭入れの前に留める。")


def spec_items(sp):
    s = sp["settings"]
    return [("素材", sp.get("plan", {}).get("material", "")), ("仕立て", "一枚革・裁ち切り（コバ仕上げ）"),
            ("ステッチ", "縁から %g mm・ピッチ %g" % (s["stitch_inset_mm"], s.get("stitch_pitch_mm", 3.85))),
            ("糸", "ろう引き 0.55 濃い灰"), ("金具", sp.get("plan", {}).get("hardware", "")), ("接着", "ゴム系（仮止め）")]


def overview(W, H, G):
    """閉じた状態を上から見た断面（層の重なり）。z は誇張。"""
    k, kz = 3.2, 6.6
    x0, y0 = 70, 34
    w = W * k
    Z = dict(back=0.7, billL=2.3, cfront=3.6, cbase=7.0, billU=8.3, leaf=9.7, pback=11.1, pfront=15.7, flap=17.1)
    def Y(z): return y0 + (G - z) * kz + 10
    o = ['<svg viewBox="0 0 440 320" width="440" height="320" role="img" aria-label="閉じた状態の断面（層の重なり）">']
    def band(x1, x2, z, col=LEATHER, wdt=4, dash=None):
        o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-width="%g"%s stroke-linecap="round"/>' % (x1, Y(z), x2, col, wdt, ' stroke-dasharray="%s"' % dash if dash else ""))
    def arc(x, z1, z2, side, col=LEATHER, wdt=4):
        r = (z2 - z1) / 2 * kz
        o.append('<path d="M%.1f,%.1f A%.1f,%.1f 0 0 %d %.1f,%.1f" fill="none" stroke="%s" stroke-width="%g"/>' % (x, Y(z1), r * 0.9, r, 0 if side > 0 else 1, x, Y(z2), col, wdt))
    X = lambda mm: x0 + mm * k
    band(X(0), X(W), Z["back"]); arc(X(0), Z["back"], Z["leaf"], -1); band(X(0), X(62), Z["leaf"])          # 背面・左の折り・リーフ
    arc(X(W), Z["back"], Z["flap"], 1); band(X(W - 44), X(W), Z["flap"])                                      # 右の折り・フラップ
    POU = "#6f8c4a"
    band(X(1), X(58), Z["pback"], POU); band(X(1), X(58), Z["pfront"], POU); arc(X(58), Z["pback"], Z["pfront"], 1, POU)   # 小銭入れの袋（右が袋の底）
    for z in (Z["pback"], Z["pfront"]):                                                                       # 口の折り返し（トンネル）と板バネ
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="3" fill="#9aa0a6"/>' % (X(1.5), Y(z) - 1.5 + (2.4 if z == Z["pfront"] else -2.4), 9 * k))
    CB = "#8fa86c"
    band(X(3), X(59), Z["cbase"], CB, 3); band(X(3), X(59), Z["cfront"], CB, 3)                                # カードポケット 台・前
    o.append('<path d="M%.1f,%.1f H%.1f" stroke="#3b6fb6" stroke-width="5" opacity="0.55"/>' % (X(6), (Y(Z["cbase"]) + Y(Z["cfront"])) / 2, X(56)))   # カード
    BILL = "#c9a24a"
    o.append('<path d="M%.1f,%.1f H%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f H%.1f" fill="none" stroke="%s" stroke-width="3" stroke-dasharray="3 1.5"/>'
             % (X(48), Y(Z["billU"]), X(1.5), (Z["billU"] - Z["billL"]) / 2 * kz, (Z["billU"] - Z["billL"]) / 2 * kz, X(1.5), Y(Z["billL"]), X(48), BILL))   # 二つ折りの札（左の折りをまたぐ）
    sx = X(31)
    o.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#9aa0a6" stroke="%s"/>' % (sx, Y(Z["flap"] + 0.8), INK))
    o.append('<ellipse cx="%.1f" cy="%.1f" rx="18" ry="%.1f" fill="none" stroke="%s" stroke-dasharray="2 2"/>' % (X(36), Y((Z["pback"] + Z["pfront"]) / 2), (Z["pfront"] - Z["pback"]) / 2 * kz - 4, MUTE))
    o.append(_t(X(36), Y((Z["pback"] + Z["pfront"]) / 2) + 3, "硬貨", 9, "middle"))
    labels = [("flap", "フラップ"), ("pfront", "小銭入れ（前）"), ("pback", "小銭入れ（後ろ）"), ("leaf", "リーフ"), ("billU", "札（台の下に差す側）"),
              ("cbase", "カードポケット 台"), ("cfront", "カードポケット 前"), ("billL", "札（背面に重なる側）"), ("back", "背面")]
    lx = x0 + w + 58
    for i, (key, lab) in enumerate(labels):
        ty = 26 + i * 17
        o.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="0.6"/>' % (x0 + w - 4, Y(Z[key]), lx - 4, ty, MUTE))
        o.append(_t(lx, ty + 3, lab, 9.5))
    o.append(_t(x0 - 8, Y(Z["pfront"]) - 8, "口（板バネ）", 9, "end")); o.append(_t(x0 - 8, Y(Z["back"]) + 18, "左の折り", 9, "end"))
    o.append(_t(X(W), Y(Z["back"]) + 32, "右の折り", 9, "middle")); o.append(_t(sx, Y(Z["flap"]) - 12, "ホック", 9, "middle"))
    o.append(_t(220, 308, "厚みは誇張（幅 %g mm・閉じた厚み %g mm）。青＝カード、黄の点線＝二つ折りの札" % (W, G), 9, "middle", MUTE))
    o.append("</svg>")
    return "".join(o)


def sec_channel(CH, SW):
    """口の断面：小銭入れの前・後ろとも、口の縁を折り返してトンネルにし、板バネを通す。左が口。"""
    b = ['<path d="M240,34 H44 A10,10 0 0 0 44,54 H112" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER,          # 前
         '<path d="M240,110 H44 A10,10 0 0 1 44,90 H112" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER,         # 後ろ
         '<rect x="50" y="41" width="54" height="5" fill="#9aa0a6"/>', '<rect x="50" y="98" width="54" height="5" fill="#9aa0a6"/>',
         '<path d="M108,24 V64 M108,80 V120" stroke="%s" stroke-width="1.6" stroke-dasharray="3 2"/>' % STITCH,
         '<path d="M240,124 H30" stroke="#6b6f74" stroke-width="3" stroke-dasharray="6 3"/>']
    b += [_t(248, 38, "小銭入れ（前）"), _t(248, 114, "小銭入れ（後ろ）"), _t(248, 128, "リーフ", 9, col=MUTE), _t(120, 60, "折り返し %g mm" % CH, 9),
          _t(77, 74, "板バネ %g" % SW, 9, "middle"), _t(26, 74, "口", 10, "end"),
          _t(160, 148, "前・後ろとも口は折り山（丸い縁）", anchor="middle"), _t(160, 162, "2 本の板バネを差し、上下の蝶番をピンで留める", anchor="middle")]
    return _svg(330, 186, "".join(b), "小銭入れの口の断面")


def sec_snap():
    b = ['<path d="M20,40 H240" stroke="%s" stroke-width="4"/>' % LEATHER, '<path d="M20,70 H240" stroke="%s" stroke-width="4"/>' % LEATHER,
         '<path d="M110,80 H150" stroke="#8fa86c" stroke-width="3"/>',
         '<path d="M118,40 Q130,22 142,40" fill="#9aa0a6" stroke="%s"/>' % INK, '<rect x="124" y="42" width="12" height="9" fill="#9aa0a6"/>',
         '<rect x="124" y="58" width="12" height="10" fill="#c2c6cb" stroke="%s"/>' % INK, '<rect x="126" y="72" width="8" height="10" fill="#9aa0a6"/>',
         _t(250, 44, "フラップ（頭・バネ）"), _t(250, 74, "前革（ゲンコ）"), _t(158, 92, "当て革", 9),
         _t(170, 118, "ゲンコの足は小銭入れの中。当て革で硬貨に当たらないように", anchor="middle")]
    return _svg(340, 146, "".join(b), "ホックの断面")


def build_steps(pattern):
    sp = pattern.spec
    s, P, d = sp["settings"], sp["parts"], sp["dimensions_cm"]
    W, H, G = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    ST = s["stitch_inset_mm"]
    o, cp, cn, spr, sn = P["outer"], P["card_pocket"], P["coin_pocket"], P["spring"], P["snaps"]
    LW, FL, FR, FW = o["leaf_mm"], o["fold_left_mm"], o["fold_right_mm"], o["flap_mm"]
    pc = {p.pid: p for p in pattern.pieces}
    num = {p.pid: i for i, p in enumerate(pattern.pieces, 1)}
    ref = lambda pid: "【%d】%s" % (num[pid], pc[pid].name)
    A, B = JOIN[:2]
    lt = LW + FL + W + FR + FW
    return [
        dict(title="裁断・下準備", parts=list(pc),
             text=["全パーツを型紙どおりに裁つ（裁ち切り。縫い代なし）。%s は 1.4 mm、カードポケット（前・台）・当て革は 1.0 mm に漉く。" % ref("outer"),
                   "%s の折り（左 %g mm・右 %g mm）の床面を、幅いっぱいに 0.8 mm 程度へ漉くと折りやすい。" % (ref("outer"), FL, FR),
                   "床面を処理し、コバを磨く。%s の上辺（V の切り欠き）は付ける前に仕上げ、右下に刻印を打つ。" % ref("card_pocket"),
                   "型紙は内側（開いた状態で上を向く面）から見た図。ホック・ステッチの位置を銀ペンで写す。"],
             figs=[piece_svg(pc["outer"], hl=[([(LW, 0), (LW, H)], A, "折"), ([(LW + FL + W + FR, 0), (LW + FL + W + FR, H)], B, "折")], max_w=330, max_h=170)],
             check=["外装の長さ %g mm（リーフ %g＋左の折り %g＋背面 %g＋右の折り %g＋フラップ %g）、高さ %g mm" % (lt, LW, FL, W, FR, FW, H)]),
        dict(title="小銭入れの袋を作る（独立した袋）", parts=["coin_pouch", "snap_pad"],
             text=["%s の両端の折り返し（横 %g × 長さ %g mm）を 0.8 mm に漉き、床面側へ折り返して貼る。口の縁は丸い折り山になる。" % (ref("coin_pouch"), cn.get("channel_len_mm", 84), cn["channel_mm"] + ST),
                   "口から %g mm の線を縫ってトンネルにする（前・後ろの 2 か所）。トンネルの内寸は 横 %g × 高さ %g mm（口金 %g × %g が入る）。前のトンネルの縫い目が、表から見える縦のステッチになる。" % (cn["channel_mm"], cn.get("channel_len_mm", 84), cn["channel_mm"], spr["length_mm"], spr["width_mm"]),
                   "前の側（左半分）の、口から %g mm・上下から %g mm に、内側へ %s を当ててホックのゲンコを打つ。" % (W - FW + sn["from_flap_edge_mm"], sn["from_top_mm"], ref("snap_pad")),
                   "中央の折り山で二つ折りにし、上下の脇を縁から %g mm で縫う。口から %g mm は縫わずに開けておく（板バネが開く余裕）。" % (ST, cn["open_ends_mm"])],
             figs=[sec_channel(cn["channel_mm"], spr["width_mm"]), piece_svg(pc["coin_pouch"], max_w=300, max_h=170)],
             check=["板バネが前・後ろのトンネルにすっと入る（仮に差して確かめる）", "袋だけで硬貨が入り、口の両端からこぼれない"]),
        dict(title="小銭入れをリーフに付ける", parts=["coin_pouch", "outer"],
             text=["小銭入れの後ろ（リーフに当たる面）の、袋の底から 2/3 にゴム系を塗り、口の側 15 mm は貼らずに空ける（口が開くように）。",
                   "袋の口をリーフの口の側（左の折りのきわ）、袋の底をリーフの自由端から 4 mm にそろえて貼る。",
                   "袋の底のきわ（リーフの自由端から 5 mm）を、後ろとリーフだけ縫って留める（前はよけておく）。"],
             figs=[piece_svg(pc["outer"], max_w=330, max_h=150)],
             check=["小銭入れの口が、リーフから浮かずに全高で開く"]),
        dict(title="カードポケットを付ける（札押さえを兼ねる）", parts=["card_pocket", "card_base", "outer"],
             text=["%s を %s に重ね、左右と下の 3 辺を縫う（カードは前と台の間。上の V から出し入れ）。" % (ref("card_pocket"), ref("card_base")),
                   "これをリーフの内側に、下と左右をそろえて貼り、台の自由端の側（左）と下辺だけでリーフに縫い付ける。",
                   "折りの側（右）と上は縫わない。台とリーフの間が札の差し込み口になる。",
                   "二つ折りの札は、片側を台の下へ折りの側から差し込み、もう片側を背面に重ねる（閉じると札の折り山が左の折りに沿う）。"],
             figs=[piece_svg(pc["card_pocket"], max_w=150, max_h=160), piece_svg(pc["card_base"], max_w=150, max_h=160)],
             check=["カード（54 × 85.6）が縦に入って見えなくなり、V の切り欠きから親指で押し上げて出せる", "二つ折りの札が台の下に差し込めて、振っても抜けない"]),
        dict(title="ホック・板バネ口金を付けて仕上げ", parts=["outer", "coin_pouch"],
             text=["フラップの自由端から %g mm・上下から %g mm にホックの頭（バネ）を打つ。" % (sn["from_flap_edge_mm"], sn["from_top_mm"]),
                   "板バネ口金（横 %g × 高さ %g mm）の 2 本を、小銭入れの前と後ろのトンネルに差し込む。両端が %g mm ずつトンネルから出るので、そこで蝶番をピンで留める（ピンの頭をかしめる）。" % (spr["length_mm"], spr["width_mm"], (spr["length_mm"] - cn.get("channel_len_mm", 84)) / 2),
                   "左の折り %g mm・右の折り %g mm でクセを付け、閉じた形で一晩置く。" % (FL, FR),
                   "全体のコバを最終仕上げ。オイルレザーは乾拭きで艶を出す。"],
             figs=[],
             check=["閉じた寸法 %g × %g × %g mm（± 2 mm）" % (W, H, G), "蝶番を押すと口が開き、離すと閉じる", "閉じたままカードを上から引き出せる"]),
    ]

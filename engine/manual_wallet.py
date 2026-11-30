"""組み立て説明書：カードサイズ ミニウォレット（card_wallet_spring）の工程・図。"""
from .manual import piece_svg, _svg, _t, INK, MUTE, LEATHER, STITCH, JOIN

JOINNOTE = ("閉じたときの重なり（上から見た断面）。外装の帯がリーフ → 左の折り → 背面 → 右の折り → フラップと回り、"
            "リーフの内側にカードポケット、外側に小銭入れの前革が重なる。小銭入れの口は左端（板バネ口金）。フラップはホックで前革に留める。")


def spec_items(sp):
    s = sp["settings"]
    return [("素材", sp.get("plan", {}).get("material", "")), ("仕立て", "一枚革・裁ち切り（コバ仕上げ）"),
            ("ステッチ", "縁から %g mm・ピッチ %g" % (s["stitch_inset_mm"], s.get("stitch_pitch_mm", 3.85))),
            ("糸", "ろう引き 0.55 濃い灰"), ("金具", sp.get("plan", {}).get("hardware", "")), ("接着", "ゴム系（仮止め）")]


def overview(W, H, G):
    """閉じた状態を上から見た断面（層の重なり）。z は誇張。"""
    k, kz = 3.2, 6.0
    x0, y0 = 70, 40
    w = W * k
    zb, zl, zc, zf = 0.7, 9.7, 15.7, 17.1            # 背面・リーフ・前革・フラップの中心（mm、背面の外側 0）
    def Y(z): return y0 + (G - z) * kz + 10
    o = ['<svg viewBox="0 0 420 300" width="420" height="300" role="img" aria-label="閉じた状態の断面（層の重なり）">']
    def band(x1, x2, z, col=LEATHER, wdt=4):
        o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (x1, Y(z), x2, col, wdt))
    def arc(x, z1, z2, side):
        r = (z2 - z1) / 2 * kz
        o.append('<path d="M%.1f,%.1f A%.1f,%.1f 0 0 %d %.1f,%.1f" fill="none" stroke="%s" stroke-width="4"/>' % (x, Y(z1), r * 0.9, r, 0 if side > 0 else 1, x, Y(z2), LEATHER))
    band(x0, x0 + w, zb); arc(x0, zb, zl, -1); band(x0, x0 + w * 62 / W, zl)                       # 背面・左の折り・リーフ
    arc(x0 + w, zb, zf, 1); band(x0 + w - 44 * k, x0 + w, zf)                                   # 右の折り・フラップ
    band(x0 + 2, x0 + w * 62 / W, zc, "#7f9a5a")                                                # 小銭入れ 前革
    band(x0 + 3, x0 + w * 62 / W, zl - 2.2, "#8fa86c", 3)                                       # カードポケット
    o.append('<path d="M%.1f,%.1f H%.1f" stroke="#c9b089" stroke-width="5" stroke-dasharray="2 1"/>' % (x0 + 30, Y(3), x0 + w - 20))   # 札
    for x in (x0 + 4, x0 + 4):
        o.append('<rect x="%.1f" y="%.1f" width="6" height="%.1f" fill="#9aa0a6"/>' % (x0 + 1, Y(zc + 0.6), (zc - zl - 0.4) * kz))
    sx = x0 + 31 * k
    o.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#9aa0a6" stroke="%s"/>' % (sx, Y(zf + 0.8), INK))
    o.append('<ellipse cx="%.1f" cy="%.1f" rx="16" ry="%.1f" fill="none" stroke="%s" stroke-dasharray="2 2"/>' % (x0 + 40 * k, Y((zl + zc) / 2), (zc - zl) / 2 * kz - 3, MUTE))
    labels = [(x0 + w + 64, Y(zf), "フラップ"), (x0 + w + 64, Y(zc), "小銭入れ 前革"), (x0 + w + 64, Y(zl), "リーフ"),
              (x0 + w + 64, Y(zl - 2.2), "カードポケット"), (x0 + w + 64, Y(3), "札"), (x0 + w + 64, Y(zb), "背面")]
    for i, (lx, ly, lab) in enumerate(labels):                      # 文字は等間隔に並べ、細い引き出し線で層へ
        ty = Y(zf) - 16 + i * 16
        o.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="0.6"/>' % (x0 + w - 6, ly, lx - 4, ty, MUTE))
        o.append(_t(lx, ty + 3, lab, 9.5))
    o.append(_t(x0 - 8, Y(zc) - 14, "口（板バネ）", 9, "end")); o.append(_t(x0 - 8, Y(zb) + 16, "左の折り", 9, "end"))
    o.append(_t(x0 + w, Y(zb) + 30, "右の折り", 9, "middle")); o.append(_t(sx, Y(zf) - 12, "ホック", 9, "middle"))
    o.append(_t(x0 + 40 * k, Y((zl + zc) / 2) + 3, "硬貨", 9, "middle"))
    o.append(_t(210, 288, "厚みは誇張（幅 %g mm・閉じた厚み %g mm）" % (W, G), 9, "middle", MUTE))
    o.append("</svg>")
    return "".join(o)


def sec_channel(CH, SW):
    """口の断面：前革は口の縁を折り返してトンネル、リーフ側は通しを縫い付け。左が口。"""
    b = ['<path d="M230,40 H40 A10,10 0 0 0 40,60 H112" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER,   # 前革（折り返し）
         '<path d="M230,104 H34" stroke="%s" stroke-width="4"/>' % LEATHER,                                             # リーフ
         '<path d="M34,94 H110" stroke="#8fa86c" stroke-width="3"/>',                                                    # 通し
         '<rect x="46" y="47" width="54" height="5" fill="#9aa0a6"/>', '<rect x="46" y="97" width="54" height="4" fill="#9aa0a6"/>',
         '<path d="M106,30 V70 M38,86 V112 M106,86 V112" stroke="%s" stroke-width="1.6" stroke-dasharray="3 2"/>' % STITCH]
    b += [_t(240, 44, "前革"), _t(240, 108, "リーフ（外面）"), _t(120, 66, "折り返し %g mm" % CH, 9), _t(120, 90, "通し", 9),
          _t(73, 80, "板バネ %g" % SW, 9, "middle"), _t(22, 54, "口", 10, "end"),
          _t(150, 128, "前革の口は折り山（丸い縁）", anchor="middle"), _t(150, 142, "2 本の板バネを差し、上下の蝶番をピンで留める", anchor="middle")]
    return _svg(300, 172, "".join(b), "小銭入れの口の断面")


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
             text=["全パーツを型紙どおりに裁つ（裁ち切り。縫い代なし）。%s は 1.4 mm、カードポケット・通し・当て革は 1.0 mm に漉く。" % ref("outer"),
                   "%s の折り（左 %g mm・右 %g mm）の床面を、幅いっぱいに 0.8 mm 程度へ漉くと折りやすい。" % (ref("outer"), FL, FR),
                   "床面を処理し、コバを磨く。%s の上辺（V の切り欠き）は付ける前に仕上げ、右下に刻印を打つ。" % ref("card_pocket"),
                   "型紙は内側（開いた状態で上を向く面）から見た図。ホック・ステッチの位置を銀ペンで写す。"],
             figs=[piece_svg(pc["outer"], hl=[([(LW, 0), (LW, H)], A, "折"), ([(LW + FL + W + FR, 0), (LW + FL + W + FR, H)], B, "折")], max_w=330, max_h=170)],
             check=["外装の長さ %g mm（リーフ %g＋左の折り %g＋背面 %g＋右の折り %g＋フラップ %g）、高さ %g mm" % (lt, LW, FL, W, FR, FW, H)]),
        dict(title="板バネのトンネルを作る", parts=["coin_front", "channel", "outer"],
             text=["%s の口側 %g mm（折り返し線から先）を 0.8 mm に漉き、床面側へ折り返して貼る。口の縁は丸い折り山になる（切り目にしない）。" % (ref("coin_front"), cn["channel_mm"]),
                   "折り返しの縁から 2 mm（口から %g mm）を縫う。これが表から見える縦のステッチになる。" % (cn["channel_mm"] - 2),
                   "%s を、リーフの外面の口側（左の折りのきわ）に貼り、両縁を縫う。こちらは小銭入れの中に隠れる。" % ref("channel"),
                   "どちらにも板バネ（幅 %g）がすっと通ること。" % spr["width_mm"]],
             figs=[sec_channel(cn["channel_mm"], spr["width_mm"]), piece_svg(pc["coin_front"], max_w=170, max_h=170)],
             check=["板バネが両方のトンネルに引っかからずに入る（仮に差して確かめる）"]),
        dict(title="ホックを打つ", parts=["outer", "coin_front", "snap_pad"],
             text=["フラップの自由端から %g mm・上下から %g mm に、ホックの頭（バネ側）を打つ。" % (sn["from_flap_edge_mm"], sn["from_top_mm"]),
                   "%s の同じ位置（口から %g mm）に、内側へ %s を当ててゲンコを打つ。" % (ref("coin_front"), W - FW + sn["from_flap_edge_mm"], ref("snap_pad")),
                   "ゲンコの位置は、仮に折って閉じた状態でフラップの頭に合わせて決めるのが確実。"],
             figs=[sec_snap()],
             check=["閉じたとき、フラップが前面と平行に重なり、ホックが無理なく留まる"]),
        dict(title="前革・リーフ・カードポケットを縫う", parts=["coin_front", "outer", "card_pocket"],
             text=["リーフの内側に %s（下と左右をそろえる）、外側に %s を重ね、縁を貼って仮止めする。口の側（左の折りの側）の上下 %g mm には接着剤を付けない。" % (ref("card_pocket"), ref("coin_front"), cn["open_ends_mm"]),
                   "口の上端（口から %g mm）から、上辺 → 自由端 → 下辺を U 字に、縁から %g mm で一周縫う（3 枚を一度に）。" % (cn["open_ends_mm"], ST),
                   "カードポケットの口側の縁は、リーフ側の通しのステッチと一緒に縫われる（口から 2 mm）。",
                   "縫い終わりは返し縫い 2 目。コバを 3 枚まとめて磨き直す。"],
             figs=[piece_svg(pc["card_pocket"], max_w=150, max_h=170)],
             check=["カード（54 × 85.6）が縦に入り、上へ %g mm 出る" % round(85.6 - cp["height_mm"], 1), "小銭入れの口が全高で開く"]),
        dict(title="板バネ口金を付ける・仕上げ", parts=["outer"],
             text=["板バネ口金（%g mm）の 2 本を、前革側とリーフ側の通しにそれぞれ差し込み、上下の蝶番をピンで留める（ピンの頭をかしめる）。" % spr["length_mm"],
                   "左の折り %g mm・右の折り %g mm でクセを付け、閉じた形で一晩置く。" % (FL, FR),
                   "全体のコバを最終仕上げ。オイルレザーは乾拭きで艶を出す。"],
             figs=[],
             check=["閉じた寸法 %g × %g × %g mm（± 2 mm）" % (W, H, G), "蝶番を押すと口が開き、離すと閉じる", "閉じたままカードを上から引き出せる"]),
    ]

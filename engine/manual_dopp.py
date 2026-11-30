"""組み立て説明書：ダブルジップ トラベルポーチ（dopp_kit）の工程・図。"""
import math

from .manual import piece_svg, _svg, _t, _stitch_v, INK, MUTE, LEATHER, LINING, STITCH, JOIN

JOINNOTE = "展開した関係。本体（前面・底・後面）とファスナーマチの脇は切り離さず一枚（点線＝折り）。脇は左右へ高さ分張り出し、端面を下る。同じ文字の辺どうしを中縫いする。A：脇の張り出しと前面の左右の辺　B：後面側の同じ辺　C・D：底の左右の端とベルトの下端。"


def spec_items(sp):
    s = sp["settings"]
    return [("素材", sp.get("plan", {}).get("material", "")), ("縫製", "中縫い（中表に縫って返す）"),
            ("縫い代", "%g mm" % s["seam_allowance_mm"]), ("ステッチ幅", "縁から %g mm" % s["stitch_inset_mm"]),
            ("稜線", "パイピング（要確認）"), ("接着", "ゴム系")]


def overview(W, H, G):
    """ユーザーの展開図と同じ並び：前面（＋脇）｜ファスナー｜中央ベルト｜ファスナー｜脇（＋後面）。"""
    k = 0.52
    w, h, L = W * k, H * k, (2 * H + W) * k
    x0 = (420 - L) / 2; px = x0 + H * k
    sw, zw, bw = 7, 9, 24
    o = ['<svg viewBox="0 0 420 330" width="420" height="330" role="img" aria-label="展開と接合の関係図">']
    y = 14
    fill = 'fill="#e9e5df" stroke="%s"' % INK
    def body_half(y_panel, y_strip, up):
        r = 5
        if up:   # 前面が上、脇が下
            d = "M%.1f,%.1f V%.1f H%.1f V%.1f Q%.1f,%.1f %.1f,%.1f H%.1f V%.1f H%.1f V%.1f H%.1f Q%.1f,%.1f %.1f,%.1f Z" % (
                px, y_panel, y_strip - r, px + w, y_strip - r, px + w, y_strip, px + w + r, y_strip, x0 + L, y_strip + sw, x0, y_strip, px - r, px, y_strip, px, y_strip - r)
            d = "M%.1f,%.1f H%.1f V%.1f Q%.1f,%.1f %.1f,%.1f H%.1f V%.1f H%.1f V%.1f H%.1f Q%.1f,%.1f %.1f,%.1f Z" % (
                px, y_panel, px + w, y_strip - r, px + w, y_strip, px + w + r, y_strip, x0 + L, y_strip + sw, x0, y_strip, px - r, px, y_strip, px, y_strip - r)
        else:
            d = "M%.1f,%.1f H%.1f V%.1f Q%.1f,%.1f %.1f,%.1f H%.1f V%.1f H%.1f V%.1f H%.1f Q%.1f,%.1f %.1f,%.1f Z" % (
                px, y_panel, px + w, y_strip + sw + r, px + w, y_strip + sw, px + w + r, y_strip + sw, x0 + L, y_strip, x0, y_strip + sw, px - r, px, y_strip + sw, px, y_strip + sw + r)
        o.append('<path d="%s" %s/>' % (d, fill))
    ys = y + h                      # 前面の下端＝脇の上端
    body_half(y, ys, True)
    o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="5 4"/>' % (px, ys, px + w, MUTE))
    yz1 = ys + sw + 2
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#c9ccd1" stroke="%s" stroke-dasharray="2 2"/>' % (x0, yz1, L, zw, INK))
    yb = yz1 + zw + 2
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" %s/>' % (x0, yb, L, bw, fill))
    yz2 = yb + bw + 2
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#c9ccd1" stroke="%s" stroke-dasharray="2 2"/>' % (x0, yz2, L, zw, INK))
    ys2 = yz2 + zw + 2
    body_half(ys2 + sw + h, ys2, False)
    o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="5 4"/>' % (px, ys2 + sw, px + w, MUTE))
    o.append(_t(px + w / 2, y + h / 2, "前面（底へ続く）", 10, "middle")); o.append(_t(px + w / 2, ys2 + sw + h / 2 + 4, "後面（底へ続く）", 10, "middle"))
    o.append(_t(x0 + L / 2, yz1 + zw - 2, "ファスナー", 7.5, "middle")); o.append(_t(x0 + L / 2, yb + bw - 4, "中央ベルト", 9, "middle")); o.append(_t(x0 + L / 2, yz2 + zw - 2, "ファスナー", 7.5, "middle"))
    for xx, lab in ((x0 + H * k / 2, "左端面"), (px + w / 2, "上面"), (px + w + H * k / 2, "右端面")):
        o.append(_t(xx, yb - 1 - zw - 4 if False else yb + bw + zw + sw + 14 if lab != "上面" else yb + bw + zw + sw + 14, "", 8, "middle"))
        o.append(_t(xx, yb + 8, lab, 7.5, "middle", "#555"))
    # 縫い合わせる辺
    def mark(x1, y1, x2, y2, col, lab, lx, ly):
        o.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="3.5"/>' % (x1, y1, x2, y2, col))
        o.append('<circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>' % (lx, ly, col) + _t(lx, ly + 3.5, lab, 9.5, "middle", "#fff"))
    mark(px, y + 4, px, ys - 5, JOIN[0], "A", px - 10, y + h / 2); mark(x0, ys, px - 5, ys, JOIN[0], "A", x0 + H * k / 2, ys - 9)
    mark(px + w, y + 4, px + w, ys - 5, JOIN[0], "A", px + w + 10, y + h / 2); mark(px + w + 5, ys, x0 + L, ys, JOIN[0], "A", px + w + H * k / 2, ys - 9)
    yb2 = ys2 + sw
    mark(px, yb2 + 5, px, yb2 + h - 4, JOIN[1], "B", px - 10, yb2 + h / 2); mark(x0, yb2, px - 5, yb2, JOIN[1], "B", x0 + H * k / 2, yb2 + 9)
    mark(px + w, yb2 + 5, px + w, yb2 + h - 4, JOIN[1], "B", px + w + 10, yb2 + h / 2); mark(px + w + 5, yb2, x0 + L, yb2, JOIN[1], "B", px + w + H * k / 2, yb2 + 9)
    mark(x0, yb, x0, yb + bw, JOIN[3], "D", x0 - 10, yb + bw / 2); mark(x0 + L, yb, x0 + L, yb + bw, JOIN[2], "C", x0 + L + 10, yb + bw / 2)
    o.append(_t(210, yb2 + h + 18, "点線＝折り（切らない）。A・B：張り出した脇の縁と前面・後面の左右の辺", 8.5, "middle"))
    o.append(_t(210, yb2 + h + 31, "C・D：中央ベルトの両端と、本体の底の左右の端", 8.5, "middle"))
    o.append("</svg>")
    return "".join(o)


def sec_inner_seam():
    b = ['<path d="M40,20 V80 Q40,92 52,92 H120" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER,
         '<path d="M46,20 V78 Q46,86 54,86 H120" fill="none" stroke="#6b7079" stroke-width="2" stroke-dasharray="3 2"/>',
         '<circle cx="36" cy="96" r="4" fill="#55595f"/>',
         _t(130, 96, "表（返した後）"), _t(24, 112, "パイピング", 9), _t(52, 40, "縫い代は内側で割らずに片側へ"),
         _t(80, 132, "中表に縫い、ファスナーを開けて返す。角は縫い代に切り込み", anchor="middle")]
    return _svg(260, 148, "".join(b), "稜線の断面（中縫い＋パイピング）")


def sec_zip_panel(SW, ZW, BW):
    tot = 2 * SW + 2 * ZW + BW
    k = 240 / tot
    x, b = 20, []
    for w, col, lab in ((SW, LEATHER, "脇"), (ZW, "#9aa0a6", "ファスナー"), (BW, LEATHER, "中央ベルト"), (ZW, "#9aa0a6", "ファスナー"), (SW, LEATHER, "脇")):
        b.append('<rect x="%.1f" y="40" width="%.1f" height="10" fill="%s"/>' % (x, w * k, col))
        b.append(_t(x + w * k / 2, 32 if lab != "ファスナー" else 68, "%s %g" % (lab, w), 8.5, "middle"))
        x += w * k
    b.append(_stitch_v(20 + SW * k - 3, 36, 54) + _stitch_v(20 + (SW + ZW) * k + 3, 36, 54) + _stitch_v(20 + (SW + ZW + BW) * k - 3, 36, 54) + _stitch_v(20 + (2 * ZW + SW + BW) * k + 3, 36, 54))
    b.append(_t(140, 90, "テープに革を重ねて縫う（縁から 3 mm）。合計 %g mm ＝ マチ" % tot, anchor="middle"))
    return _svg(280, 108, "".join(b), "ファスナーマチの断面")


def sec_handle(D, out, hb):
    """上から見た左端：持ち手の両端を前後の縦の縫い目に挟み、端面を回り込むループにする。"""
    k = 1.3
    x0, z0 = 170, 20
    b = ['<rect x="%.1f" y="%.1f" width="80" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (x0, z0, D * k, INK),
         '<path d="M%.1f,%.1f C%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="%s" stroke-width="6"/>' % (
             x0 + 2, z0 + 4, x0 - out * k * 1.3, z0 + 4, x0 - out * k * 1.3, z0 + D * k - 4, x0 + 2, z0 + D * k - 4, LEATHER),
         '<circle cx="%.1f" cy="%.1f" r="4" fill="none" stroke="%s" stroke-width="2"/>' % (x0, z0 + 4, STITCH),
         '<circle cx="%.1f" cy="%.1f" r="4" fill="none" stroke="%s" stroke-width="2"/>' % (x0, z0 + D * k - 4, STITCH),
         _t(x0 + 40, z0 + 14, "前面", 9, "middle"), _t(x0 + 40, z0 + D * k - 6, "後面", 9, "middle"), _t(x0 + 40, z0 + D * k / 2, "本体", 10, "middle"),
         _t(x0 - out * k - 6, z0 + D * k / 2 + 4, "外へ %g mm" % out, 9, "end"),
         _t(x0 + 90, z0 + 6, "持ち手の端を前後の縦の縫い目に挟む", 9),
         _t(140, z0 + D * k + 22, "上から見た左端。底から %g mm（持ち手の中心）の高さ" % hb, 9, "middle")]
    return _svg(300, int(z0 + D * k + 44), "".join(b), "持ち手の付け方（上から）")


def build_steps(pattern):
    sp = pattern.spec
    s, P, d = sp["settings"], sp["parts"], sp["dimensions_cm"]
    W, H, D = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    SA, ST = s["seam_allowance_mm"], s["stitch_inset_mm"]
    zp, hd, ip, lp = P["zip_panel"], P["handle"], P["inner_pocket"], P["inner_loop"]
    BW, ZW = zp["band_mm"], zp["zip_mm"]
    SW = (D - BW - 2 * ZW) / 2
    pc = {p.pid: p for p in pattern.pieces}
    num = {p.pid: i for i, p in enumerate(pattern.pieces, 1)}
    ref = lambda pid: "【%d】%s" % (num[pid], pc[pid].name)
    A, B, C, Dc = JOIN[:4]
    LB = 2 * H + D; LZ = 2 * H + W; r = zp.get("corner_r_mm", 8)
    aL = [(-H, 0), (-r, 0)] ; aR = [(W + r, 0), (W + H, 0)]
    return [
        dict(title="裁断・漉き・印つけ", parts=list(pc),
             text=["全パーツを型紙どおりに裁つ（中縫いの縫い代 %g mm 込み）。パイピングは長いので2〜3本に分けて裁つ。" % SA,
                   "漉き：中縫いの縫い代は全体を 0.6 mm 程度に。持ち手・ループの貼り合わせ面は縁を 0.5 mm。",
                   "本体は前面・底・後面とファスナーマチの脇（前・後）を切らずに一枚で取る（I 字）。脇と前面の境は折り線（切らない）。入隅 R%g まで裁ち、角は切り込まない。" % r,
                   "合印：本体の底線（前後 2 か所）、上面の左右の角（折り線の両端）、持ち手の位置。中央ベルトの「左上の角」「右上の角」。"],
             figs=[piece_svg(pc["body"], hl=[([(0, r), (0, H)], A, "A"), (aL, A, "A"), ([(W, r), (W, H)], A, "A"), (aR, A, "A"),
                                             ([(0, LB - H), (0, LB - r)], B, "B"), ([(-H, LB), (-r, LB)], B, "B"), ([(W, LB - H), (W, LB - r)], B, "B"), ([(W + r, LB), (W + H, LB)], B, "B"),
                                             ([(W, H), (W, H + D)], C, "C"), ([(0, H), (0, H + D)], Dc, "D")], max_w=300, max_h=230)],
             check=["本体の長さ %g mm（脇 %g＋前 %g＋底 %g＋後 %g＋脇 %g）、脇の全長 %g mm" % (2 * H + D + 2 * SW, SW, H, D, H, SW, LZ)]),
        dict(title="持ち手・内側のループ", parts=["handle", "inner_loop"],
             text=["%s 2枚を貼り合わせ、全周を縫ってコバを磨く。" % ref("handle"),
                   "%s 2枚を貼り合わせて縫い、先端にスナップを打つ。" % ref("inner_loop")],
             figs=[piece_svg(pc["handle"], max_w=280, max_h=50), sec_handle(D, hd["loop_out_mm"], hd["from_bottom_mm"])],
             check=["持ち手のコバがなめらか"]),
        dict(title="ファスナーを付ける", parts=["body", "zip_a", "zip_b", "zip_band"],
             text=["%s 2本の引き手を、閉じたときに左端の下（左端面の下）に来る向きにそろえる。" % ref("zip_a").replace("（前）", ""),
                   "%s（幅 %g）の両縁をファスナーテープに貼り（ゴム系、中心の印を合わせて中央から端へ）、縁を務歯に突き合わせて、務歯のきわから %g mm を縫う。務歯が革の面とほぼ同じ高さに沈むこと。" % (ref("zip_band"), BW, ST),
                   "本体の脇（前・後、幅 %g）の縁を、それぞれのファスナーの外側のテープに同じように重ねて縫う。脇・ファスナー・ベルト・ファスナー・脇の合計が %g mm（マチ）になること。" % (SW, D),
                   "ここまでで、前面と後面がファスナーマチでつながった一枚になる（関係図の並び）。"],
             figs=[sec_zip_panel(SW, ZW, BW)],
             check=["ファスナーマチの幅 %g mm、長さ %g mm（左端面 %g＋上面 %g＋右端面 %g）" % (D, LZ, H, W, H)]),
        dict(title="外袋を縫う（中縫い）", parts=["body", "zip_band", "piping"],
             text=["パイピングを端面の縦の縫い目（A・B の 4 本）と両端の底の縫い目（C・D）に仮止めする（要確認：芯なしの中縫いだけの場合は省く）。上面の前後の稜線は折りなので入れない。",
                   "前面・後面を脇の折り線で折り、張り出した脇（左右の端面を下る部分）の縁と前面・後面の左右の辺（A・B）を中表に縫う。入隅 R%g は縫い代に切り込みを入れて沿わせる。" % r,
                   "左の縦の縫い目を縫うとき、底から %g mm（合印）の位置に持ち手の端 %g mm を、前・後それぞれ中表の間に挟み込んで一緒に縫う（返すと端面を回り込むループになる）。" % (hd["from_bottom_mm"], hd["seam_in_mm"]),
                   "本体の底の左右の端（C・D）を、中央ベルトの両端と縫う。",
                   "ファスナーを開けて表に返し、角を整える。"],
             figs=[sec_inner_seam(), sec_handle(D, hd["loop_out_mm"], hd["from_bottom_mm"])],
             check=["寸法 幅 %g × 高さ %g × マチ %g mm（± 3 mm）" % (W, H, D), "ファスナーが左下から右下まで開閉する"]),
        dict(title="裏地を作って付ける", parts=["lining_body", "lining_end", "inner_pocket", "zip_inner", "inner_loop"],
             text=["%s の後面に内ポケット（口 %g mm、%s）を付ける。" % (ref("lining_body"), ip["opening_mm"], ref("zip_inner")),
                   "前面の内側にループを縫い付ける（スナップの受けを打つ）。",
                   "%s（左右 2 枚）と縫い合わせて内袋にする。" % ref("lining_end"),
                   "内袋を外袋に入れ、上端をファスナーテープの内側にまつる（または縫う）。"],
             figs=[piece_svg(pc["lining_body"], max_h=200)],
             check=["裏地がファスナーに噛まない"]),
    ]

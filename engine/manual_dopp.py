"""組み立て説明書：ダブルジップ トラベルポーチ（dopp_kit）の工程・図。"""
from .manual import piece_svg, _svg, _t, _stitch_v, INK, MUTE, LEATHER, LINING, STITCH, JOIN

JOINNOTE = "展開した関係。ファスナーマチ（上面＋左端面）・右端マチ・本体（前・底・後）を、同じ文字の辺どうしで中縫いする。"


def spec_items(sp):
    s = sp["settings"]
    return [("素材", sp.get("plan", {}).get("material", "")), ("縫製", "中縫い（中表に縫って返す）"),
            ("縫い代", "%g mm" % s["seam_allowance_mm"]), ("ステッチ幅", "縁から %g mm" % s["stitch_inset_mm"]),
            ("稜線", "パイピング（要確認）"), ("右端の角", "R %g mm" % s.get("corner_radius_mm", 12)), ("接着", "ゴム系")]


def overview(W, H, G):
    k = 0.6
    o = ['<svg viewBox="0 0 420 330" width="420" height="330" role="img" aria-label="展開と接合の関係図">']
    bx, by, bw, bh = 150, 20, W * k * 0.6, (2 * H + G) * k * 0.6     # 本体（前・底・後）
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (bx, by, bw, bh, INK))
    for f, lab in ((H / (2 * H + G), "底線"), ((H + G) / (2 * H + G), "底線")):
        y = by + bh * f
        o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="2 2"/>' % (bx, y, bx + bw, MUTE))
    o.append(_t(bx + bw / 2, by + bh * 0.2, "前面", 10, "middle")); o.append(_t(bx + bw / 2, by + bh * 0.5 + 4, "底", 10, "middle")); o.append(_t(bx + bw / 2, by + bh * 0.8, "後面", 10, "middle"))

    def edge(x1, y1, x2, y2, col, lab):
        o.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="4"/>' % (x1, y1, x2, y2, col))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        o.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s"/>' % (mx, my, col) + _t(mx, my + 3.5, lab, 10, "middle", "#fff"))
    edge(bx, by, bx + bw, by, JOIN[0], "A"); edge(bx, by + bh, bx + bw, by + bh, JOIN[1], "B")
    edge(bx + bw, by, bx + bw, by + bh, JOIN[2], "C"); edge(bx, by, bx, by + bh, JOIN[3], "D")
    # 右端マチ
    rx, rw, rh = bx + bw + 30, G * k * 0.6, H * k * 0.6
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="6" fill="#e9e5df" stroke="%s"/>' % (rx, by + 40, rw, rh, INK))
    edge(rx, by + 40, rx, by + 40 + rh, JOIN[2], "C")
    o.append(_t(rx + rw / 2, by + 40 + rh + 14, "右端マチ", 9, "middle"))
    # ファスナーマチ（上面＋左端面）
    zx, zw, zh = 20, G * k * 0.6, (W + H) * k * 0.6
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (zx, by, zw, zh, INK))
    for f in (0.13, 0.25, 0.75, 0.87):
        o.append('<path d="M%.1f,%.1f V%.1f" stroke="%s" stroke-dasharray="%s"/>' % (zx + zw * f, by, by + zh, "#8a8f97", "1 2"))
    o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="4 2"/>' % (zx, by + W * k * 0.6, zx + zw, MUTE))
    o.append(_t(zx + zw / 2, by + W * k * 0.3, "上面", 9, "middle")); o.append(_t(zx + zw / 2, by + W * k * 0.6 + 20, "左端面", 9, "middle"))
    edge(zx, by, zx, by + zh, JOIN[0], "A"); edge(zx + zw, by, zx + zw, by + zh, JOIN[1], "B")
    o.append(_t(zx + zw / 2, by + zh + 14, "ファスナーマチ", 9, "middle"))
    o.append(_t(210, 318, "A：前面の上辺＋左辺の前半　B：後面の上辺＋左辺の後半　C：右の辺（右端マチ）　D：底の左端", 8.5, "middle"))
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
    return [
        dict(title="裁断・漉き・印つけ", parts=list(pc),
             text=["全パーツを型紙どおりに裁つ（中縫いの縫い代 %g mm 込み）。パイピングは長いので2〜3本に分けて裁つ。" % SA,
                   "漉き：中縫いの縫い代は全体を 0.6 mm 程度に。持ち手・ループの貼り合わせ面は縁を 0.5 mm。",
                   "合印：本体の底線（前後 2 か所）と上下辺の中央、右端マチの3辺の中央。ファスナーマチの「左上の角」。"],
             figs=[piece_svg(pc["body"], hl=[("top", A, "A"), ("bottom", B, "B"), ("right", C, "C"), ("left", Dc, "D")], max_h=200)],
             check=["本体の長さ %g mm（前 %g＋底 %g＋後 %g）" % (2 * H + D, H, D, H)]),
        dict(title="持ち手・内側のループ", parts=["handle", "inner_loop"],
             text=["%s 2枚を貼り合わせ、全周を縫ってコバを磨く。" % ref("handle"),
                   "%s 2枚を貼り合わせて縫い、先端にスナップを打つ。" % ref("inner_loop")],
             figs=[piece_svg(pc["handle"], max_w=280, max_h=50), sec_handle(D, hd["loop_out_mm"], hd["from_bottom_mm"])],
             check=["持ち手のコバがなめらか"]),
        dict(title="ファスナーマチを組む", parts=["zip_side", "zip_a", "zip_b", "zip_band"],
             text=["%s 2本の引き手を、閉じたときに左端の下（左端面の下）に来る向きにそろえる。" % ref("zip_a").replace("（前）", ""),
                   "%s（幅 %g）の両縁をファスナーテープに貼り（ゴム系、中心の印を合わせて中央から端へ）、縁を務歯に突き合わせて、務歯のきわから %g mm を縫う。務歯が革の面とほぼ同じ高さに沈むこと。" % (ref("zip_band"), BW, ST),
                   "%s（幅 %g）を外側のテープに重ねて縫う。全体の幅が %g mm（マチ）になること。" % (ref("zip_side"), SW, D),
                   "ベルトの「左上の角」の線で折り、上面と左端面に分ける。"],
             figs=[piece_svg(pc["zip_band"], max_w=80, max_h=220), sec_zip_panel(SW, ZW, BW)],
             check=["幅 %g mm、長さ %g mm（上面 %g＋左端面 %g）" % (D, W + H, W, H)]),
        dict(title="外袋を縫う（中縫い）", parts=["body", "zip_side", "end_right", "piping"],
             text=["パイピングをファスナーマチの両縁と右端マチの周囲に仮止めする（要確認：芯なしの中縫いだけの場合は省く）。",
                   "本体の上辺＝A・下辺＝B をファスナーマチの両脇に、関係図の同じ文字どうしで中表に縫う。左上の角で本体の左辺（前・後の %g mm）へ続けて縫う。" % H,
                   "左の縦の縫い目を縫うとき、底から %g mm（合印）の位置に持ち手の端 %g mm を、前・後それぞれ中表の間に挟み込んで一緒に縫う（返すと端面を回り込むループになる）。" % (hd["from_bottom_mm"], hd["seam_in_mm"]),
                   "本体の底の左端（D）をファスナーマチの下端（ベルトの端）と縫う。",
                   "本体の右の辺（C）を右端マチの周囲と縫う（合印を合わせ、角R の縫い代に切り込み）。",
                   "ファスナーを開けて表に返し、角を整える。"],
             figs=[piece_svg(pc["end_right"], hl=[("left", C, "C")], max_w=110, max_h=150), sec_inner_seam(), sec_handle(D, hd["loop_out_mm"], hd["from_bottom_mm"])],
             check=["寸法 幅 %g × 高さ %g × マチ %g mm（± 3 mm）" % (W, H, D), "ファスナーが左下まで開閉する"]),
        dict(title="裏地を作って付ける", parts=["lining_body", "lining_end", "lining_left", "inner_pocket", "zip_inner", "inner_loop"],
             text=["%s の後面に内ポケット（口 %g mm、%s）を付ける。" % (ref("lining_body"), ip["opening_mm"], ref("zip_inner")),
                   "前面の内側にループを縫い付ける（スナップの受けを打つ）。",
                   "%s・%s と縫い合わせて内袋にする。" % (ref("lining_end"), ref("lining_left")),
                   "内袋を外袋に入れ、上端をファスナーテープの内側にまつる（または縫う）。"],
             figs=[piece_svg(pc["lining_body"], max_h=200)],
             check=["裏地がファスナーに噛まない"]),
    ]

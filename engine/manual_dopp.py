"""組み立て説明書：ダブルジップ トラベルポーチ（dopp_kit）の工程・図。"""
import math

from .manual import piece_svg, _svg, _t, _stitch_v, INK, MUTE, LEATHER, LINING, STITCH, JOIN

JOINNOTE = "展開した関係。前面（後面も同じ）は上の2角を丸めた形。その左辺→上辺→右辺（A・B）に、ファスナーマチ（左端面＋上面＋右端面のコの字）の脇を、同じ文字どうしで中縫いする。底の左右の端（C・D）はベルトの下端と縫う。"


def spec_items(sp):
    s = sp["settings"]
    return [("素材", sp.get("plan", {}).get("material", "")), ("縫製", "中縫い（中表に縫って返す）"),
            ("縫い代", "%g mm" % s["seam_allowance_mm"]), ("ステッチ幅", "縁から %g mm" % s["stitch_inset_mm"]),
            ("稜線", "パイピング（要確認）"), ("接着", "ゴム系")]


def overview(W, H, G):
    k = 0.6
    o = ['<svg viewBox="0 0 420 330" width="420" height="330" role="img" aria-label="展開と接合の関係図">']
    bx, by, bw, bh = 150, 20, W * k * 0.6, (2 * H + G) * k * 0.6     # 本体（前・底・後）
    rr = 20 * k * 0.6; hf = bh * H / (2 * H + G)
    o.append('<path d="M%.1f,%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f H%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f V%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f H%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f Z" fill="#e9e5df" stroke="%s"/>'
             % (bx, by + rr, rr, rr, bx + rr, by, bx + bw - rr, rr, rr, bx + bw, by + rr, by + bh - rr, rr, rr, bx + bw - rr, by + bh, bx + rr, rr, rr, bx, by + bh - rr, INK))
    for f, lab in ((H / (2 * H + G), "底線"), ((H + G) / (2 * H + G), "底線")):
        y = by + bh * f
        o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="2 2"/>' % (bx, y, bx + bw, MUTE))
    o.append(_t(bx + bw / 2, by + bh * 0.2, "前面", 10, "middle")); o.append(_t(bx + bw / 2, by + bh * 0.5 + 4, "底", 10, "middle")); o.append(_t(bx + bw / 2, by + bh * 0.8, "後面", 10, "middle"))

    def edge(x1, y1, x2, y2, col, lab, d=None, mx=None, my=None):
        o.append('<path d="%s" stroke="%s" stroke-width="4" fill="none"/>' % (d or "M%.1f,%.1f L%.1f,%.1f" % (x1, y1, x2, y2), col))
        mx, my = (x1 + x2) / 2 if mx is None else mx, (y1 + y2) / 2 if my is None else my
        o.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s"/>' % (mx, my, col) + _t(mx, my + 3.5, lab, 10, "middle", "#fff"))
    uA = "M%.1f,%.1f V%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f H%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f V%.1f" % (bx, by + hf, by + rr, rr, rr, bx + rr, by, bx + bw - rr, rr, rr, bx + bw, by + rr, by + hf)
    uB = "M%.1f,%.1f V%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f H%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f V%.1f" % (bx, by + bh - hf, by + bh - rr, rr, rr, bx + rr, by + bh, bx + bw - rr, rr, rr, bx + bw, by + bh - rr, by + bh - hf)
    edge(0, 0, 0, 0, JOIN[0], "A", uA, bx + bw / 2, by); edge(0, 0, 0, 0, JOIN[1], "B", uB, bx + bw / 2, by + bh)
    edge(bx + bw, by + hf, bx + bw, by + bh - hf, JOIN[2], "C"); edge(bx, by + hf, bx, by + bh - hf, JOIN[3], "D")
    o.append(_t(bx + bw / 2, by + bh + 14, "本体（前・底・後）", 9, "middle"))
    # ファスナーマチ（左端面＋上面＋右端面）
    zx, zw, zh = 20, G * k * 0.6, (2 * H + W) * k * 0.45
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (zx, by, zw, zh, INK))
    for f in (0.13, 0.25, 0.75, 0.87):
        o.append('<path d="M%.1f,%.1f V%.1f" stroke="%s" stroke-dasharray="%s"/>' % (zx + zw * f, by, by + zh, "#8a8f97", "1 2"))
    for f_ in (H / (2 * H + W), (H + W) / (2 * H + W)):
        o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="4 2"/>' % (zx, by + zh * f_, zx + zw, MUTE))
    o.append(_t(zx + zw / 2, by + zh * 0.12, "左端面", 9, "middle")); o.append(_t(zx + zw / 2, by + zh * 0.5, "上面", 9, "middle")); o.append(_t(zx + zw / 2, by + zh * 0.88, "右端面", 9, "middle"))
    edge(zx, by, zx, by + zh, JOIN[0], "A"); edge(zx + zw, by, zx + zw, by + zh, JOIN[1], "B")
    o.append(_t(zx + zw / 2, by + zh + 14, "ファスナーマチ", 9, "middle"))
    o.append(_t(210, 306, "A：前面の左辺・上辺・右辺（上の角は丸み）　B：後面の同じ辺（ファスナーマチの脇）", 8.5, "middle"))
    o.append(_t(210, 320, "C・D：底の左右の端（ベルトの下端）", 8.5, "middle"))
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
    R = s.get("corner_radius_mm", 20); LB = 2 * H + D
    LZ = round(2 * (H - R) + (W - 2 * R) + math.pi * R, 1)

    def uedge(y0, sg):                                 # 前面（y0=0）・後面（y0=LB）の左辺→上辺（丸み）→右辺
        pts = [(0, y0 + sg * H)]
        for cx, a0, a1 in ((R, 180, 270), (W - R, 270, 360)):
            for i in range(9):
                a = math.radians(a0 + (a1 - a0) * i / 8)
                pts.append((cx + R * math.cos(a), y0 + sg * (R + R * math.sin(a))))
        return pts + [(W, y0 + sg * H)]
    return [
        dict(title="裁断・漉き・印つけ", parts=list(pc),
             text=["全パーツを型紙どおりに裁つ（中縫いの縫い代 %g mm 込み）。パイピングは長いので2〜3本に分けて裁つ。" % SA,
                   "漉き：中縫いの縫い代は全体を 0.6 mm 程度に。持ち手・ループの貼り合わせ面は縁を 0.5 mm。",
                   "合印：本体の底線（前後 2 か所）、上下辺の中央、角の丸みの始まり（4 か所×2）、持ち手の位置。ファスナーマチの「角の丸み 始まり／終わり」。"],
             figs=[piece_svg(pc["body"], hl=[(uedge(0, 1), A, "A"), (uedge(LB, -1), B, "B"), ([(W, H), (W, H + D)], C, "C"), ([(0, H), (0, H + D)], Dc, "D")], max_h=200)],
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
                   "「角の丸み 始まり／終わり」の間を本体の角 R%g に沿わせて曲げ、左端面・上面・右端面のコの字にする（折り目は付けない）。" % R],
             figs=[piece_svg(pc["zip_band"], max_w=80, max_h=220), sec_zip_panel(SW, ZW, BW)],
             check=["幅 %g mm、長さ %g mm（前面の左辺＋上辺＋右辺を角の丸みに沿って測った長さ）" % (D, LZ)]),
        dict(title="外袋を縫う（中縫い）", parts=["body", "zip_side", "zip_band", "piping"],
             text=["パイピングをファスナーマチの両縁と両端の底の縫い目に仮止めする（要確認：芯なしの中縫いだけの場合は省く）。",
                   "前面の左辺→上辺→右辺（A）と後面の同じ辺（B）を、ファスナーマチの両脇に中表で縫う。角の丸みの合印を合わせ、丸みの所は縫い代に 5 mm 間隔で切り込みを入れて沿わせる。",
                   "左の縦の縫い目を縫うとき、底から %g mm（合印）の位置に持ち手の端 %g mm を、前・後それぞれ中表の間に挟み込んで一緒に縫う（返すと端面を回り込むループになる）。" % (hd["from_bottom_mm"], hd["seam_in_mm"]),
                   "本体の底の左右の端（C・D）を、ファスナーマチの両端（ベルトの下端）と縫う。",
                   "ファスナーを開けて表に返し、角を整える。"],
             figs=[sec_inner_seam(), sec_handle(D, hd["loop_out_mm"], hd["from_bottom_mm"])],
             check=["寸法 幅 %g × 高さ %g × マチ %g mm（± 3 mm）" % (W, H, D), "ファスナーが左下まで開閉する"]),
        dict(title="裏地を作って付ける", parts=["lining_body", "lining_end", "inner_pocket", "zip_inner", "inner_loop"],
             text=["%s の後面に内ポケット（口 %g mm、%s）を付ける。" % (ref("lining_body"), ip["opening_mm"], ref("zip_inner")),
                   "前面の内側にループを縫い付ける（スナップの受けを打つ）。",
                   "%s（左右 2 枚）と縫い合わせて内袋にする。" % ref("lining_end"),
                   "内袋を外袋に入れ、上端をファスナーテープの内側にまつる（または縫う）。"],
             figs=[piece_svg(pc["lining_body"], max_h=200)],
             check=["裏地がファスナーに噛まない"]),
    ]

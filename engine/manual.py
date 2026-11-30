"""組み立て説明書（革職人向け）。型紙と同じ仕様書から、工程ごとの指示・部品図・断面図を作る。

出力：HTML（GitHub Pages で見る）と、同じ内容の A4 PDF（印刷用、ヘッドレスブラウザで書き出し）。
"""
import json
import shutil
import subprocess
import tempfile
from html import escape as e
from pathlib import Path

from .model import Pattern, Piece

# ---------------------------------------------------------------------------
# 色（印刷でも区別できる組み合わせ）
# ---------------------------------------------------------------------------
INK, MUTE, LEATHER, LINING, GLUE, STITCH = "#1d2024", "#7b818a", "#3b3f45", "#2f6db5", "#d08a1e", "#b23a2a"
JOIN = ["#c0392b", "#1f7a4c", "#2f6db5", "#8e44ad", "#b7791f"]   # 合わせる辺の色（A, B, C…）


# ---------------------------------------------------------------------------
# 部品図：型紙の仕上がり線を縮小して描き、合わせる辺に色を付ける
# ---------------------------------------------------------------------------
def _edge(p: Piece, side):
    xs = [q[0] for q in p.finished]; ys = [q[1] for q in p.finished]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return {"top": [(x0, y0), (x1, y0)], "bottom": [(x0, y1), (x1, y1)],
            "left": [(x0, y0), (x0, y1)], "right": [(x1, y0), (x1, y1)]}[side]


def piece_svg(p: Piece, hl=(), notes=(), max_w=230, max_h=200, extra=None):
    """hl: [(side か 点列, 色, ラベル)]。notes: [(点, 文字)]。"""
    xs = [q[0] for q in p.cut]; ys = [q[1] for q in p.cut]
    x0, y0, w, h = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
    k = min(max_w / w, max_h / h)
    pad = 26
    W, H = w * k + pad * 2, h * k + pad * 2 + 16
    T = lambda q: ((q[0] - x0) * k + pad, (q[1] - y0) * k + pad)
    path = lambda pts, close=True: "M" + " L".join("%.1f,%.1f" % T(q) for q in pts) + (" Z" if close else "")
    out = ['<svg viewBox="0 0 %.0f %.0f" width="%.0f" height="%.0f" role="img" aria-label="%s">' % (W, H, W, H, e(p.name))]
    out.append('<path d="%s" fill="#f3f1ee" stroke="%s" stroke-width="0.8" stroke-dasharray="3 2"/>' % (path(p.cut), MUTE))
    out.append('<path d="%s" fill="#e9e5df" stroke="%s" stroke-width="1.2"/>' % (path(p.finished), INK))
    for a, b, _ in p.folds:
        out.append('<path d="%s" stroke="%s" stroke-width="0.8" stroke-dasharray="6 2 1 2" fill="none"/>' % (path([a, b], False), "#9a4a3a"))
    for a, b, _ in p.guides:
        out.append('<path d="%s" stroke="%s" stroke-width="0.7" stroke-dasharray="1.5 1.5" fill="none"/>' % (path([a, b], False), MUTE))
    for pts in p.inner_cuts:
        out.append('<path d="%s" stroke="%s" stroke-width="1.2" fill="none"/>' % (path(pts, False), INK))
    for pts, _ in p.places:
        out.append('<path d="%s" stroke="#1f7a4c" stroke-width="0.8" stroke-dasharray="3 2" fill="none"/>' % path(pts))
    for a, b in p.notches:
        out.append('<path d="%s" stroke="%s" stroke-width="1.6" fill="none"/>' % (path([a, b], False), INK))
    for spec, col, lab in hl:
        pts = _edge(p, spec) if isinstance(spec, str) else spec
        out.append('<path d="%s" stroke="%s" stroke-width="4" stroke-linecap="round" fill="none" opacity="0.85"/>' % (path(pts, False), col))
        mx = sum(T(q)[0] for q in pts) / len(pts); my = sum(T(q)[1] for q in pts) / len(pts)
        out.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s"/><text x="%.1f" y="%.1f" font-size="10" font-weight="700" fill="#fff" text-anchor="middle">%s</text>'
                   % (mx, my, col, mx, my + 3.5, e(lab)))
    for q, t in notes:
        x, y = T(q)
        out.append('<text x="%.1f" y="%.1f" font-size="9" fill="%s" text-anchor="middle">%s</text>' % (x, y, INK, e(t)))
    if extra:
        out.append(extra(T, k))
    out.append('<text x="%.1f" y="%.1f" font-size="10.5" font-weight="700" fill="%s" text-anchor="middle">%s</text>' % (W / 2, H - 6, INK, e(p.name)))
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 断面図（縮尺なしの模式図）
# ---------------------------------------------------------------------------
def _stitch_v(x, y0, y1):
    return '<path d="M%.1f,%.1f V%.1f" stroke="%s" stroke-width="1.6" stroke-dasharray="3 2"/>' % (x, y0, y1, STITCH)


def _svg(w, h, body, label):
    return ('<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">%s'
            '<text x="%d" y="%d" font-size="10.5" font-weight="700" fill="%s" text-anchor="middle">%s</text></svg>'
            % (w, h, w, h, e(label), body, w // 2, h - 6, INK, e(label)))


def _t(x, y, s, size=9, anchor="start", col=INK):
    return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s">%s</text>' % (x, y, size, col, anchor, e(s))


def sec_edge_turn(E, SK):
    b = []
    b.append('<path d="M20,60 H170 Q182,60 182,52 Q182,44 170,44 H120" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append('<path d="M120,47 H168" stroke="%s" stroke-width="2" stroke-dasharray="2 2"/>' % GLUE)
    b.append('<path d="M120,72 H182" stroke="%s" stroke-width="1"/><path d="M120,68 V76 M182,68 V76" stroke="%s"/>' % (MUTE, MUTE))
    b.append(_t(151, 86, "ヘリ返し %g mm" % E, anchor="middle"))
    b.append('<path d="M90,30 H182" stroke="%s"/><path d="M90,26 V34 M182,26 V34" stroke="%s"/>' % (MUTE, MUTE))
    b.append(_t(136, 24, "漉き幅 %g mm（端 0.4〜0.5 mm）" % SK, anchor="middle"))
    b.append(_t(24, 54, "表"))
    b.append(_t(186, 40, "接着", col=GLUE))
    return _svg(220, 110, "".join(b), "ヘリ返し")


def sec_outside_seam(ST):
    b = []
    b.append('<path d="M20,40 H150 Q160,40 160,46 Q160,52 150,52 H120" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append('<path d="M20,74 H150 Q160,74 160,68 Q160,62 150,62 H120" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append(_stitch_v(156 - ST * 4, 34, 80))
    b.append(_t(24, 34, "前面（表）")); b.append(_t(24, 92, "マチ（表）"))
    b.append(_t(166, 60, "外表に合わせて"))
    b.append(_t(166, 72, "縁から %g mm を縫う" % ST))
    b.append(_t(166, 84, "→ 角に立ち上がる縫い目", col=STITCH))
    return _svg(280, 110, "".join(b), "外表合わせ（角・マチの縫い目）")


def sec_open_seam(BS):
    b = []
    b.append('<path d="M20,40 H120 V70" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append('<path d="M220,40 H128 V70" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append(_stitch_v(124, 36, 50))
    b.append('<path d="M120,74 L100,74 M128,74 L148,74" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append(_t(60, 32, "前面＋底半分", anchor="middle")); b.append(_t(180, 32, "背面＋底半分", anchor="middle"))
    b.append(_t(124, 92, "中表に縫い、縫い代 %g mm を割って貼る" % BS, anchor="middle"))
    b.append(_t(124, 104, "（漉いて段差をなくす）", anchor="middle"))
    return _svg(250, 124, "".join(b), "底中心の割り縫い（一枚革風）")


def sec_facing(FD, FS):
    b = []
    b.append('<path d="M40,150 V30 Q40,20 50,20 Q60,20 60,30 V70" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append('<path d="M62,74 H90" stroke="%s" stroke-width="3"/>' % "#9aa0a6")
    b.append(_t(94, 77, "内ポケットのファスナー（背面のみ）"))
    b.append('<path d="M60,78 V150" stroke="%s" stroke-width="2.4" stroke-dasharray="5 3"/>' % LINING)
    b.append(_stitch_v(50, 64, 82))
    b.append(_t(30, 20, "口の折り山", anchor="end")); b.append(_t(30, 32, "（パイピングの可能性・要確認）", size=8, anchor="end", col=MUTE))
    b.append(_t(66, 46, "見返し %g mm（表革を内側へ折る）" % FD))
    b.append(_t(66, 120, "内袋（裏地）。上端 %g mm を見返し端に縫う" % FS, col=LINING))
    b.append(_t(34, 140, "外", anchor="end"))
    return _svg(420, 172, '<g transform="translate(120,0)">' + "".join(b) + "</g>", "口の断面（見返し・内ポケット・内袋）")


def sec_zip_window(gap):
    b = []
    for x0, d in ((30, 1), (190, -1)):
        xe = 110 - gap * 2 if d == 1 else 110 + gap * 2
        b.append('<path d="M%d,40 H%d Q%d,40 %d,48 Q%d,56 %d,56 H%d" fill="none" stroke="%s" stroke-width="4"/>' % (
            x0, xe, xe + 8 * d, xe + 8 * d, xe + 8 * d, xe, xe - 20 * d, LEATHER))
    b.append('<rect x="76" y="58" width="68" height="5" fill="#222"/><rect x="104" y="52" width="12" height="10" fill="#b8bcc2"/>')
    b.append(_stitch_v(86, 34, 66) + _stitch_v(134, 34, 66))
    b.append(_t(110, 26, "窓 幅 %g mm" % gap, anchor="middle"))
    b.append(_t(110, 82, "窓の3方を折り込み、ファスナーを貼ってから両側を縫う", anchor="middle"))
    return _svg(220, 102, "".join(b), "ファスナー窓の断面（マチ）")


def sec_handle(D, tw):
    b = []
    b.append('<circle cx="70" cy="56" r="30" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append('<circle cx="70" cy="50" r="12" fill="#cdbfa8" stroke="%s"/>' % MUTE)
    b.append('<rect x="52" y="64" width="36" height="7" fill="%s"/>' % "#5a5f66")
    b.append('<path d="M70,86 V94" stroke="%s" stroke-width="2" stroke-dasharray="2 1"/>' % STITCH)
    b.append(_t(110, 34, "巻き革（丸い筒 φ%g）" % D)); b.append(_t(110, 50, "芯 φ10"))
    b.append(_t(110, 68, "ベルト（幅 %g・2枚貼り）" % tw)); b.append(_t(110, 92, "内周側で合わせて1本ステッチ", col=STITCH))
    return _svg(250, 118, "".join(b), "持ち手の断面")


def sec_flap(F):
    b = []
    b.append('<path d="M20,70 H200" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append('<path d="M200,20 V60 Q200,74 186,74 H140" fill="none" stroke="%s" stroke-width="4"/>' % LEATHER)
    b.append(_stitch_v(150, 64, 82))
    b.append(_t(30, 62, "本体の底")); b.append(_t(206, 30, "マチ"))
    b.append(_t(120, 102, "回り込み代 %g mm を底に重ねてステッチ" % F, anchor="middle"))
    return _svg(240, 132, "".join(b), "マチ底の回り込み")


# ---------------------------------------------------------------------------
# 本文
# ---------------------------------------------------------------------------
def join_map(W, H, G, BH):
    """展開と接合の関係図：本体（前面・底・背面の一続き）の左右にマチ。同じ文字の辺を縫い合わせる。"""
    k = 0.55
    bx, by, bw, bh = 150, 20, W * k, 2 * BH * k
    gw, gh = G * k, H * k
    o = ['<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="接合の関係図">' % (bx * 2 + bw, by + bh + 40, bx * 2 + bw, by + bh + 40)]
    o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (bx, by, bw, bh, INK))
    for frac, lab in ((H / (2 * BH), "底線（前）"), (0.5, "底中心（割り縫い）"), ((H + G) / (2 * BH), "底線（後）")):
        y = by + bh * frac
        o.append('<path d="M%.1f,%.1f H%.1f" stroke="%s" stroke-dasharray="%s"/>' % (bx, y, bx + bw, MUTE if frac != 0.5 else STITCH, "2 2" if frac != 0.5 else "5 3"))
        o.append(_t(bx + bw / 2, y - 3, lab, size=8, anchor="middle", col=MUTE))
    o.append(_t(bx + bw / 2, by + bh * 0.22, "前面", size=11, anchor="middle"))
    o.append(_t(bx + bw / 2, by + bh * 0.5 + 14, "底", size=11, anchor="middle"))
    o.append(_t(bx + bw / 2, by + bh * 0.78, "背面", size=11, anchor="middle"))
    # gussets: left (no zip) and right (zip), aligned to the front panel height
    for gx, name, cols in ((bx - gw - 40, "マチ（ファスナーなし）", (JOIN[0], JOIN[1])), (bx + bw + 40, "マチ（ファスナー）", (JOIN[2], JOIN[3]))):
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#e9e5df" stroke="%s"/>' % (gx, by, gw, gh, INK))
        o.append(_t(gx + gw / 2, by + gh + 14, name, size=9, anchor="middle"))
    # edges and letters
    def edge(x1, y1, x2, y2, col, lab):
        o.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="4"/>' % (x1, y1, x2, y2, col))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        o.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s"/>' % (mx, my, col) + _t(mx, my + 3.5, lab, size=10, anchor="middle", col="#fff"))
    fh = H * k
    edge(bx, by, bx, by + fh, JOIN[0], "A"); edge(bx, by + bh - fh, bx, by + bh, JOIN[1], "B")
    edge(bx + bw, by, bx + bw, by + fh, JOIN[2], "C"); edge(bx + bw, by + bh - fh, bx + bw, by + bh, JOIN[3], "D")
    lg, rg = bx - gw - 40, bx + bw + 40
    edge(lg + gw, by, lg + gw, by + gh, JOIN[0], "A"); edge(lg, by, lg, by + gh, JOIN[1], "B")
    edge(rg, by, rg, by + gh, JOIN[2], "C"); edge(rg + gw, by, rg + gw, by + gh, JOIN[3], "D")
    o.append("</svg>")
    return "".join(o)


def build_steps(pattern: Pattern):
    sp = pattern.spec
    s, P = sp["settings"], sp["parts"]
    d = sp["dimensions_cm"]
    W, H, G = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    E, ST, SK = s["edge_turn_mm"], s["stitch_inset_mm"], s.get("skive_width_mm", 10)
    BS, F, FD, FS = s.get("bottom_seam_allowance_mm", 10), s.get("gusset_bottom_flap_mm", 15), s.get("facing_depth_mm", 15), s.get("facing_seam_mm", 5)
    LSA = s.get("lining_seam_allowance_mm", 10)
    gz = P["gusset_zip"]; zt, gap = gz["zipper"]["teeth_length_mm"], gz["zipper_gap_mm"]
    tab, h, c, ip = P["handle_tab"], P["handle"], P["clochette"], P["inner_pocket"]
    BH = H + G / 2
    pc = {p.pid: p for p in pattern.pieces}
    num = {p.pid: i for i, p in enumerate(pattern.pieces, 1)}
    ref = lambda pid: "【%d】%s" % (num[pid], pc[pid].name)
    A_, B_, C_, D_ = JOIN[:4]

    steps = []
    steps.append(dict(
        title="裁断・合印・漉き",
        parts=list(pc),
        text=[
            "全パーツを型紙の裁断線で裁つ。【枚数】は型紙の表示どおり（本体は同形2枚、持ち手ベルトは4枚＝2枚貼り×2本）。",
            "合印（短い切り込み）を入れる：本体の左右辺の「底線（口から %g mm）」、口と底中心の中央、マチの底辺の中央。" % H,
            "漉き：ヘリ返しする辺は漉き線まで（幅 %g mm、端 0.4〜0.5 mm）。底中心の縫い代 %g mm も割って薄く貼れるよう漉く。全体の厚みは %.1f mm。" % (SK, BS, s["leather_thickness_mm"]),
            "ステッチは全工程で縁から %g mm（型紙の紫の点線）。" % ST,
        ],
        figs=[piece_svg(pc["body_half"], hl=[("left", A_, "A"), ("right", B_, "B"), ("bottom", C_, "C")]),
              sec_edge_turn(E, SK)],
        check=["型紙と裁ったパーツを重ね、合印の位置がずれていないか"],
    ))
    steps.append(dict(
        title="本体：底中心を縫い合わせて一枚革風にする",
        parts=["body_half"],
        text=[
            "%s 2枚の下辺（底中心、図の C）同士を中表に合わせ、縫い代 %g mm で縫う。" % (ref("body_half"), BS),
            "縫い代を割り、両側へ接着して叩く。表から見て縫い目が目立たないこと。",
            "以後、この1枚を「本体」と呼ぶ（前面・底・背面の一続き、長さ %g mm）。" % (BH * 2),
        ],
        figs=[piece_svg(pc["body_half"], hl=[("bottom", C_, "C")], max_h=150), sec_open_seam(BS)],
        check=["本体の全長が %g mm（± 1 mm）" % (BH * 2), "底中心の段差がない"],
    ))
    steps.append(dict(
        title="ヘリ返し",
        parts=["body_half", "gusset_left", "gusset_zip"],
        text=[
            "本体の左右辺（A・B）と、マチ2枚の全辺をヘリ返しする（%g mm）。" % E,
            "角は型紙どおり45°に切り落としてあるので、寄せて折る（角の逃げ 1.5 mm）。",
            "本体の口（上辺）はまだ折らない（工程 8 で見返しとして折る）。",
        ],
        figs=[piece_svg(pc["gusset_left"], hl=[("left", A_, "A"), ("right", B_, "B"), ("bottom", D_, "D")], max_w=140), sec_edge_turn(E, SK)],
        check=["ヘリ返しの幅が全周で %g mm にそろっている" % E],
    ))
    steps.append(dict(
        title="ファスナー窓（マチ）",
        parts=["gusset_zip", "zip_gusset", "zip_stop_tab"],
        text=[
            "%s の中心のスリットを切り、下端をY字に切り込む（窓 幅 %g × 長さ %g mm、口から）。" % (ref("gusset_zip"), gap, zt),
            "窓の3方を裏へ折り込んで貼る。",
            "%s（両開き、スライダー2つ）を窓の裏に貼り、窓の両側と下端を縫う。スライダーは閉じた状態で2つとも上端。" % ref("zip_gusset"),
            "ファスナーの下端を %s で覆い、U字に縫う。" % ref("zip_stop_tab"),
        ],
        figs=[piece_svg(pc["gusset_zip"], max_w=150), sec_zip_window(gap)],
        check=["窓の両側の折り幅が左右同じ", "スライダーが2つとも引っかからずに動く"],
    ))
    steps.append(dict(
        title="内袋（裏地）と内ポケット",
        parts=["lining_body", "lining_gusset_left", "lining_gusset_zip", "inner_pocket", "zip_inner"],
        text=[
            "%s の背面側にタグを付ける（型紙の付け位置）。" % ref("lining_body"),
            "%s と %s・%s を中表に縫い代 %g mm で縫い、内袋にする（底線の合印をマチの底の角に合わせる）。" % (
                ref("lining_body"), ref("lining_gusset_left"), ref("lining_gusset_zip"), LSA),
            "ファスナー側マチの裏地はスリットの切り口をファスナーテープに縫い付ける。",
            "%s（口 %g mm）を背面の見返し端と内袋の上端の間に挟む準備をし、%s を付ける。" % (ref("zip_inner"), ip["opening_mm"], ref("inner_pocket")),
        ],
        figs=[piece_svg(pc["lining_body"], hl=[("left", A_, "A"), ("right", B_, "B")], max_h=170),
              piece_svg(pc["lining_gusset_left"], hl=[("left", A_, "A"), ("right", B_, "B")], max_w=110, max_h=170)],
        check=["内袋は表袋に貼らない（上端だけを見返しに縫い、あとは吊るす）"],
    ))
    steps.append(dict(
        title="持ち手",
        parts=["handle_belt", "handle_sleeve"],
        text=[
            "%s を2枚ずつ裏同士で貼り合わせ、全周を縫う（×2本）。コバを磨く。" % ref("handle_belt"),
            "ベルト中央の「巻き革端」の間（%g mm）に芯（%s）を置く。" % (h["sleeve_length_mm"], h.get("core", "丸芯")),
            "%s でベルトと芯を包み、丸い筒（φ%g）にして内周側で1本縫う。革を少し寄せてしわを出す。" % (ref("handle_sleeve"), h["sleeve_diameter_mm"]),
        ],
        figs=[piece_svg(pc["handle_belt"], max_w=300, max_h=60), piece_svg(pc["handle_sleeve"], max_w=200, max_h=80), sec_handle(h["sleeve_diameter_mm"], tab["width_mm"])],
        check=["巻き革の端から口までのベルトの長さが左右同じ（%g mm）" % tab["above_rim_mm"]],
    ))
    steps.append(dict(
        title="持ち手を本体に付ける",
        parts=["body_half", "handle_belt"],
        text=[
            "ベルトの両端 %g mm を、本体の前面・背面の「持ち手ベルト付け位置」（幅の %.1f%% と %.1f%%）にU字で縫い付ける。" % (
                tab["sewn_length_mm"], h["tab_centers_ratio"][0] * 100, h["tab_centers_ratio"][1] * 100),
            "口から上に %g mm 出す。前面と背面で高さをそろえる。" % tab["above_rim_mm"],
            "見返しを折る前に縫うので、U字の上端は口の位置まで（工程 8 で見返しと一緒に押さえる）。",
        ],
        figs=[piece_svg(pc["body_half"], max_h=170)],
        check=["左右の持ち手の付け位置が本体の中心線から対称"],
    ))
    steps.append(dict(
        title="口：見返しを折り、内袋と内ポケットを付ける",
        parts=["body_half", "lining_body", "zip_inner"],
        text=[
            "本体の口を見返しとして内側へ %g mm 折る（口の折り山はビード状になる）。" % FD,
            "背面側は、見返しの端と内袋の上端の間に内ポケットのファスナーを挟んで縫う。前面側は内袋の上端を見返しの端に直接縫う（縫い代 %g mm）。" % FS,
            "口を縁から %g mm でステッチする。" % ST,
        ],
        figs=[sec_facing(FD, FS)],
        check=["口の高さが前後で同じ", "内ポケットのファスナーが端まで開く"],
    ))
    steps.append(dict(
        title="マチを付ける（角の縫い目）",
        parts=["body_half", "gusset_left", "gusset_zip"],
        text=[
            "本体の左右の辺とマチの側辺を、関係図の同じ文字（A〜D）どうしで外表に合わせ、縁から %g mm で縫う。角に縫い目が立つ。" % ST,
            "本体の「底線」の合印をマチの底の角に合わせる。口からそろえて縫い下ろす。",
            "ファスナーなしのマチを左、ファスナーのマチを右に付ける（前から見て）。",
        ],
        figs=[piece_svg(pc["body_half"], hl=[("left", A_, "A")], max_h=150), piece_svg(pc["gusset_left"], hl=[("left", A_, "A")], max_w=110, max_h=150),
              sec_outside_seam(ST)],
        check=["4つの角の縫い目がまっすぐ立っている", "マチの口の高さが本体と同じ"],
    ))
    steps.append(dict(
        title="マチの底を回り込ませる",
        parts=["gusset_left", "gusset_zip", "body_half"],
        text=[
            "マチの下端の回り込み代 %g mm（D）を底線で折り、本体の底の「マチ回り込み」の位置に重ねて縫う。" % F,
            "マチ底の中央の合印を本体の底中心の縫い目に合わせる。",
        ],
        figs=[piece_svg(pc["gusset_left"], hl=[("bottom", D_, "D")], max_w=110, max_h=150), sec_flap(F)],
        check=["底を置いたときに4隅が浮かない"],
    ))
    steps.append(dict(
        title="クロシェット・仕上げ",
        parts=["clochette", "clochette_strap"],
        text=[
            "%s 2枚を貼り合わせ、下部にカシメ（ゴールド）を打つ。コバ仕上げ。" % ref("clochette"),
            "%s（%g mm）を二つ折りにし、前面右の持ち手ベルトに口の少し上でひばり結びにする。クロシェットの上端が口から約 %g mm 下に来る長さに調整。" % (
                ref("clochette_strap"), c["strap_length_mm"], c.get("hang_drop_mm", 100)),
            "全体のコバを磨き、形を整える（角は手で起こして立たせる）。",
        ],
        figs=[piece_svg(pc["clochette"], max_w=80, max_h=110)],
        check=["寸法：幅 %g × 高さ %g × マチ %g mm（± 3 mm）" % (W, H, G)],
    ))
    return steps


EMBED_CSS = """
.manual { --m-ink:#1d2024; --m-muted:#5f6670; --m-line:#d7d9dd; --m-band:#f4f2ef; --m-accent:#8a4b2a;
  background:#ffffff; color:var(--m-ink); color-scheme:light; border-radius:8px; padding:16px; display:grid; gap:12px; }
.manual h3 { font-size:16px; margin:6px 0 0; display:flex; gap:10px; align-items:baseline; }
.manual h3 .no { font:700 20px ui-monospace,Menlo,monospace; color:var(--m-accent); }
.manual .meta, .manual .m-note, .manual .parts { color:var(--m-muted); font-size:12px; margin:0; background:none; border:0; padding:0; }
.manual .spec { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:6px 16px; padding:12px 14px; background:var(--m-band); border-radius:8px; font-size:13px; }
.manual .spec b { font-family:ui-monospace,Menlo,monospace; font-weight:600; }
.manual .legend { font-size:12px; color:var(--m-muted); display:flex; flex-wrap:wrap; gap:4px 14px; margin:0; }
.manual .legend i { display:inline-block; width:18px; height:0; border-top:3px solid; vertical-align:middle; margin-right:5px; }
.manual table { border-collapse:collapse; width:100%; font-size:13px; }
.manual th, .manual td { text-align:left; padding:5px 8px; border-bottom:1px solid var(--m-line); color:var(--m-ink); }
.manual th { color:var(--m-muted); font-weight:500; } .manual td.n { font-family:ui-monospace,Menlo,monospace; text-align:right; }
.manual .step { border-top:2px solid var(--m-ink); padding:12px 0 4px; }
.manual .body { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:16px; align-items:start; }
.manual ol.do { margin:0; padding-left:1.4em; display:grid; gap:4px; font-size:14px; }
.manual .figs { display:flex; flex-wrap:wrap; gap:10px; justify-content:center; min-width:0; }
.manual .figs svg, .manual .overview svg { max-width:100%; height:auto; }
.manual .check { margin:10px 0 0; padding:8px 12px; background:var(--m-band); border-left:3px solid var(--m-accent); font-size:13px; }
.manual .check b { color:var(--m-accent); }
.manual .overview { display:grid; grid-template-columns:minmax(0,0.8fr) minmax(0,1.2fr); gap:16px; align-items:center; }
.manual .overview img { width:100%; height:auto; border-radius:8px; background:#eceef0; }
@media (max-width:700px) { .manual .body, .manual .overview { grid-template-columns:1fr; } }
"""


PAGE = """<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name}｜組み立て説明書</title>
<style>
:root {{ --ink:#1d2024; --muted:#5f6670; --line:#d7d9dd; --bg:#ffffff; --band:#f4f2ef; --accent:#8a4b2a; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:14px/1.75 "Hiragino Sans","Noto Sans JP",system-ui,sans-serif;
  padding-left:max(16px, env(safe-area-inset-left,0px)); padding-right:max(16px, env(safe-area-inset-right,0px)); }}
.wrap {{ max-width:900px; margin:0 auto; padding-block:24px 48px; }}
h1 {{ font-size:24px; margin:0 0 4px; }} h2 {{ font-size:17px; margin:0; display:flex; gap:10px; align-items:baseline; }}
h2 .no {{ font:700 22px ui-monospace,Menlo,monospace; color:var(--accent); }}
.meta {{ color:var(--muted); font-size:13px; margin:0 0 16px; }}
.spec {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:6px 16px; padding:12px 14px; background:var(--band); border-radius:8px; font-size:13px; margin-bottom:16px; }}
.spec b {{ font-family:ui-monospace,Menlo,monospace; font-weight:600; }}
.legend {{ font-size:12px; color:var(--muted); display:flex; flex-wrap:wrap; gap:4px 14px; margin:0 0 20px; }}
.legend i {{ display:inline-block; width:18px; height:0; border-top:3px solid; vertical-align:middle; margin-right:5px; }}
table {{ border-collapse:collapse; width:100%; font-size:13px; margin-bottom:24px; }}
th, td {{ text-align:left; padding:5px 8px; border-bottom:1px solid var(--line); }} th {{ color:var(--muted); font-weight:500; }}
td.n {{ font-family:ui-monospace,Menlo,monospace; text-align:right; }}
.step {{ border-top:2px solid var(--ink); padding:14px 0 18px; break-inside:avoid; page-break-inside:avoid; }}
.parts {{ font-size:12px; color:var(--muted); margin:4px 0 8px; }}
.body {{ display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:16px; align-items:start; }}
@media (max-width:700px) {{ .body {{ grid-template-columns:1fr; }} }}
ol.do {{ margin:0; padding-left:1.4em; display:grid; gap:4px; }}
.figs {{ display:flex; flex-wrap:wrap; gap:10px; justify-content:center; }}
.figs svg {{ max-width:100%; height:auto; }}
.check {{ margin:10px 0 0; padding:8px 12px; background:var(--band); border-left:3px solid var(--accent); font-size:13px; }}
.check b {{ color:var(--accent); }}
.note {{ font-size:12px; color:var(--muted); }}
.overview {{ display:grid; grid-template-columns:minmax(0,0.8fr) minmax(0,1.2fr); gap:16px; align-items:center; margin:8px 0 20px; }}
.overview img {{ width:100%; height:auto; border-radius:8px; background:#eceef0; }} .overview svg {{ max-width:100%; height:auto; }}
@media (max-width:700px) {{ .overview {{ grid-template-columns:1fr; }} }}
@page {{ size:A4; margin:12mm; }}
@media print {{ body {{ padding:0; font-size:12px; }} .wrap {{ padding:0; max-width:none; }} a {{ color:inherit; text-decoration:none; }} }}
</style></head><body><div class="wrap">
<h1>{name}　組み立て説明書</h1>
<p class="meta">仕上がり 幅 {W:g} × 高さ {H:g} × マチ {G:g} mm ／ 型紙・資材表と同じ仕様書から生成 ／ 部品番号【n】は下の部品表の番号</p>
<div class="spec">{spec}</div>
<p class="legend"><span><i style="border-color:#1d2024"></i>仕上がり線</span><span><i style="border-color:#7b818a;border-top-style:dashed"></i>裁断線</span>
<span><i style="border-color:#9a4a3a;border-top-style:dashed"></i>折り線</span><span><i style="border-color:#1f7a4c;border-top-style:dashed"></i>付け位置</span>
<span><i style="border-color:#c0392b;border-top-width:5px"></i>色付きの太線＝合わせる辺（同じ文字同士を合わせる）</span><span><i style="border-color:#b23a2a;border-top-style:dashed"></i>ステッチ（断面図）</span></p>
<h2>完成図と各部の関係</h2>
<div class="overview">{finished}<div>{joinmap}<p class="note">{joinnote}</p></div></div>
<h2>部品表</h2>
<table><thead><tr><th>番号</th><th>部品</th><th>素材</th><th>枚数</th><th>仕上がり mm</th></tr></thead><tbody>{parts}</tbody></table>
{steps}
<p class="note">断面図は縮尺なしの模式図。寸法は型紙（原寸 SVG / A4 PDF）を正とする。「要確認」は写真だけでは決めきれない箇所。</p>
</div></body></html>
"""


def write_manual(pattern: Pattern, out_dir: Path, docs_page_dir: Path | None = None):
    sp = pattern.spec
    s, d = sp["settings"], sp["dimensions_cm"]
    import importlib
    mod_name = {"sacoche_fold_pouch": "manual_pouch", "dopp_kit": "manual_dopp", "card_wallet_spring": "manual_wallet"}.get(sp.get("template"))
    mod = importlib.import_module("." + mod_name, __package__) if mod_name else None   # 構造ごとの工程・図
    pouch = mod is not None
    manual_pouch = mod
    spec_items = mod.spec_items(sp) if mod else [("ヘリ返し", "%g mm" % s["edge_turn_mm"]), ("ステッチ幅", "縁から %g mm" % s["stitch_inset_mm"]),
                  ("漉き幅", "%g mm（端 0.4〜0.5）" % s.get("skive_width_mm", 10)), ("革の厚み", "%g mm" % s["leather_thickness_mm"]),
                  ("底中心の縫い代", "%g mm（割り）" % s.get("bottom_seam_allowance_mm", 10)), ("見返し", "%g mm" % s.get("facing_depth_mm", 15)),
                  ("内袋の縫い代", "%g mm" % s.get("lining_seam_allowance_mm", 10)), ("接着", "ゴム系")]
    spec_html = "".join("<div>%s <b>%s</b></div>" % (e(k), e(v)) for k, v in spec_items)
    rows = []
    for i, p in enumerate(pattern.pieces, 1):
        xs = [q[0] for q in p.finished]; ys = [q[1] for q in p.finished]
        rows.append('<tr><td class="n">%d</td><td>%s</td><td>%s</td><td class="n">%d</td><td class="n">%g × %g</td></tr>'
                    % (i, e(p.name), e(p.material), p.qty, round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1)))
    num = {p.pid: i for i, p in enumerate(pattern.pieces, 1)}
    name = {p.pid: p.name for p in pattern.pieces}
    st_html = []
    for i, st in enumerate((manual_pouch.build_steps if pouch else build_steps)(pattern), 1):
        parts = "使う部品：" + "、".join("【%d】%s" % (num[pid], name[pid]) for pid in st["parts"] if pid in num)
        st_html.append('<section class="step"><h2><span class="no">%02d</span>%s</h2><p class="parts">%s</p><div class="body"><ol class="do">%s</ol>'
                       '<div class="figs">%s</div></div><p class="check"><b>確認</b>　%s</p></section>'
                       % (i, e(st["title"]), e(parts), "".join("<li>%s</li>" % e(t) for t in st["text"]), "".join(st["figs"]),
                          "　／　".join(e(c) for c in st["check"])))
    W_, H_, G_ = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    prev = out_dir / "3D_完成図.png"
    viewer = out_dir / "3D_ビューア.html"
    if viewer.exists():
        cam = sp.get("look3d", {}).get("finished_camera") or (sp.get("views") or [{"camera": [560, 300, 780], "target": [0, 140, 0]}])[0]
        js_img = r"""
const { chromium } = require('playwright');
(async () => { const [, , html, png, c, t] = process.argv;
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 520, height: 600 }, deviceScaleFactor: 2 });
  await p.goto('file://' + html); await p.waitForFunction(() => window.__ready === true, null, { timeout: 90000 });
  await p.addStyleTag({ content: 'header,.bar{display:none!important}' });
  await p.evaluate(([c, t]) => window.__view(c, t), [JSON.parse(c), JSON.parse(t)]); await p.waitForTimeout(900);
  await p.screenshot({ path: png }); await b.close(); })();
"""
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "img.js"; f.write_text(js_img, encoding="utf-8")
            subprocess.run(["node", str(f), str(viewer.resolve()), str(prev.resolve()), json.dumps(cam["camera"]), json.dumps(cam["target"])],
                           check=False, capture_output=True, timeout=180)
    finished = ""
    if prev.exists():
        import base64
        finished = '<img alt="完成イメージ（3D）" src="data:image/png;base64,%s">' % base64.b64encode(prev.read_bytes()).decode()
    html = PAGE.format(name=e(sp["name"]), W=W_, H=H_, G=G_, finished=finished, joinnote=(mod.JOINNOTE if mod else "同じ文字の辺を外表で縫う（A・C＝前面の左右、B・D＝背面の左右）。マチの下端は底の左右に回り込む。"),
                       joinmap=(mod.overview(W_, H_, G_) if mod else join_map(W_, H_, G_, H_ + G_ / 2)),
                       spec=spec_html, parts="".join(rows), steps="".join(st_html))
    out_html = out_dir / "組み立て説明書.html"
    out_html.write_text(html, encoding="utf-8")
    # 資料ページに埋め込む部分（本文だけ。見出しは h3、色は .manual の中で固定）
    body = html.split('<div class="wrap">', 1)[1].rsplit("</div></body>", 1)[0]
    body = body.replace("<h2>", "<h3>").replace("</h2>", "</h3>")
    # 資料ページ側の section / .note の見た目を受けないよう、名前を変える
    body = body.replace('<section class="step">', '<div class="step">').replace("</section>", "</div>").replace('class="note"', 'class="m-note"')
    body = body.split("</h1>", 1)[1] if "</h1>" in body else body
    (out_dir / "組み立て説明書_埋め込み.html").write_text('<div class="manual">' + body + "</div>", encoding="utf-8")
    pdf = out_dir / "組み立て説明書.pdf"
    js = r"""
const { chromium } = require('playwright');
(async () => { const [, , html, pdf] = process.argv; const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + html); await p.pdf({ path: pdf, format: 'A4', printBackground: true, margin: { top: '12mm', bottom: '12mm', left: '12mm', right: '12mm' } });
  await b.close(); })();
"""
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "pdf.js"; f.write_text(js, encoding="utf-8")
        subprocess.run(["node", str(f), str(out_html.resolve()), str(pdf.resolve())], check=False, capture_output=True, timeout=120)
    if docs_page_dir:
        docs_page_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out_html, docs_page_dir / "manual.html")
        if pdf.exists():
            (docs_page_dir / "files").mkdir(exist_ok=True)
            shutil.copyfile(pdf, docs_page_dir / "files" / "manual.pdf")
    return out_html, pdf

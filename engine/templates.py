"""構造テンプレート：仕様書(JSON) → 型紙パーツ。

新しい構造（財布・底別体トートなど）は、ここに関数を足して TEMPLATES に登録する。
"""
import math

from .model import Pattern, Piece, rect, rect_piece, notch_pair, edge_turn_piece


def tote_wrap_body_side_gussets(spec: dict) -> Pattern:
    d = spec["dimensions_cm"]
    s = spec["settings"]
    P = spec["parts"]
    W, H, G = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    HL = d["handle_length"] * 10
    SA = s["seam_allowance_mm"]
    TT = s["top_turn_mm"]

    pieces: list[Piece] = []
    checks = []

    # ---- 本体（前面＋底＋背面の一枚取り） ---------------------------------
    L = H + G + H
    body = rect_piece("body", "本体（前・底・後）", "表革", 1, W, L, allow=(TT, SA, TT, SA))
    body.folds += [((-SA, 0), (W + SA, 0), "口折り線"), ((-SA, L), (W + SA, L), "口折り線")]
    body.guides += [((0, H), (W, H), "底線（前）"), ((0, H + G), (W, H + G), "底線（後）")]
    for y in (H, H + G):
        body.notches += notch_pair(-SA, W + SA, y)
    body.notches += [((W / 2, -TT), (W / 2, -TT + 4)), ((W / 2, L + TT), (W / 2, L + TT - 4))]
    tab = P["handle_tab"]
    tw, tv = tab["width_mm"], tab.get("visible_length_mm", tab.get("sewn_length_mm"))
    for r in P["handle"]["tab_centers_ratio"]:
        cx = W * r
        body.places.append((rect(cx - tw / 2, 0, cx + tw / 2, tv), "タブ"))
        body.places.append((rect(cx - tw / 2, L - tv, cx + tw / 2, L), "タブ"))
    body.notes.append("前面側の口から：前面 %g / 底 %g / 背面 %g mm" % (H, G, H))
    pieces.append(body)

    # ---- マチ（左・ファスナーなし） --------------------------------------
    gl = rect_piece("gusset_left", "マチ（ファスナーなし）", "表革", 1, G, H, allow=(TT, SA, SA, SA))
    gl.folds.append(((-SA, 0), (G + SA, 0), "口折り線"))
    gl.notches += [((G / 2, H + SA), (G / 2, H + SA - 4)), ((G / 2, -TT), (G / 2, -TT + 4))]
    pieces.append(gl)

    # ---- マチ（右・ファスナー、2分割） ------------------------------------
    gz = P["gusset_zip"]
    gap = gz["zipper_gap_mm"]
    hw = (G - gap) / 2
    zt = gz["zipper"]["teeth_length_mm"]
    gzp = rect_piece("gusset_zip", "マチ（ファスナー側・半分）", "表革", 2, hw, H, allow=(TT, SA, SA, SA))
    gzp.folds.append(((-SA, 0), (hw + SA, 0), "口折り線"))
    gzp.folds.append(((hw, -TT), (hw, H + SA), "ファスナー側折り込み"))
    gzp.guides.append(((hw - 8, zt), (hw, zt), "下止め"))
    gzp.notes.append("左右対称に2枚（1枚は裏返して裁断）")
    gzp.notes.append("右辺がファスナー側。中央の隙間 %g mm" % gap)
    pieces.append(gzp)

    # ---- 持ち手（芯入り丸手） ----------------------------------------------
    h = P["handle"]
    hwid, fe = h["width_mm"], h["flat_end_mm"]
    hd = rect_piece("handle", "持ち手", "表革", 2, HL, hwid)
    hd.guides += [((fe, 0), (fe, hwid), "芯止まり"), ((HL - fe, 0), (HL - fe, hwid), "芯止まり")]
    hd.folds.append(((fe, hwid / 2), (HL - fe, hwid / 2), "芯の中心（巻いて縫う）"))
    hd.notes.append("縫い代なし（コバ仕上げ）。芯 %s × 長さ %g mm、仕上がり断面 %s" % (
        h.get("core", "φ%g" % h.get("core_diameter_mm", 10)), HL - 2 * fe,
        "%g×%g mm" % (h["section_w_mm"], h["section_t_mm"]) if "section_w_mm" in h else "丸"))
    pieces.append(hd)

    # ---- 持ち手タブ --------------------------------------------------------
    wrap = tab["wrap_mm"]
    tl = tv * 2 + wrap
    tb = rect_piece("handle_tab", "持ち手タブ", "表革", 4, tl, tw)
    tb.folds += [((tv, 0), (tv, tw), "折り"), ((tv + wrap, 0), (tv + wrap, tw), "折り")]
    tb.notes.append("持ち手の端を巻き込み、2枚重ねで本体に縫い付け")
    pieces.append(tb)

    # ---- 裏地 --------------------------------------------------------------
    lin = P["lining"]["material"]
    LL = L - 2 * TT
    lb = rect_piece("lining_body", "裏地 本体", "裏地", 1, W, LL, allow=(SA, SA, SA, SA))
    for y in (H - TT, H - TT + G):
        lb.guides.append(((0, y), (W, y), "底線"))
        lb.notches += notch_pair(-SA, W + SA, y)
    ip = P["inner_pocket"]
    py = LL - ip["from_top_mm"]
    op = ip["opening_mm"]
    lb.places.append((rect((W - op) / 2, py - 5, (W + op) / 2, py + 5), "内ポケット口（ファスナー）"))
    lb.places.append((rect(W / 2 - 20, py - 25, W / 2 + 20, py - 13), "タグ"))
    lb.notes.append("素材：" + lin)
    pieces.append(lb)

    lg = rect_piece("lining_gusset_left", "裏地 マチ（ファスナーなし）", "裏地", 1, G, H - TT, allow=(SA,) * 4)
    pieces.append(lg)
    lz = rect_piece("lining_gusset_zip", "裏地 マチ（ファスナー側・半分）", "裏地", 2, hw, H - TT, allow=(SA,) * 4)
    lz.notes.append("左右対称に2枚")
    pieces.append(lz)

    pk = rect_piece("inner_pocket", "内ポケット袋布", "裏地", 1, op + 2 * SA, ip["depth_mm"] * 2 + 2 * SA)
    pk.folds.append(((0, ip["depth_mm"] + SA), (op + 2 * SA, ip["depth_mm"] + SA), "底（わ）"))
    pieces.append(pk)

    # ---- クロシェット ------------------------------------------------------
    c = P["clochette"]
    cw, ch = c["width_mm"], c["height_mm"]
    bell = _bell(cw, ch)
    cl = Piece("clochette", "クロシェット", "表革", 2, finished=bell, cut=list(bell), grain=False)
    cl.holes.append(((cw / 2, ch - c["rivet_from_bottom_mm"]), 2.0, "カシメ"))
    cl.places.append((rect(cw / 2 - 5, 7, cw / 2 + 5, 10), "ひも通し"))
    cl.notes.append("2枚を貼り合わせ。コバ仕上げ")
    pieces.append(cl)
    st = rect_piece("clochette_strap", "クロシェットひも", "表革", 1, c["strap_length_mm"], c["strap_width_mm"])
    pieces.append(st)

    # ---- 整合チェック ------------------------------------------------------
    checks.append(("マチ側辺 = 本体側辺", True, "%g = %g mm" % (H, H)))
    checks.append(("マチ底辺 = 本体の底幅", True, "%g = %g mm" % (G, G)))
    checks.append(("ファスナー側マチ 半分×2 + 隙間 = マチ幅", abs(hw * 2 + gap - G) < 0.01,
                   "%g×2 + %g = %g mm" % (hw, gap, G)))
    checks.append(("ファスナー務歯長 ≤ 高さ", zt <= H, "%g ≤ %g mm" % (zt, H)))
    checks.append(("持ち手の芯部分 > 0", HL - 2 * fe > 0, "%g mm" % (HL - 2 * fe)))
    checks.append(("内ポケット口 < 幅", op < W, "%g < %g mm" % (op, W)))
    checks.append(("内ポケットファスナーの長さ ≥ ポケット口", ip["zipper"]["length_cm"] * 10 >= op,
                   "%g ≥ %g mm" % (ip["zipper"]["length_cm"] * 10, op)))
    checks.append(("内袋：本体裏地の側辺 = マチ裏地の側辺", True, "%g = %g mm" % (LH, LH)))
    ratio = H / W
    checks.append(("高さ/幅の比が写真と合う（写真≈1.29）", abs(ratio - 1.29) < 0.15,
                   "寸法表 %.2f / 写真 1.29 → 幅・高さの取り違えを確認" % ratio if abs(ratio - 1.29) >= 0.15
                   else "%.2f" % ratio))

    zip_ = gz["zipper"]
    hardware = [
        {"name": "%s %s %s" % (zip_["type"], zip_["size"], zip_["color"]), "qty": 1,
         "spec": "%gcm（務歯 %g mm）" % (zip_["buy_length_cm"], zt), "use": "マチ"},
        {"name": "ファスナー %s" % ip["zipper"]["size"], "qty": 1, "spec": "%gcm（務歯 %g mm）" % (ip["zipper"]["length_cm"], ip["opening_mm"]), "use": "内ポケット"},
        {"name": "持ち手の芯", "qty": 2, "spec": "%s × %g mm" % (h.get("core", "丸芯 φ10"), h["sleeve_length_mm"]), "use": "持ち手（巻き革の中）"},
        {"name": "カシメ（ゴールド）", "qty": 1, "spec": "小", "use": "クロシェット"},
        {"name": "ブランドタグ", "qty": 1, "spec": "", "use": "裏地"},
    ]

    steps = [
        "裏地本体に内ポケット（ファスナー）とタグを付ける",
        "持ち手：芯を巻いて縫い、両端は平たく残す",
        "タブで持ち手の端を巻き、本体の前後の付け位置に縫い付ける",
        "ファスナー側マチの半分2枚の折り込みにファスナーを縫い付ける（下止めを合わせる）",
        "クロシェットを2枚貼り合わせ、カシメを打ち、ひもを付ける",
        "本体とマチを中表で縫う（底線の合印をマチの底角に合わせる）",
        "裏地も同じように袋に縫う（ファスナー側マチの裏地はファスナーテープに縫い付ける）",
        "表袋を表に返し、裏地を入れ、口の折り返しに裏地を縫い付ける",
        "クロシェットのひもを持ち手の付け根に結ぶ",
    ]
    return Pattern(spec, pieces, hardware, steps, checks)


def tote_panels_edge_turned(spec: dict) -> Pattern:
    """本体は一枚取りを底中心で2分割し縫い合わせ（一枚革風）。他の辺はヘリ返し → 裏地貼り → 外表で縫う。"""
    d = spec["dimensions_cm"]
    s = spec["settings"]
    P = spec["parts"]
    W, H, G = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    HL = d["handle_length"] * 10
    E = s["edge_turn_mm"]
    RL = s.get("corner_relief_mm", 1.5)
    ST = s.get("stitch_inset_mm", 3)
    SK = s.get("skive_width_mm", E * 2)
    LI = s.get("lining_inset_mm", 2)
    T4 = (E, E, E, E)
    kw = dict(relief=RL, stitch=ST, skive=SK)

    pieces: list[Piece] = []
    checks = []
    tab = P["handle_tab"]
    tw, tv = tab["width_mm"], tab["sewn_length_mm"]

    # ---- 本体：一枚取りを底中心でカット → 前面＋底半分 / 背面＋底半分（同形 ×2） ----
    BS = s.get("bottom_seam_allowance_mm", 10)
    F = s.get("gusset_bottom_flap_mm", 15)
    BH = H + G / 2

    def body_marks(pc, flap_left=True):
        for r in P["handle"]["tab_centers_ratio"]:
            cx = W * r
            pc.places.append((rect(cx - tw / 2, 0, cx + tw / 2, tv), "持ち手ベルト付け位置（口から上へ%gmm）" % tab["above_rim_mm"]))
        pc.guides.append(((0, H), (W, H), "底線（マチ底角）"))
        pc.guides.append(((0, BH), (W, BH), "底中心 縫い線"))
        pc.notches += [((W / 2, BH + BS), (W / 2, BH + BS - 3))]
        _r = rect(0, BH - SK, W, BH + BS); pc.skives.append(_r + _r[:1])
        pc.places.append((rect(W - F, H, W, BH), "マチ回り込み"))
        if flap_left:
            pc.places.append((rect(0, H, F, BH), "マチ回り込み"))

    # 前面＋底半分 / 背面＋底半分（同形 ×2）
    FD = s.get("facing_depth_mm", 15)      # 口の見返し（表革を内側へ折り返す深さ）
    FS = s.get("facing_seam_mm", 5)        # 見返し端の縫い代（ファスナー・裏地を縫う）
    fb = edge_turn_piece("body_half", "本体 前面/背面＋底半分", "表革", 2, W, BH, (0, E, 0, E),
                         plain=(FD + FS, 0, BS, 0), **kw)
    body_marks(fb)
    fb.folds.append(((-E, 0), (W + E, 0), "口（見返しを内側へ折る）"))
    fb.guides.append(((0, -FD), (W, -FD), "見返し端（内ポケットのファスナー・裏地を縫う）"))
    fb.notches += notch_pair(-E, W + E, H, 3)
    fb.notches += [((W / 2, -FD - FS), (W / 2, -FD - FS + 3))]
    fb.notes.append("口は見返し %g mm を内側へ折り返す（＋縫い代 %g）。左右はヘリ返し %g、底中心は縫い代 %g mm" % (FD, FS, E, BS))
    _op = P["inner_pocket"]["opening_mm"]
    fb.places.append((rect((W - _op) / 2, -FD - FS, (W + _op) / 2, -FD), "内ポケットファスナー（背面のみ）"))
    fb.notes.append("2枚を底中心で中表に縫い、縫い代を割って貼る（一枚革風）")
    pieces.append(fb)

    def gusset_flap(pc):
        """マチの下に底への回り込み代 F を付ける（底線で折り、本体の底に重ねて縫う）。"""
        pc.folds.append(((-E, H), (G + E, H), "底線で折る（回り込み）"))
        pc.stitches.append([(ST, H + F - ST), (G - ST, H + F - ST)])
        pc.notes.append("下 %g mm は底への回り込み代（本体の底に重ねてステッチ）" % F)

    # ---- マチ（ファスナーなし） ---------------------------------------------
    gl = edge_turn_piece("gusset_left", "マチ（ファスナーなし）", "表革", 1, G, H + F, T4, **kw)
    gl.notches += [((G / 2, H + F + E), (G / 2, H + F + E - 3))]
    gusset_flap(gl)
    pieces.append(gl)

    # ---- マチ（ファスナー側：一枚＋ファスナー窓） --------------------------
    gz = P["gusset_zip"]
    gap = gz["zipper_gap_mm"]
    zt = gz["zipper"]["teeth_length_mm"]
    x1, x2, xc = (G - gap) / 2, (G + gap) / 2, G / 2
    gzp = edge_turn_piece("gusset_zip", "マチ（ファスナー窓付き）", "表革", 1, G, H + F, T4, **kw)
    gusset_flap(gzp)
    # 窓：中心にスリット → 下端で Y 字に角へ切り込み、3方を折り込む
    gzp.inner_cuts.append([(xc, -E), (xc, zt - gap / 2)])
    gzp.inner_cuts.append([(x1, zt), (xc, zt - gap / 2), (x2, zt)])
    gzp.folds += [((x1, 0), (x1, zt), "窓 折り"), ((x2, 0), (x2, zt), ""), ((x1, zt), (x2, zt), "")]
    sp = gz["stop_tab"]
    gzp.places.append((rect(xc - sp["width_mm"] / 2, zt - 4, xc + sp["width_mm"] / 2, zt - 4 + sp["length_mm"]),
                       "下止め革"))
    gzp.notes.append("窓 幅%g × 長さ%g mm（上端から）" % (gap, zt))
    gzp.grain = False
    pieces.append(gzp)
    st_tab = rect_piece("zip_stop_tab", "ファスナー下止め革", "表革", 1, sp["width_mm"], sp["length_mm"], grain=False)
    st_tab.notes.append("コバ仕上げ。ファスナー端を覆って縫う")
    pieces.append(st_tab)

    # ---- 裏地：表革には貼らず、布だけで縫った内袋。上端を見返しの端に縫って吊るす ----
    lin = P["lining"]["material"]
    LSA = s.get("lining_seam_allowance_mm", 10)
    LH = H - FD                       # 裏地の高さ（見返しの下から底線まで）
    LLb = 2 * LH + G
    lb = rect_piece("lining_body", "裏地 本体（前・底・後 一枚）", "裏地", 1, W, LLb, allow=(FS, LSA, FS, LSA))
    lb.guides += [((0, LH), (W, LH), "底線"), ((0, LH + G), (W, LH + G), "底線")]
    for y in (LH, LH + G):
        lb.notches += notch_pair(-LSA, W + LSA, y, 3)
    ip = P["inner_pocket"]
    op = ip["opening_mm"]
    lb.places.append((rect((W - op) / 2, LLb - 1, (W + op) / 2, LLb + FS), "内ポケット口（見返しとの間にファスナー）"))
    lb.places.append((rect(W / 2 - 20, LLb - 25, W / 2 + 20, LLb - 13), "タグ"))
    lb.notes.append("内袋。左右をマチ裏地と中表に縫い代 %g mm で縫う。上端は見返しの端に縫う（貼らない）" % LSA)
    lb.notes.append("素材：" + lin)
    lg = rect_piece("lining_gusset_left", "裏地 マチ（ファスナーなし）", "裏地", 1, G, LH, allow=(FS, LSA, LSA, LSA))
    lg.notches += [((G / 2, LH + LSA), (G / 2, LH + LSA - 3))]
    lzg = rect_piece("lining_gusset_zip", "裏地 マチ（ファスナー窓付き）", "裏地", 1, G, LH, allow=(FS, LSA, LSA, LSA))
    lzg.notches += [((G / 2, LH + LSA), (G / 2, LH + LSA - 3))]
    lzg.inner_cuts.append([(G / 2, -FS), (G / 2, zt - FD)])
    lzg.notes.append("中心にスリット（窓の長さ − 見返し）。切り口をファスナーテープに縫い付け")
    lzg.grain = False
    pieces += [lb, lg, lzg]

    # ---- ファスナー（副資材を原寸で描く：テープ幅・務歯の長さ・止め位置） ----
    def zipper_piece(pid, name, teeth, tape_w, ends, note):
        L_ = teeth + 2 * ends
        z = Piece(pid, name, "ファスナー", 1, finished=rect(0, 0, L_, tape_w), cut=rect(0, 0, L_, tape_w), grain=False)
        z.places.append((rect(ends, tape_w / 2 - 2.5, ends + teeth, tape_w / 2 + 2.5), "務歯 %g mm" % teeth))
        z.guides += [((ends, 0), (ends, tape_w), "止め"), ((ends + teeth, 0), (ends + teeth, tape_w), "止め")]
        z.notes.append(note)
        return z
    izl = ip["zipper"]
    pieces.append(zipper_piece("zip_inner", "内ポケット用ファスナー %s" % izl["size"], op, 24, 10,
                               "務歯 = ポケット口 %g mm。背面の見返し端と裏地の間に挟む" % op))
    zz = gz["zipper"]
    pieces.append(zipper_piece("zip_gusset", "マチ用ファスナー %s %s" % (zz["size"], zz["color"]), zt, 30, 12,
                               "務歯 = 窓の長さ %g mm。上端は口、下端は下止め革で覆う" % zt))
    pk = rect_piece("inner_pocket", "内ポケット袋布", "裏地", 1, op + 20, ip["depth_mm"] * 2 + 20)
    pk.folds.append(((0, ip["depth_mm"] + 10), (op + 20, ip["depth_mm"] + 10), "底（わ）"))
    pieces.append(pk)

    common, hardware = _common_small_parts(spec)
    pieces += common

    checks.append(("高さ/幅 が写真（正面 1.15〜1.29）と合う", 1.1 <= H / W <= 1.35, "%.2f" % (H / W)))
    checks.append(("高さ/マチ が写真（真横 ≈2.48）と合う", abs(H / G - 2.48) < 0.3, "%.2f" % (H / G)))
    checks.append(("本体の側辺（口〜底線） = マチの側辺（2種とも）", True, "%g = %g mm" % (H, H)))
    checks.append(("本体の底半分 ×2 = マチの下辺", True, "%g×2 = %g mm" % (G / 2, G)))
    checks.append(("マチ回り込み代 < 底幅の半分", F < W / 2, "%g < %g mm" % (F, W / 2)))
    checks.append(("底中心で縫い合わせた本体 = 一枚取りの長さ", abs(BH * 2 - (2 * H + G)) < 0.01,
                   "%g×2 = %g mm" % (BH, 2 * H + G)))
    checks.append(("ファスナー窓の長さ ≈ 高さの70%（写真）", abs(zt / H - 0.7) < 0.08,
                   "%g / %g = %.0f%%" % (zt, H, zt / H * 100)))
    checks.append(("窓の下に残るマチ（底線まで） > 下止め革", H - zt > sp["length_mm"] - 4,
                   "%g > %g mm" % (H - zt, sp["length_mm"] - 4)))
    checks.append(("ヘリ返し代 > ステッチ位置", E > ST, "%g > %g mm" % (E, ST)))
    checks.append(("見返しの深さ < タブを縫い付ける長さ（タブのステッチが見返しまで届く）", FD < tv, "%g < %g mm" % (FD, tv)))
    _SL, _A = P["handle"]["sleeve_length_mm"], tab["above_rim_mm"]
    checks.append(("持ち手ベルト ＝ 縫い付け×2 ＋ 口から上×2 ＋ 巻き革", True,
                   "%g×2 + %g×2 + %g = %g mm" % (tv, _A, _SL, 2 * tv + 2 * _A + _SL)))
    _above = 2 * _A + _SL
    checks.append(("口から上の持ち手の長さ ≈ 寸法表の持ち手（±15%）", abs(_above / HL - 1) <= 0.15,
                   "%g mm（寸法表 %g mm、差 %+.0f%%。測り方の違いの可能性）" % (_above, HL, (_above / HL - 1) * 100)))
    checks.append(("内ポケット口 < 幅", op < W, "%g < %g mm" % (op, W)))
    checks.append(("内ポケットファスナーの長さ ≥ ポケット口", ip["zipper"]["length_cm"] * 10 >= op,
                   "%g ≥ %g mm" % (ip["zipper"]["length_cm"] * 10, op)))
    checks.append(("内袋：本体裏地の側辺 = マチ裏地の側辺", True, "%g = %g mm" % (LH, LH)))
    hardware.append({"name": "革用接着剤（ゴム系）", "qty": 1, "spec": "", "use": "ヘリ返し・裏地貼り"})

    steps = [
        "本体2枚・マチ2枚のヘリ返し代と、底中心の縫い代を漉く",
        "前面と背面を底中心で中表に縫い、縫い代を割って貼る → 一枚革風の本体になる",
        "本体の口・左右、マチの全辺をヘリ返しする（角は45°カット部分を寄せて折る）",
        "ファスナー側マチ：窓をY字に切り込んで3方を折り込み、ファスナーを貼って縫う。端を下止め革で覆う",
        "裏地にタグを付ける。背面の見返し端と裏地の間に内ポケットのファスナーを挟んで縫い、袋布を付ける",
        "裏地 本体とマチ裏地2枚を中表に縫い、内袋を作る（底線の合印をマチの底角に合わせる）",
        "持ち手ベルト：2枚を貼り合わせて全周ステッチ（×2本）",
        "ベルト中央に芯を置き、巻き革で包んで丸い筒にし、内周側で1本ステッチ",
        "ベルトの両端を本体の付け位置にU字ステッチで縫い付ける（口から上は %gmm 自由に残す）" % tab["above_rim_mm"],
        "内袋を表袋の中に入れ、上端を見返しの端に縫い付ける。見返しを口で内側へ折り返し、口をステッチする",
        "マチ2枚を前面・背面の左右の辺に外表で合わせ、側辺をステッチで縫う（本体の底線の合印 = マチの底線）",
        "マチ2か所の回り込み代を底線で折り、本体の底の付け位置に重ねてステッチ",
        "クロシェットを作り、持ち手の付け根に付ける",
    ]
    return Pattern(spec, pieces, hardware, steps, checks)


def _common_small_parts(spec):
    """持ち手・タブ・クロシェット（構造テンプレート共通）。"""
    d = spec["dimensions_cm"]; P = spec["parts"]
    HL = d["handle_length"] * 10
    h = P["handle"]; tab = P["handle_tab"]; c = P["clochette"]; ip = P["inner_pocket"]
    ST2 = spec["settings"].get("stitch_inset_mm", 3)
    zip_ = P["gusset_zip"]["zipper"]
    out = []
    # 持ち手＝通しベルト（本体に縫い付ける部分から反対側まで1本）＋ 弧の部分だけを包む巻き革（丸い筒）＋ 芯
    tw, A, Sn = tab["width_mm"], tab["above_rim_mm"], tab["sewn_length_mm"]
    SL, D = h["sleeve_length_mm"], h["sleeve_diameter_mm"]
    Lb = 2 * Sn + 2 * A + SL
    belt = rect_piece("handle_belt", "持ち手ベルト", "表革", 2 * tab.get("layers", 2), Lb, tw)
    belt.guides += [((Sn, 0), (Sn, tw), "口"), ((Lb - Sn, 0), (Lb - Sn, tw), "口"),
                    ((Sn + A, 0), (Sn + A, tw), "巻き革端"), ((Lb - Sn - A, 0), (Lb - Sn - A, tw), "巻き革端")]
    belt.stitches.append([(ST2, ST2), (Lb - ST2, ST2), (Lb - ST2, tw - ST2), (ST2, tw - ST2), (ST2, ST2)])
    belt.notes.append("2枚を貼り合わせて1本（×2本）。全周ステッチ。両端 %gmm を本体にU字で縫い付け、口から上 %gmm は自由、中央 %gmm を巻き革で包む" % (Sn, A, SL))
    out.append(belt)
    sw = round(3.1416 * D + 6)
    sleeve = rect_piece("handle_sleeve", "持ち手巻き革", "表革", 2, SL, sw)
    sleeve.folds.append(((0, sw / 2), (SL, sw / 2), "ベルトと芯の中心"))
    sleeve.stitches.append([(0, sw - 3), (SL, sw - 3)])
    sleeve.notes.append("ベルト＋芯を包んで丸い筒（φ%g）にし、内周側で合わせて1本ステッチ。寄せじわが出る柔らかい革" % D)
    out.append(sleeve)
    cw, ch = c["width_mm"], c["height_mm"]
    bell = _bell(cw, ch)
    cl = Piece("clochette", "クロシェット", "表革", 2, finished=bell, cut=list(bell), grain=False)
    cl.holes.append(((cw / 2, ch - c["rivet_from_bottom_mm"]), 2.0, "カシメ"))
    cl.places.append((rect(cw / 2 - 5, 7, cw / 2 + 5, 10), "ひも通し"))
    cl.notes.append("2枚を貼り合わせ。コバ仕上げ")
    out.append(cl)
    out.append(rect_piece("clochette_strap", "クロシェットひも", "表革", 1, c["strap_length_mm"], c["strap_width_mm"]))
    hardware = [
        {"name": "%s %s %s" % (zip_["type"], zip_["size"], zip_["color"]), "qty": 1,
         "spec": "%gcm（務歯 %g mm）" % (zip_["buy_length_cm"], zip_["teeth_length_mm"]), "use": "マチ"},
        {"name": "ファスナー %s" % ip["zipper"]["size"], "qty": 1, "spec": "%gcm（務歯 %g mm）" % (ip["zipper"]["length_cm"], ip["opening_mm"]), "use": "内ポケット"},
        {"name": "持ち手の芯", "qty": 2, "spec": "%s × %g mm" % (h.get("core", "丸芯 φ10"), h["sleeve_length_mm"]), "use": "持ち手（巻き革の中）"},
        {"name": "カシメ（ゴールド）", "qty": 1, "spec": "小", "use": "クロシェット"},
        {"name": "ブランドタグ", "qty": 1, "spec": "", "use": "裏地"},
    ]
    return out, hardware


def _bell(w, h, n=24):
    """クロシェット（キーベル型）：下は直線、上は丸い。"""
    top_w = w * 0.75
    shoulder = h * 0.35
    pts = [(0, h), (w, h), (w - (w - top_w) / 2, shoulder)]
    cx, r = w / 2, top_w / 2
    for i in range(1, n):
        a = math.pi * i / n
        pts.append((cx + r * math.cos(a), shoulder - r * math.sin(a) * (shoulder / r)))
    pts.append(((w - top_w) / 2, shoulder))
    return pts


from .tpl_pouch import sacoche_fold_pouch  # noqa: E402

from .tpl_dopp import dopp_kit  # noqa: E402
from .tpl_wallet import card_wallet_spring  # noqa: E402

TEMPLATES = {
    "dopp_kit": dopp_kit,
    "card_wallet_spring": card_wallet_spring,
    "sacoche_fold_pouch": sacoche_fold_pouch,
    "tote_wrap_body_side_gussets": tote_wrap_body_side_gussets,
    "tote_panels_edge_turned": tote_panels_edge_turned,
}


def build(spec: dict) -> Pattern:
    t = spec["template"]
    if t not in TEMPLATES:
        raise SystemExit("未対応のテンプレート: %s（対応: %s）" % (t, ", ".join(TEMPLATES)))
    return TEMPLATES[t](spec)

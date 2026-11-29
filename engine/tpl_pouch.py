"""構造テンプレート：折りたたみスマホショルダー（sacoche_fold_pouch）。

閉じた状態：前ポーチ（ファスナー付きの薄い袋）の後ろにフラップ（1枚の板）が重なる。
2つは上端のヒンジ（ウェビング）でつながり、下端はマグネットで留まる。開くとフラップが上へ倒れ、
内側にメッシュのファスナーポケット（フラップ）とスリットポケット2段（前ポーチの内面）が現れる。
ショルダーはヒンジのウェビング両端の Dカンにナスカンで付ける。生地はナイロン。縫い代は中表で縫い、端はバインダー始末。
"""
from .model import Pattern, Piece, rect, rect_piece, notch_pair


def _zip(pid, name, teeth, note, tape=24, ends=10):
    L = teeth + 2 * ends
    z = Piece(pid, name, "ファスナー", 1, finished=rect(0, 0, L, tape), cut=rect(0, 0, L, tape), grain=False)
    z.places.append((rect(ends, tape / 2 - 2, ends + teeth, tape / 2 + 2), "務歯 %g mm" % teeth))
    z.guides += [((ends, 0), (ends, tape), "止め"), ((ends + teeth, 0), (ends + teeth, tape), "止め")]
    z.notes.append(note)
    return z


def sacoche_fold_pouch(spec: dict) -> Pattern:
    d, s, P = spec["dimensions_cm"], spec["settings"], spec["parts"]
    W, H, D = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    SA = s["seam_allowance_mm"]                 # 縫い代
    ST = s["stitch_inset_mm"]
    BT = s.get("binding_width_mm", 12)          # バインダー仕上がり幅
    fp, sz, mp, fl, hg, stp = P["front_pocket"], P["side_zip"], P["mesh_pocket"], P["flap"], P["hinge"], P["strap"]
    slips, mag = P["slip_pockets"], P["magnet"]
    pieces, checks = [], []
    A4 = (SA, SA, SA, SA)

    # ---- 前ポーチ ----------------------------------------------------------
    fpn = rect_piece("front_panel", "前ポーチ 表パネル", "表地", 1, W, H, allow=A4)
    fy, fw, fx = fp["from_top_mm"], fp["opening_mm"], (W - fp["opening_mm"]) / 2
    fpn.places.append((rect(fx, fy - 5, fx + fw, fy + 5), "前ポケット口（窓 %g×10、ファスナー）" % fw))
    fpn.inner_cuts.append([(fx + 5, fy), (fx + fw - 5, fy)])
    fpn.inner_cuts.append([(fx, fy - 5), (fx + 5, fy), (fx, fy + 5)])
    fpn.inner_cuts.append([(fx + fw, fy - 5), (fx + fw - 5, fy), (fx + fw, fy + 5)])
    lg = P.get("logo", {})
    if lg:
        fpn.places.append((rect(W - 15 - lg["w_mm"], H - lg["from_bottom_mm"] - lg["h_mm"], W - 15, H - lg["from_bottom_mm"]), "ロゴ位置"))
    fpn.notches += notch_pair(-SA, W + SA, H / 2)
    fpn.notes.append("前ポケットは窓ファスナー。左辺にサイドファスナー（%gmm）" % sz["teeth_length_mm"])
    pieces.append(fpn)

    pb = rect_piece("front_pocket_bag", "前ポケット袋布", "裏地", 1, fw + 20, fp["depth_mm"] * 2)
    pb.folds.append(((0, fp["depth_mm"]), (fw + 20, fp["depth_mm"]), "底（わ）"))
    pb.notes.append("上端の片方を窓の上、もう片方を窓の下のファスナーテープに縫う")
    pieces.append(pb)

    fin = rect_piece("front_inner", "前ポーチ 内パネル（ポケット台）", "表地", 1, W, H, allow=A4)
    bb = slips["band_mm"]
    for i, top in enumerate(slips["tops_mm"]):
        fin.guides.append(((0, top), (W, top), "スリットポケット%d 口" % (i + 1)))
    fin.guides.append(((0, H - bb), (W, H - bb), "底バンド付け線"))
    fin.places.append((rect(W / 2 - mag["d_mm"] / 2, H - bb / 2 - mag["d_mm"] / 2, W / 2 + mag["d_mm"] / 2, H - bb / 2 + mag["d_mm"] / 2), "マグネット(凸)"))
    fin.places.append((rect(W - 50, 6, W - 10, 16), "織りネーム"))
    fin.notches += notch_pair(-SA, W + SA, H / 2)
    pieces.append(fin)

    for i, top in enumerate(slips["tops_mm"]):
        h = H - bb - top
        sp = rect_piece("slip_pocket_%d" % (i + 1), "スリットポケット%d（内面）" % (i + 1), "表地", 1, W, h * 2, allow=(0, SA, 0, SA))
        sp.folds.append(((-SA, h), (W + SA, h), "口（わ）"))
        sp.stitches.append([(0, h - ST - 6), (W, h - ST - 6)])
        sp.notes.append("二つ折り（口がわ）。下端は底バンドに挟み、左右は内パネルと一緒に縫う。口から%gmm下にステッチ" % (ST + 6))
        pieces.append(sp)
    band = rect_piece("bottom_band", "前ポーチ 底バンド", "表地", 1, W, bb, allow=A4)
    band.notes.append("ポケットの下端を覆う。中にマグネット(凸)を入れて円形にステッチ")
    pieces.append(band)

    # 通しマチ（上・右・下）とファスナーマチ（左）
    LG = W + H + W
    gu = rect_piece("gusset_u", "前ポーチ マチ（上・右・下）", "表地", 1, LG, D, allow=A4)
    gu.guides += [((W, 0), (W, D), "角"), ((W + H, 0), (W + H, D), "角")]
    gu.notches += [((W, -SA), (W, -SA + 3)), ((W + H, -SA), (W + H, -SA + 3))]
    gu.notes.append("上辺%g＋右辺%g＋下辺%g。両端はファスナーマチと縫い合わせる" % (W, H, W))
    pieces.append(gu)
    zg = rect_piece("gusset_zip", "前ポーチ ファスナーマチ（左）", "表地", 2, H, D / 2, allow=(SA, SA, 0, SA))
    zg.notes.append("2枚でサイドファスナー（務歯%gmm）を挟む" % sz["teeth_length_mm"])
    pieces.append(zg)

    # ---- フラップ -----------------------------------------------------------
    fo = rect_piece("flap_outer", "フラップ 外パネル（背面）", "表地", 1, W, H, allow=(0, 0, 0, 0))
    fo.guides.append(((0, fl["back_pocket_from_top_mm"]), (W, fl["back_pocket_from_top_mm"]), "背面ポケット口"))
    fo.notes.append("縫い代なし（周囲はバインダー始末 %gmm）" % BT)
    pieces.append(fo)
    bph = H - fl["back_pocket_from_top_mm"]
    bp = rect_piece("back_pocket", "背面ポケット", "表地", 1, W, bph + 20)
    bp.folds.append(((0, 20), (W, 20), "口の折り返し 20"))
    bp.stitches.append([(0, 20 - ST), (W, 20 - ST)])
    bp.notes.append("口を折り返して縫い、外パネルに重ねて周囲をバインダーで一緒に包む")
    pieces.append(bp)

    fi = rect_piece("flap_inner", "フラップ 内パネル（台）", "表地", 1, W, H)
    fi.places.append((rect(W / 2 - mag["d_mm"] / 2, H - fl["top_band_mm"] / 2 - mag["d_mm"] / 2, W / 2 + mag["d_mm"] / 2, H - fl["top_band_mm"] / 2 + mag["d_mm"] / 2), "マグネット(凹)"))
    fi.guides.append(((0, H - fl["top_band_mm"]), (W, H - fl["top_band_mm"]), "メッシュポケットのファスナー位置"))
    fi.guides.append(((0, fl["hinge_band_mm"]), (W, fl["hinge_band_mm"]), "ヒンジ側バンド"))
    fi.notes.append("上（0）がヒンジ側、下が先端（マグネット）。縫い代なし・周囲バインダー")
    pieces.append(fi)
    mh = H - fl["top_band_mm"] - fl["hinge_band_mm"]
    mesh = rect_piece("mesh_pocket", "メッシュポケット", "メッシュ", 1, W, mh)
    mesh.notes.append("先端側の辺をファスナーテープに縫う。他の3辺は台に重ねて一緒にバインダー")
    pieces.append(mesh)
    hb = rect_piece("hinge_band", "フラップ ヒンジ側バンド", "表地", 1, W, fl["hinge_band_mm"] + SA, allow=(0, 0, 0, 0))
    hb.notes.append("メッシュのヒンジ側の端を覆う（端を折って縫う）")
    pieces.append(hb)

    # ---- ヒンジとショルダー -------------------------------------------------
    hw_, loop = hg["webbing_mm"], hg["loop_mm"]
    hl = W + 2 * loop
    hgp = rect_piece("hinge_webbing", "ヒンジ ウェビング", "テープ", 1, hl, hw_, grain=False)
    hgp.guides += [((loop, 0), (loop, hw_), "本体の端"), ((hl - loop, 0), (hl - loop, hw_), "本体の端")]
    hgp.folds += [((loop / 2, 0), (loop / 2, hw_), "Dカンで折る"), ((hl - loop / 2, 0), (hl - loop / 2, hw_), "Dカンで折る")]
    hgp.notes.append("前ポーチ上端とフラップ上端を突き合わせ、上から重ねて縫う。両端はDカンを通して折り返す")
    pieces.append(hgp)
    sw, sl = stp["webbing_mm"], stp["cut_length_mm"]
    strap = rect_piece("strap", "ショルダー ウェビング", "テープ", 1, sl, sw, grain=False)
    strap.guides += [((30, 0), (30, sw), "ナスカン折り返し"), ((sl - 60, 0), (sl - 60, sw), "コキ")]
    strap.notes.append("片端：ナスカンに通して折り返し縫い。他端：コキ→ナスカン→コキに戻して縫い止め")
    pieces.append(strap)

    BL = 2 * (2 * H + W) + 2 * (W + H)
    pieces += [
        _zip("zip_front", "前ポケット用ファスナー %s" % fp["zip"], fw, "窓 %g mm に合わせる" % fw),
        _zip("zip_side", "サイドファスナー %s" % sz["zip"], sz["teeth_length_mm"], "前ポーチの左辺。上端のスライダーから下へ開く"),
        _zip("zip_mesh", "メッシュポケット用ファスナー %s" % mp["zip"], W - 2 * BT, "フラップの全幅（バインダーの内側）"),
    ]

    # ---- 整合チェック -------------------------------------------------------
    ph = P.get("fit_check_phone", {"name": "iPhone 16", "w_mm": 71.6, "h_mm": 147.6, "t_mm": 7.8})
    tops = slips["tops_mm"]
    checks.append(("前ポーチとフラップが同じ大きさ（閉じて重なる）", True, "%g × %g mm" % (W, H)))
    checks.append(("マグネット位置が閉じたとき重なる（ヒンジから同じ距離）", abs((H - bb / 2) - (H - fl["top_band_mm"] / 2)) < 3,
                   "前ポーチ %g / フラップ %g mm" % (H - bb / 2, H - fl["top_band_mm"] / 2)))
    checks.append(("マチ（上＋右＋下）＋ファスナー側 = 前パネル外周", True, "%g + %g = %g mm" % (LG, H, 2 * (W + H))))
    checks.append(("前ポケット口 < 幅", fw < W - 2 * SA, "%g < %g mm" % (fw, W - 2 * SA)))
    checks.append(("%s（%g×%g）がフラップと前ポーチの間に入る" % (ph["name"], ph["w_mm"], ph["h_mm"]),
                   ph["w_mm"] < W - 2 * BT and ph["h_mm"] < H, "幅 %g < %g、高さ %g < %g mm" % (ph["w_mm"], W - 2 * BT, ph["h_mm"], H)))
    checks.append(("スリットポケットは2段で、下の段ほど浅い", len(tops) == 2 and tops[1] > tops[0], "口 %s mm（ヒンジから）" % tops))
    mn, mx = stp["min_mm"], stp["max_mm"]
    adj_max = sl - 2 * 30 + 2 * stp["hook_mm"]
    adj_min = sl / 2 + 2 * stp["hook_mm"]
    checks.append(("ショルダーの長さが寸法表（約%g〜%g）に合う" % (mn / 10, mx / 10), abs(adj_max - mx) < 60 and abs(adj_min - mn) < 60,
                   "最短 約%.0f / 最長 約%.0f mm（ナスカン込み）" % (adj_min, adj_max)))

    hardware = [
        {"name": "ファスナー %s（コード引き手）" % fp["zip"], "qty": 1, "spec": "務歯 %g mm" % fw, "use": "前ポケット"},
        {"name": "ファスナー %s（コード引き手）" % sz["zip"], "qty": 1, "spec": "務歯 %g mm" % sz["teeth_length_mm"], "use": "前ポーチ（サイド）"},
        {"name": "ファスナー %s（コード引き手）" % mp["zip"], "qty": 1, "spec": "務歯 %g mm" % (W - 2 * BT), "use": "メッシュポケット"},
        {"name": "縫い込みマグネット", "qty": 1, "spec": "φ%g mm（凸凹1組）" % mag["d_mm"], "use": "フラップの留め"},
        {"name": "Dカン（樹脂）", "qty": 2, "spec": "内径 %g mm" % hw_, "use": "ヒンジ"},
        {"name": "ナスカン（回転式・樹脂）", "qty": 2, "spec": "%g mm" % sw, "use": "ショルダー"},
        {"name": "コキ（送りカン）", "qty": 1, "spec": "%g mm" % sw, "use": "ショルダー"},
        {"name": "ナイロンウェビング", "qty": 1, "spec": "%g mm × %g mm ＋ %g mm × %g mm" % (sw, sl, hw_, hl), "use": "ショルダー・ヒンジ"},
        {"name": "バインダーテープ（ナイロン）", "qty": 1, "spec": "%g mm 幅（仕上がり）× 約 %g mm" % (BT, BL), "use": "縁始末"},
        {"name": "織りネーム", "qty": 1, "spec": "", "use": "内面"},
        {"name": "ロゴ（ラバー）", "qty": 1, "spec": "%g × %g mm" % (lg.get("w_mm", 0), lg.get("h_mm", 0)), "use": "前面"},
    ]
    steps = [
        "前パネルに前ポケットの窓を切り、ファスナーを付け、袋布を付ける",
        "前パネルにロゴを付ける",
        "スリットポケット2枚を二つ折りにして口を縫い、内パネルに重ねる。底バンド（マグネット入り）で下端を押さえる。織りネームを付ける",
        "サイドファスナーをファスナーマチ2枚で挟んで縫い、通しマチとつないで輪にする",
        "前パネル・内パネルとマチを中表に縫い、縫い代をバインダーで包んで表に返す",
        "フラップ内パネル（マグネット入り）にメッシュポケットとファスナー、ヒンジ側バンドを付ける",
        "背面ポケットの口を縫い、外パネルに重ねる。外パネルと内パネルを外表に重ね、周囲（ヒンジ側以外）をバインダーで包む",
        "前ポーチ上端とフラップ上端をそろえ、ヒンジのウェビングを重ねて縫う。両端にDカンを通して折り返す",
        "ショルダーにコキ・ナスカンを付け、Dカンに掛ける",
    ]
    return Pattern(spec, pieces, hardware, steps, checks)

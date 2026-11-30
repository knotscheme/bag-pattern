"""構造テンプレート：折りたたみスマホショルダー（sacoche_fold_pouch）。革仕立て。

内側は1枚の長い「内側通しパネル」。上半分がフラップの内側（メッシュポケット）、下半分が前ポーチの内面（スリットポケット）。
中央（閉じたときの上端）で柔らかく折れ、フラップは裏面側から前ポーチを覆いかぶさるように包む（蓋をかぶせる形ではない）。
折り山の内側に革テープを渡し、その両端に Dカンを付けてショルダーを掛ける。下端はマグネットで留める。
前ポーチ：表パネル＋通しマチ（上・右・下）＋左のファスナーマチを内側通しパネルの下半分に外表で縫う。
フラップ：背面パネル（背面ポケット付き）を内側通しパネルの上半分に貼り合わせ、周囲をコバ仕上げ。
"""
from .model import Pattern, Piece, rect, rect_piece


def _zip(pid, name, teeth, note, tape=24, ends=10):
    L = teeth + 2 * ends
    z = Piece(pid, name, "ファスナー", 1, finished=rect(0, 0, L, tape), cut=rect(0, 0, L, tape), grain=False)
    z.places.append((rect(ends, tape / 2 - 2, ends + teeth, tape / 2 + 2), "務歯 %g mm" % teeth))
    z.guides += [((ends, 0), (ends, tape), "止め"), ((ends + teeth, 0), (ends + teeth, tape), "止め")]
    z.notes.append(note)
    return z


def _edge_stitch(p, w, h, inset):
    p.stitches.append([(inset, inset), (w - inset, inset), (w - inset, h - inset), (inset, h - inset), (inset, inset)])


def sacoche_fold_pouch(spec: dict) -> Pattern:
    d, s, P = spec["dimensions_cm"], spec["settings"], spec["parts"]
    W, H, DT = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    ly = P.get("layers", {"pouch_mm": DT, "flap_mm": 0})
    D = ly["pouch_mm"]                                  # 前ポーチのマチ（寸法表の厚み DT は2層の合計）
    ST = s["stitch_inset_mm"]
    LEA = "表革"
    fp, sz, mp, fl, fw_, stp = P["front_pocket"], P["side_zip"], P["mesh_pocket"], P["flap"], P["fold_tape"], P["strap"]
    slips, mag, lg = P["slip_pockets"], P["magnet"], P.get("logo", {})
    bb = slips["band_mm"]
    pieces, checks = [], []

    # ---- 前ポーチ 表パネル --------------------------------------------------
    fpn = rect_piece("front_panel", "前ポーチ 表パネル", LEA, 1, W, H)
    fy, fo, fx = fp["from_top_mm"], fp["opening_mm"], (W - fp["opening_mm"]) / 2
    fpn.places.append((rect(fx, fy - 4, fx + fo, fy + 4), "前ポケット窓 %g×8" % fo))
    fpn.inner_cuts.append([(fx, fy - 4), (fx + fo, fy - 4), (fx + fo, fy + 4), (fx, fy + 4), (fx, fy - 4)])
    if lg:
        fpn.places.append((rect(W - 15 - lg["w_mm"], H - lg["from_bottom_mm"] - lg["h_mm"], W - 15, H - lg["from_bottom_mm"]), "ロゴ（型押し）"))
    _edge_stitch(fpn, W, H, ST)
    fpn.notes.append("縫い代なし（外表に縫ってコバ仕上げ）。窓は切り抜き、裏からファスナーを当てる")
    pieces.append(fpn)
    pb = rect_piece("front_pocket_bag", "前ポケット袋布", "裏地", 1, fo + 20, fp["depth_mm"] * 2)
    pb.folds.append(((0, fp["depth_mm"]), (fo + 20, fp["depth_mm"]), "底（わ）"))
    pieces.append(pb)

    # ---- 内側通しパネル（フラップ内側＋折り山＋前ポーチ内面） -----------------
    L = 2 * H
    inn = rect_piece("inner_long", "内側通しパネル（フラップ内側〜前ポーチ内面）", LEA, 1, W, L)
    inn.folds.append(((0, H), (W, H), "折り山（閉じたときの上端）"))
    tb, hb = fl["top_band_mm"], fl["hinge_band_mm"]
    inn.places.append((rect(W / 2 - mag["d_mm"] / 2, tb / 2 - mag["d_mm"] / 2, W / 2 + mag["d_mm"] / 2, tb / 2 + mag["d_mm"] / 2), "マグネット(凹)"))
    inn.guides.append(((0, tb), (W, tb), "メッシュポケットのファスナー"))
    inn.places.append((rect(4, tb + 2, W - 4, H - hb), "メッシュポケット"))
    hw = fw_["width_mm"]
    inn.places.append((rect(0, H - hw / 2, W, H + hw / 2), "折り山の革テープ（両端Dカン）"))
    for i, t in enumerate(slips["tops_mm"]):
        inn.guides.append(((0, H + t), (W, H + t), "スリットポケット%d 口" % (i + 1)))
    inn.guides.append(((0, L - bb), (W, L - bb), "底バンド"))
    inn.places.append((rect(W / 2 - mag["d_mm"] / 2, L - bb / 2 - mag["d_mm"] / 2, W / 2 + mag["d_mm"] / 2, L - bb / 2 + mag["d_mm"] / 2), "マグネット(凸)"))
    inn.places.append((rect(W - 50, H + hw / 2 + 6, W - 10, H + hw / 2 + 16), "ネーム"))
    _edge_stitch(inn, W, L, ST)
    inn.notes.append("上半分＝フラップの内側、下半分＝前ポーチの内面。中央で柔らかく折れる（芯を入れない）")
    pieces.append(inn)

    for i, top in enumerate(slips["tops_mm"]):
        h = H - bb - top
        sp = rect_piece("slip_pocket_%d" % (i + 1), "スリットポケット%d" % (i + 1), LEA, 1, W, h)
        sp.stitches.append([(0, ST), (W, ST)])
        sp.notes.append("口はコバ仕上げ＋ステッチ。下端は底バンドで押さえ、左右はマチと一緒に縫う")
        pieces.append(sp)
    band = rect_piece("bottom_band", "前ポーチ 底バンド", LEA, 1, W, bb)
    band.notes.append("マグネット(凸)を裏に貼り、円形にステッチ")
    pieces.append(band)

    LG = W + H + W
    gu = rect_piece("gusset_u", "前ポーチ マチ（上・右・下）", LEA, 1, LG, D)
    gu.guides += [((W, 0), (W, D), "角"), ((W + H, 0), (W + H, D), "角")]
    gu.notes.append("上辺%g＋右辺%g＋下辺%g。両縁を外表に縫う（コバ仕上げ）" % (W, H, W))
    pieces.append(gu)
    zg = rect_piece("gusset_zip", "前ポーチ ファスナーマチ（左）", LEA, 2, H, D / 2 + 4)
    zg.notes.append("2枚でサイドファスナー（務歯%gmm）を挟む" % sz["teeth_length_mm"])
    pieces.append(zg)

    # ---- フラップ外側（背面） -------------------------------------------------
    bk = rect_piece("back_panel", "背面パネル（フラップ外側）", LEA, 1, W, H)
    bk.guides.append(((0, fl["back_pocket_from_top_mm"]), (W, fl["back_pocket_from_top_mm"]), "背面ポケット口"))
    _edge_stitch(bk, W, H, ST)
    bk.notes.append("内側通しパネルの上半分に裏同士で貼り合わせ、3辺を縫ってコバ仕上げ（折り山側は縫わない）")
    pieces.append(bk)
    bph = H - fl["back_pocket_from_top_mm"]
    bp = rect_piece("back_pocket", "背面ポケット", LEA, 1, W, bph)
    bp.stitches.append([(0, ST), (W, ST)])
    pieces.append(bp)
    mh = H - tb - hb
    mesh = rect_piece("mesh_pocket", "メッシュポケット", "メッシュ", 1, W - 8, mh)
    pieces.append(mesh)
    mb = rect_piece("mesh_band", "メッシュ押さえ（折り山側）", LEA, 1, W, hb)
    mb.notes.append("メッシュの折り山側の端を覆う")
    pieces.append(mb)

    # ---- 折り山の革テープ・ショルダー ----------------------------------------
    loop = fw_["loop_mm"]
    tl = W + 2 * loop
    ft = rect_piece("fold_tape", "折り山の革テープ", LEA, 2, tl, hw, grain=False)
    ft.guides += [((loop, 0), (loop, hw), "本体の端"), ((tl - loop, 0), (tl - loop, hw), "本体の端")]
    ft.folds += [((loop / 2, 0), (loop / 2, hw), "Dカンで折る"), ((tl - loop / 2, 0), (tl - loop / 2, hw), "Dカンで折る")]
    _edge_stitch(ft, tl, hw, ST)
    ft.notes.append("2枚貼り。内側通しパネルの折り山に重ねて縫い、両端にDカンを通して折り返す")
    pieces.append(ft)
    sw, sl = stp["width_mm"], stp["cut_length_mm"]
    strap = rect_piece("strap", "ショルダー ウェビング", "テープ", 1, sl, sw, grain=False)
    strap.guides += [((30, 0), (30, sw), "ナスカン折り返し"), ((sl - 60, 0), (sl - 60, sw), "コキ")]
    strap.notes.append("ナイロンウェビング。端はホットカッターで切る。片端はナスカンを通して折り返し縫い、他端はコキ→ナスカン→コキで長さ調節")
    pieces.append(strap)

    pieces += [
        _zip("zip_front", "前ポケット用ファスナー %s" % fp["zip"], fo, "窓 %g mm に合わせる" % fo),
        _zip("zip_side", "サイドファスナー %s" % sz["zip"], sz["teeth_length_mm"], "前ポーチの左辺"),
        _zip("zip_mesh", "メッシュポケット用ファスナー %s" % mp["zip"], W - 12, "フラップの全幅"),
    ]

    # ---- 整合チェック -------------------------------------------------------
    ph = P.get("fit_check_phone", {"name": "iPhone 16", "w_mm": 71.6, "h_mm": 147.6})
    tops = slips["tops_mm"]
    checks.append(("内側通しパネル = フラップ＋前ポーチ（折り山で2等分）", True, "%g = %g + %g mm" % (L, H, H)))
    checks.append(("前ポーチ＋フラップの厚み ≈ 寸法表の厚み", abs(ly["pouch_mm"] + ly["flap_mm"] - DT) <= 2,
                   "%g + %g = %g mm（寸法表 %g）" % (ly["pouch_mm"], ly["flap_mm"], ly["pouch_mm"] + ly["flap_mm"], DT)))
    checks.append(("マグネットが閉じたとき重なる（折り山から同じ距離）", abs((H - tb / 2) - (H - bb / 2)) < 3,
                   "フラップ %g / 前ポーチ %g mm" % (H - tb / 2, H - bb / 2)))
    checks.append(("マチ（上＋右＋下）＋ファスナー側 = 表パネル外周", True, "%g + %g = %g mm" % (LG, H, 2 * (W + H))))
    checks.append(("前ポケット口 < 幅", fo < W - 20, "%g < %g mm" % (fo, W - 20)))
    checks.append(("%s（%g×%g）がフラップと前ポーチの間に入る" % (ph["name"], ph["w_mm"], ph["h_mm"]),
                   ph["w_mm"] < W - 10 and ph["h_mm"] < H, "幅 %g < %g、高さ %g < %g mm" % (ph["w_mm"], W - 10, ph["h_mm"], H)))
    checks.append(("スリットポケットは2段で、下の段ほど浅い", len(tops) == 2 and tops[1] > tops[0], "口 %s mm（折り山から）" % tops))
    mn, mx = stp["min_mm"], stp["max_mm"]
    adj_max, adj_min = sl - 60 + 2 * stp["hook_mm"], sl / 2 + 2 * stp["hook_mm"]
    checks.append(("ショルダーの長さが寸法表（約%g〜%g）に合う" % (mn / 10, mx / 10), abs(adj_max - mx) < 60 and abs(adj_min - mn) < 60,
                   "最短 約%.0f / 最長 約%.0f mm（ナスカン込み）" % (adj_min, adj_max)))

    hardware = [
        {"name": "ファスナー %s（引き手）" % fp["zip"], "qty": 1, "spec": "務歯 %g mm" % fo, "use": "前ポケット"},
        {"name": "ファスナー %s（引き手）" % sz["zip"], "qty": 1, "spec": "務歯 %g mm" % sz["teeth_length_mm"], "use": "前ポーチ（サイド）"},
        {"name": "ファスナー %s（引き手）" % mp["zip"], "qty": 1, "spec": "務歯 %g mm" % (W - 12), "use": "メッシュポケット"},
        {"name": "マグネットホック（薄型・貼り付け）", "qty": 1, "spec": "φ%g mm（凸凹1組）" % mag["d_mm"], "use": "フラップの留め"},
        {"name": "Dカン", "qty": 2, "spec": "内径 %g mm" % hw, "use": "折り山"},
        {"name": "ナスカン（回転式）", "qty": 2, "spec": "%g mm" % sw, "use": "ショルダー"},
        {"name": "コキ（送りカン）", "qty": 1, "spec": "%g mm" % sw, "use": "ショルダーの長さ調節"},
        {"name": "ナイロンウェビング", "qty": 1, "spec": "%g mm × %g mm" % (sw, sl), "use": "ショルダー"},
        {"name": "メッシュ", "qty": 1, "spec": "%g × %g mm" % (W - 8, mh), "use": "フラップ内側"},
        {"name": "革用接着剤（ゴム系）・コバ剤", "qty": 1, "spec": "", "use": "貼り合わせ・コバ仕上げ"},
    ]
    steps = [
        "前パネルの窓を切り抜き、ファスナーと袋布を付ける。ロゴを型押し",
        "内側通しパネルの下半分にスリットポケット2枚と底バンド（マグネット凸）を付ける。ネームを付ける",
        "内側通しパネルの上半分にメッシュポケット（ファスナー）とメッシュ押さえ、先端にマグネット凹を付ける",
        "折り山の革テープ（2枚貼り）を折り山に縫い、両端にDカンを通して折り返す",
        "背面ポケットを背面パネルに重ね、背面パネルを内側通しパネルの上半分に貼り合わせて3辺を縫う",
        "サイドファスナーをファスナーマチで挟み、通しマチとつないで輪にする",
        "表パネルとマチ、マチと内側通しパネルの下半分を外表に縫う",
        "全体のコバを磨く。ショルダー（ウェビング）にコキ・ナスカンを付け、Dカンに掛ける",
    ]
    return Pattern(spec, pieces, hardware, steps, checks)

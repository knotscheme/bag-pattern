"""構造テンプレート：カードサイズ ミニウォレット（card_wallet_spring）。一枚革・裁ち切り（コバ仕上げ）。

外装は 1 枚の帯：リーフ → 左の折り → 背面 → 右の折り → フラップ。
・リーフの内側にカードポケット（前＋台の 2 枚、上辺に V の切り欠き）を直接縫い付ける。台とリーフの間が札の差し込み口
  （折りの側が開く）。二つ折りの札の片側をここに差して固定し、もう片側は背面に重ねる。
・リーフの外側に小銭入れ（独立した袋：1 枚を二つ折り、口は両側とも折り返しのトンネルで板バネ口金）を貼って留める。フラップは右の折りから前面へ回り、バネホック 2 組で前革に留める。
座標（型紙）：x＝帯の長さ方向（リーフの自由端 0 → フラップの自由端）、y＝高さ（上 0 → 下 H）。型紙は内側（開いた状態で上を向く面）から見た図。
"""
import math

from .model import Pattern, Piece, rect


def _arc(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _rrect(x0, y0, x1, y1, rl, rr):
    """左の 2 角を rl、右の 2 角を rr で丸めた長方形（時計回り、y は下向き）。"""
    pts = []
    pts += _arc(x1 - rr, y0 + rr, rr, -90, 0) if rr else [(x1, y0)]
    pts += _arc(x1 - rr, y1 - rr, rr, 0, 90) if rr else [(x1, y1)]
    pts += _arc(x0 + rl, y1 - rl, rl, 90, 180) if rl else [(x0, y1)]
    pts += _arc(x0 + rl, y0 + rl, rl, 180, 270) if rl else [(x0, y0)]
    return pts


def card_wallet_spring(spec: dict) -> Pattern:
    d, s, P = spec["dimensions_cm"], spec["settings"], spec["parts"]
    W, H, T = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    ST = s["stitch_inset_mm"]
    o, cp, cn, sp, sn = P["outer"], P["card_pocket"], P["coin_pocket"], P["spring"], P["snaps"]
    LW, FL, FR, FW = o["leaf_mm"], o["fold_left_mm"], o["fold_right_mm"], o["flap_mm"]
    RC, RF = o["corner_mm"], o["flap_corner_mm"]
    CH, GAP = cn["channel_mm"], cn["open_ends_mm"]
    LEA, THIN = "表革", "表革（薄）"
    x_fl, x_bk, x_fr, x_fp = LW, LW + FL, LW + FL + W, LW + FL + W + FR       # 各区間の始まり
    LT = x_fp + FW
    pieces, checks = [], []

    # ---- 外装（1 枚の帯） ---------------------------------------------------
    outer = Piece("outer", "外装（リーフ・背面・フラップ）", LEA, 1, finished=_rrect(0, 0, LT, H, RC, RF), cut=_rrect(0, 0, LT, H, RC, RF))
    for x, lab in ((x_fl, "折り（左）"), (x_bk, "折り（左）"), (x_fr, "折り（右）"), (x_fp, "折り（右）")):
        outer.folds.append(((x, 0), (x, H), lab))
    outer.guides += [((LW / 2, 0), (LW / 2, 6), "リーフ"), ((x_bk + W / 2, 0), (x_bk + W / 2, 6), "背面"), ((x_fp + FW / 2, 0), (x_fp + FW / 2, 6), "フラップ")]
    sx = LT - sn["from_flap_edge_mm"]
    for y in (sn["from_top_mm"], H - sn["from_top_mm"]):
        outer.holes.append(((sx, y), 1.5, "ホック 頭"))
    # リーフに付くもの：外側に小銭入れ（独立した袋）、内側にカードポケット（前＋台の 2 枚。台の下が札の差し込み）
    P = LW - 4                                             # 小銭入れの深さ（口 → 袋の折り山）
    TL = cn.get("channel_len_mm", H - 8)                   # トンネルの長さ（口金を入れる革の部分の横幅）
    TB = CH + ST                                           # 口の折り返しの長さ（トンネルの内寸 CH＋縫い目の外 ST）
    HP = min(H - 2, TL + 12)                               # 小銭入れの高さ（トンネルの両側に 6 mm ずつ：口金の端と蝶番が出る所）
    GAP = max(GAP, CH + 2)                                 # 上下の脇はトンネルより奥から縫う
    outer.stitches.append([(5, (H - HP) / 2 + 4), (5, H - (H - HP) / 2 - 4)])                 # 小銭入れの袋をリーフに留める縫い目（袋の折り山から 1 mm）
    outer.stitches.append([(LW - 8, H - ST), (ST, H - ST), (ST, max(ST, H - cp["height_mm"] - 10))])   # カードポケットの台をリーフに留める（自由端の側と下辺。折りの側は札の口として開ける）
    outer.places.append((rect(4, (H - HP) / 2, LW, H - (H - HP) / 2), "小銭入れの袋（外面）"))
    outer.notes.append("内側から見た図（開いた状態で上を向く面）。裁ち切り・コバ仕上げ。折りは左 %g mm（リーフと背面）、右 %g mm（フラップ、閉じた厚み）。フラップの自由端の角 R%g、リーフの自由端の角 R%g" % (FL, FR, RF, RC))
    pieces.append(outer)

    # ---- カードポケット（前・台の 2 枚。リーフの内側に直接付ける） --------------
    ph, nw, nd = cp["height_mm"], cp["notch_w_mm"], cp["notch_d_mm"]
    bh = min(H, ph + 10)                                    # 台の高さ（前より少し高い。最大で本体の高さ）
    y0 = H - ph
    cpk = Piece("card_pocket", "カードポケット 前（V の切り欠き）", THIN, 1,
                finished=[(0, y0), (LW / 2 - nw / 2, y0), (LW / 2, y0 + nd), (LW / 2 + nw / 2, y0), (LW, y0), (LW, H), (0, H)],
                cut=[(0, y0), (LW / 2 - nw / 2, y0), (LW / 2, y0 + nd), (LW / 2 + nw / 2, y0), (LW, y0), (LW, H), (0, H)])
    cpk.stitches += [[(ST, y0), (ST, H - ST), (LW - ST, H - ST), (LW - ST, y0)]]
    cpk.places.append((rect(LW - 26, H - 16, LW - 8, H - 8), "刻印"))
    cpk.notes.append("台に重ね、左右と下の 3 辺を縫う（カードは前と台の間、上の V から出し入れ）。上辺は先にコバ仕上げ。カード（縦 54×85.6）の頭は V の底から %g mm 下にあり、V から親指で押し上げて出す" % round(ph - nd - 85.6, 1) if ph - nd > 85.6 else "台に重ね、左右と下の 3 辺を縫う。カードの頭が V の切り欠きに %g mm のぞく" % round(85.6 - (ph - nd), 1))
    pieces.append(cpk)
    cbs = Piece("card_base", "カードポケット 台（札押さえ）", THIN, 1, finished=rect(0, H - bh, LW, H), cut=rect(0, H - bh, LW, H))
    cbs.stitches += [[(ST, H - bh), (ST, H - ST), (LW - 8, H - ST)]]
    cbs.notes.append("前と縫い合わせてから、自由端の側（左）と下辺だけでリーフに縫い付ける。折りの側（右）と上は縫わない＝台とリーフの間が札の差し込み口。二つ折りの札の片側をここに差し、もう片側は背面に重ねる")
    pieces.append(cbs)

    # ---- 小銭入れ（独立した袋：1 枚を折り山で二つ折り。口は両側とも折り返してトンネル） ----
    LP = 2 * TB + 2 * P
    t0, t1 = (HP - TL) / 2, (HP + TL) / 2                  # 折り返し（トンネル）は横幅 TL だけ。両側は切り落とす
    pouch_poly = [(0, t0), (TB, t0), (TB, 0), (TB + 2 * P, 0), (TB + 2 * P, t0), (LP, t0), (LP, t1), (TB + 2 * P, t1), (TB + 2 * P, HP), (TB, HP), (TB, t1), (0, t1)]
    cpu = Piece("coin_pouch", "小銭入れ（袋）", LEA, 1, finished=pouch_poly, cut=pouch_poly)
    cpu.folds += [((TB, 0), (TB, HP), "折り返し（口・前）"), ((TB + P, 0), (TB + P, HP), "折り山（袋の底）"), ((TB + 2 * P, 0), (TB + 2 * P, HP), "折り返し（口・後ろ）")]
    cpu.skives = [rect(0, 0, TB + 4, HP), rect(TB + 2 * P - 4, 0, LP, HP)]
    cpu.stitches += [[(TB + CH, t0), (TB + CH, t1)], [(TB + 2 * P - CH, t0), (TB + 2 * P - CH, t1)]]          # トンネル（前・後ろ）：口から CH の線
    cpu.places += [(rect(TB, t0, TB + CH, t1), "トンネル %g×%g（前）" % (TL, CH)), (rect(TB + 2 * P - CH, t0, TB + 2 * P, t1), "トンネル %g×%g（後ろ）" % (TL, CH))]
    cpu.stitches += [[(TB + GAP, ST), (TB + 2 * P - GAP, ST)], [(TB + GAP, HP - ST), (TB + 2 * P - GAP, HP - ST)]]   # 上下の脇（二つ折りにして前後を一緒に縫う）
    gx = TB + (sn["from_flap_edge_mm"] + (W - FW))          # 口からゲンコまで（前の側）
    for y in (sn["from_top_mm"] - 1, HP - sn["from_top_mm"] + 1):
        cpu.holes.append(((gx, y), 1.5, "ホック ゲンコ"))
    cpu.notes.append("左半分が前（表に見える）、右半分が後ろ（リーフに貼る）。両端の折り返し（横 %g mm・長さ %g mm）を床面側へ折り返し、口から %g mm を縫ってトンネル（内寸 横 %g × 高さ %g mm）にする。口金（%g × %g）の両端 %g mm がトンネルから出て蝶番になる。中央の折り山が袋の底。二つ折りにして上下の脇を縫う（口から %g mm は開ける）" % (TL, TB, CH, TL, CH, sp["length_mm"], sp["width_mm"], (sp["length_mm"] - TL) / 2, GAP))
    pieces.append(cpu)

    # ---- ホックの当て革 ------------------------------------------------------
    pad = Piece("snap_pad", "ホックの当て革", THIN, 2, finished=_rrect(0, 0, 14, 14, 3, 3), cut=_rrect(0, 0, 14, 14, 3, 3))
    pad.holes.append(((7, 7), 1.5, "ゲンコ"))
    pad.notes.append("小銭入れの前の内側でゲンコの足を受ける")
    pieces.append(pad)

    # ---- 整合チェック ---------------------------------------------------------
    inner_w = LW - 2 * ST - 1                              # カードポケットの内寸（ステッチの内側）
    checks.append(("カード（幅 54）がポケットに入る", inner_w >= 55, "内寸 %g mm（リーフ %g − ステッチ）" % (inner_w, LW)))
    checks.append(("カードの頭が V の切り欠きから押し出せる（V の底 ≤ カードの高さ）", ph - nd <= 85.6 + 2, "V の底 %g mm ≤ カード 85.6 mm＋2" % (ph - nd)))
    checks.append(("カードの頭が本体からはみ出さない", 85.6 + 1 <= H, "カード 85.6 mm ≤ 高さ %g mm（ポケットの上辺 %g mm・V の底 %g mm）" % (H, ph, ph - nd)))
    checks.append(("札押さえの深さ ≥ 二つ折りの札の片側の 1/2", LW - ST - 8 >= 35, "台の下 %g mm（折りの側から）" % (LW - ST - 8)))
    checks.append(("フラップがホックの位置に届く", FW > sn["from_flap_edge_mm"] + 6, "フラップ %g mm が前面を覆い、自由端から %g mm にホック" % (FW, sn["from_flap_edge_mm"])))
    checks.append(("右の折り ≥ 閉じた厚み", FR >= T - 0.5, "%g ≥ %g mm" % (FR, T)))
    checks.append(("左の折り ＜ 右の折り（リーフは内側の層だけを包む）", FL < FR, "%g < %g mm" % (FL, FR)))
    checks.append(("口金の両端が蝶番の分だけトンネルから出る（片側 2〜5 mm）", 4 <= sp["length_mm"] - TL <= 10, "口金 %g − トンネル %g ＝ %g mm（片側 %g mm）" % (sp["length_mm"], TL, sp["length_mm"] - TL, (sp["length_mm"] - TL) / 2)))
    checks.append(("口金が小銭入れの高さに収まる", sp["length_mm"] <= HP, "%g ≤ %g mm" % (sp["length_mm"], HP)))
    checks.append(("トンネルの内寸の高さ ＞ 口金の高さ（革の厚みを引いて）", CH - 1.4 >= sp["width_mm"] + 1, "%g − 1.4 ≥ %g + 1 mm" % (CH, sp["width_mm"])))
    checks.append(("小銭入れがリーフに収まる", P + 4 <= LW and HP <= H, "深さ %g＋4 ≤ %g、高さ %g ≤ %g mm" % (P, LW, HP, H)))

    hardware = [
        {"name": "板バネ口金（バネ口金）", "qty": 1, "spec": "横幅 %g mm・高さ %g mm、蝶番ピン付き（シルバー）" % (sp["length_mm"], sp["width_mm"]), "use": "小銭入れの口"},
        {"name": "バネホック", "qty": 2, "spec": "頭 φ%g mm（シルバー）" % sn["cap_mm"], "use": "フラップの留め"},
        {"name": "ろう引き糸", "qty": 1, "spec": "0.55 mm 濃い灰", "use": "ステッチ（縁から %g mm、ピッチ 3.85）" % ST},
        {"name": "刻印", "qty": 1, "spec": "ロゴ 18 × 8 mm 程度", "use": "カードポケットの右下"},
    ]
    steps = [
        "裁断し、全パーツの床面とコバを磨く。カードポケット前の上辺（V）を先に仕上げ、刻印を打つ",
        "小銭入れ：両端を折り返してトンネルを縫い、前にゲンコ（当て革）を打ち、二つ折りにして上下の脇を縫う（独立した袋）",
        "小銭入れの後ろをリーフの外面に貼り、袋の底のきわを縫って留める",
        "カードポケット：前を台に重ねて 3 辺を縫い、台の自由端の側と下辺でリーフの内側に縫い付ける（折りの側は札の口）",
        "フラップにホックの頭を打ち、板バネを小銭入れの両側のトンネルに差して蝶番をピンで留める",
        "左の折り %g mm・右の折り %g mm にクセを付け、コバを仕上げる" % (FL, FR),
    ]
    return Pattern(spec, pieces, hardware, steps, checks)

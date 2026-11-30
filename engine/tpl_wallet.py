"""構造テンプレート：カードサイズ ミニウォレット（card_wallet_spring）。一枚革・裁ち切り（コバ仕上げ）。

外装は 1 枚の帯：リーフ → 左の折り → 背面 → 右の折り → フラップ。
・リーフの内側にカードポケット（縦入れ、上辺に V の切り欠き）。リーフの外側に小銭入れの前革を重ね、
  口（左の折りの側、全高）に板バネ口金を通す。前革・リーフ・カードポケットは外周のステッチを共通にする。
・背面の内側に札を置き、リーフで挟む。フラップは右の折りから前面へ回り、バネホック 2 組で前革に留める。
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
    # リーフの外周ステッチ（前革・リーフ・カードポケットを一度に縫う）。口の側は通しの幅だけ上下を縫わない
    outer.stitches.append([(LW - GAP, ST), (ST, ST), (ST, H - ST), (LW - GAP, H - ST)])
    outer.stitches += [[(LW - 2, 0), (LW - 2, H)], [(LW - CH + 2, 0), (LW - CH + 2, H)]]       # リーフ側の通し（板バネのトンネル）
    outer.places.append((rect(LW - CH, 0, LW, H), "通し（リーフ側・外面）"))
    outer.notes.append("内側から見た図（開いた状態で上を向く面）。裁ち切り・コバ仕上げ。折りは左 %g mm（リーフと背面）、右 %g mm（フラップ、閉じた厚み）。フラップの自由端の角 R%g、リーフの自由端の角 R%g" % (FL, FR, RF, RC))
    pieces.append(outer)

    # ---- カードポケット（リーフの内側） --------------------------------------
    ph, nw, nd = cp["height_mm"], cp["notch_w_mm"], cp["notch_d_mm"]
    y0 = H - ph
    cpk = Piece("card_pocket", "カードポケット", THIN, 1,
                finished=[(0, y0), (LW / 2 - nw / 2, y0), (LW / 2, y0 + nd), (LW / 2 + nw / 2, y0), (LW, y0), (LW, H - RC), (LW, H), (0, H)],
                cut=[(0, y0), (LW / 2 - nw / 2, y0), (LW / 2, y0 + nd), (LW / 2 + nw / 2, y0), (LW, y0), (LW, H), (0, H)])
    cpk.stitches += [[(ST, y0), (ST, H - ST), (LW - GAP, H - ST)], [(LW - 2, y0), (LW - 2, H)]]
    cpk.places.append((rect(LW - 26, H - 16, LW - 8, H - 8), "刻印"))
    cpk.notes.append("リーフの内側、下と左右をそろえて重ねる。上辺（V の切り欠き）は先にコバ仕上げ。カード（縦 54×85.6）が上へ %g mm 出る" % round(85.6 - ph + 2, 1))
    pieces.append(cpk)

    # ---- 小銭入れ 前革（リーフの外側） ---------------------------------------
    # 口の縁は内側へ折り返して板バネのトンネルにする（動画 2.5 秒：口の縁は丸い折り山。切り目ではない）
    TB = CH
    cf = Piece("coin_front", "小銭入れ 前革", LEA, 1, finished=_rrect(0, 0, LW + TB, H, RC, 0), cut=_rrect(0, 0, LW + TB, H, RC, 0))
    cf.folds.append(((LW, 0), (LW, H), "折り返し（口・トンネル）"))
    cf.skives = [rect(LW - 4, 0, LW + TB, H)]
    cf.stitches.append([(LW - GAP, ST), (ST, ST), (ST, H - ST), (LW - GAP, H - ST)])
    cf.stitches.append([(LW - TB + 2, 0), (LW - TB + 2, H)])       # トンネルの縫い目（表から見える縦のステッチ）
    gx = LW - (sn["from_flap_edge_mm"] + (W - FW))                 # 口から（フラップの縁までの距離＋ホックの縁からの距離）
    for y in (sn["from_top_mm"], H - sn["from_top_mm"]):
        cf.holes.append(((gx, y), 1.5, "ホック ゲンコ"))
    cf.notes.append("右端 %g mm を床面側へ折り返し、口から %g mm を縫って板バネのトンネルにする（折り返し部は 0.8 mm に漉く）。上下の辺は口から %g mm を縫わずに開ける" % (TB, TB - 2, GAP))
    pieces.append(cf)

    # ---- 通し（板バネのトンネル）2 枚 -----------------------------------------
    ch = Piece("channel", "通し（リーフ側の板バネのトンネル）", THIN, 1, finished=rect(0, 0, CH, H), cut=rect(0, 0, CH, H))
    ch.stitches += [[(2, 0), (2, H)], [(CH - 2, 0), (CH - 2, H)]]
    ch.notes.append("リーフの外面の口側（左の折りのきわ）に縫う。両縁を縫い、間に板バネ（幅 %g）を通す。小銭入れの中に隠れる" % sp["width_mm"])
    pieces.append(ch)

    # ---- ホックの当て革 ------------------------------------------------------
    pad = Piece("snap_pad", "ホックの当て革", THIN, 2, finished=_rrect(0, 0, 14, 14, 3, 3), cut=_rrect(0, 0, 14, 14, 3, 3))
    pad.holes.append(((7, 7), 1.5, "ゲンコ"))
    pad.notes.append("前革の内側（小銭入れの中）でゲンコの足を受ける")
    pieces.append(pad)

    # ---- 整合チェック ---------------------------------------------------------
    inner_w = LW - ST - 2 - 1                              # カードポケットの内寸（ステッチの内側）
    checks.append(("カード（幅 54）がポケットに入る", inner_w >= 55, "内寸 %g mm（リーフ %g − ステッチ）" % (inner_w, LW)))
    checks.append(("カードの頭が本体からはみ出さない", 85.6 + 1 <= H, "カード 85.6 mm ≤ 高さ %g mm、ポケットから %g mm 出る" % (H, round(85.6 - ph, 1))))
    checks.append(("フラップがホックの位置に届く", abs(FW - ((W - FW) + sn["from_flap_edge_mm"]) - (FW - (W - FW) - sn["from_flap_edge_mm"])) >= 0 and FW > sn["from_flap_edge_mm"] + 6,
                   "フラップ %g mm が前面を覆い、自由端から %g mm にホック" % (FW, sn["from_flap_edge_mm"])))
    checks.append(("右の折り ≥ 閉じた厚み", FR >= T - 0.5, "%g ≥ %g mm" % (FR, T)))
    checks.append(("左の折り ＜ 右の折り（リーフは内側の層だけを包む）", FL < FR, "%g < %g mm" % (FL, FR)))
    checks.append(("板バネの長さ ≒ 口の長さ（高さ）", abs(sp["length_mm"] - H) <= 5, "口金 %g mm ／ 高さ %g mm" % (sp["length_mm"], H)))
    checks.append(("通しの幅 ＞ 板バネの幅＋ステッチ", CH - 4 >= sp["width_mm"] + 1, "%g − 4 ≥ %g + 1 mm" % (CH, sp["width_mm"])))
    checks.append(("リーフの幅 ≤ 背面の幅（閉じたとき内に収まる）", LW <= W, "%g ≤ %g mm" % (LW, W)))

    hardware = [
        {"name": "板バネ口金（バネ口金）", "qty": 1, "spec": "長さ %g mm・幅 %g mm、蝶番ピン付き（シルバー）" % (sp["length_mm"], sp["width_mm"]), "use": "小銭入れの口"},
        {"name": "バネホック", "qty": 2, "spec": "頭 φ%g mm（シルバー）" % sn["cap_mm"], "use": "フラップの留め"},
        {"name": "ろう引き糸", "qty": 1, "spec": "0.55 mm 濃い灰", "use": "ステッチ（縁から %g mm、ピッチ 3.85）" % ST},
        {"name": "刻印", "qty": 1, "spec": "ロゴ 18 × 8 mm 程度", "use": "カードポケットの右下"},
    ]
    steps = [
        "裁断し、全パーツの床面とコバを磨く。カードポケットの上辺（V）は先に仕上げ、刻印を打つ",
        "前革の口側を折り返して縫い（トンネル）、リーフの外面の口側に通しを縫う",
        "ホック：フラップに頭（バネ）、前革にゲンコ（内側に当て革）を打つ",
        "前革（外）・リーフ・カードポケット（内）を重ね、口の側を残して U 字に一周縫う（上下は口から %g mm 開ける）" % GAP,
        "板バネを両側の通しに差し、上下の蝶番をピンで留める",
        "左の折り %g mm・右の折り %g mm にクセを付け、コバを仕上げる" % (FL, FR),
    ]
    return Pattern(spec, pieces, hardware, steps, checks)

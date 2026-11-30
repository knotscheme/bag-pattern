"""構造テンプレート：ダブルジップ トラベルポーチ（dopp_kit）。

箱形。本体は前・底・後の一枚取り。上面と左端面は一続きの「ファスナーマチ」（前脇｜ファスナー｜中央ベルト｜ファスナー｜後脇）。
ファスナーマチは左端面・上面・右端面の一続き（コの字）。左端の下寄りに持ち手（前後の縫い目に挟んだ横向きのループ）。中縫いで仕立て、稜線にパイピング。裏地付き、内ポケット・内ループ。
座標：本体の型紙は x＝長さ方向（W）、y＝周方向（前面の上から 前 H → 底 D → 後 H）。
"""
import math

from .model import Pattern, Piece, rect, rect_piece, notch_pair


def _zip(pid, name, teeth, note, tape=30, ends=12):
    L = teeth + 2 * ends
    z = Piece(pid, name, "ファスナー", 1, finished=rect(0, 0, L, tape), cut=rect(0, 0, L, tape), grain=False)
    z.places.append((rect(ends, tape / 2 - 3, ends + teeth, tape / 2 + 3), "務歯 %g mm" % teeth))
    z.guides += [((ends, 0), (ends, tape), "止め"), ((ends + teeth, 0), (ends + teeth, tape), "止め")]
    z.notes.append(note)
    return z


def _round_rect(w, h, r, n=8):
    pts = []
    for cx, cy, a0 in ((w - r, r, -90), (w - r, h - r, 0), (r, h - r, 90), (r, r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _arc(cx, cy, r, a0, a1, n=6):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _body_outline(W, H, LB, SW, r):
    """本体の仕上がり線（I 字）。前面・底・後面（W×LB）の上端（y=0）と下端（y=LB）に、ファスナーマチの脇（幅 SW、左右へ H ずつ張り出す）が
    切らずに続く。脇と前面・後面の左右の辺がつくる入隅は半径 r の丸み。"""
    pts = [(-H, -SW), (W + H, -SW), (W + H, 0)]
    pts += _arc(W + r, r, r, 270, 180)
    pts += _arc(W + r, LB - r, r, 180, 90)
    pts += [(W + H, LB), (W + H, LB + SW), (-H, LB + SW), (-H, LB)]
    pts += _arc(-r, LB - r, r, 90, 0)
    pts += _arc(-r, r, r, 0, -90)
    pts += [(-H, 0)]
    return pts


def _body_cut(W, H, LB, SW, SA):
    """裁断線。ファスナー側の縁（y=-SW, LB+SW）は縫い代なし（テープに重ねて縫う）。他は SA。"""
    return [(-H - SA, -SW), (W + H + SA, -SW), (W + H + SA, SA), (W + SA, SA), (W + SA, LB - SA), (W + H + SA, LB - SA),
            (W + H + SA, LB + SW), (-H - SA, LB + SW), (-H - SA, LB - SA), (-SA, LB - SA), (-SA, SA), (-H - SA, SA)]


def dopp_kit(spec: dict) -> Pattern:
    d, s, P = spec["dimensions_cm"], spec["settings"], spec["parts"]
    W, H, D = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    SA, ST = s["seam_allowance_mm"], s["stitch_inset_mm"]
    zp, hd, ip, lp, pp = P["zip_panel"], P["handle"], P["inner_pocket"], P["inner_loop"], P.get("piping", {})
    BW, ZW = zp["band_mm"], zp["zip_mm"]
    SW = (D - BW - 2 * ZW) / 2
    r = zp.get("corner_r_mm", 8)                       # 脇と前面・後面の左右の辺がつくる入隅の丸み
    LZ = 2 * H + W                                     # ファスナーマチの長さ（左端面＋上面＋右端面）
    LEA = "表革"
    pieces, checks = [], []

    # 本体（前・底・後）＋ファスナーマチの脇（前・後）を切らずに一枚で取る（I 字）
    LB = 2 * H + D
    body = Piece("body", "本体（前・底・後）＋脇", LEA, 1, finished=_body_outline(W, H, LB, SW, r), cut=_body_cut(W, H, LB, SW, SA))
    for y, lab in ((H, "底線（前）"), (H + D, "底線（後）")):
        body.guides.append(((0, y), (W, y), lab))
        body.notches += notch_pair(-SA, W + SA, y, 3)
    for y0 in (0, LB):
        body.folds.append(((0, y0), (W, y0), "折り（上面の稜線・切らない）"))
        body.guides += [((0, y0), (0, y0 - SW if y0 == 0 else y0 + SW), "左上の角"), ((W, y0), (W, y0 - SW if y0 == 0 else y0 + SW), "右上の角")]
    body.stitches += [[(-H, -SW + ST), (W + H, -SW + ST)], [(-H, LB + SW - ST), (W + H, LB + SW - ST)]]
    body.notes.append("前面・後面と脇は切り離さず一枚（点線＝折り）。脇の両端は左右へ %g mm 張り出し、左右の端面を下る。張り出した脇の縁と前面・後面の左右の辺を中表に縫う（入隅 R%g は縫い代に切り込み）。底の左右の辺 %g mm はベルトの下端と縫う" % (H, r, D))
    pieces.append(body)

    # ファスナーマチ 中央ベルト
    band = rect_piece("zip_band", "ファスナーマチ 中央ベルト", LEA, 1, BW, LZ, allow=(SA, 0, SA, 0))
    band.guides += [((0, H), (BW, H), "左上の角"), ((0, H + W), (BW, H + W), "右上の角")]
    band.stitches += [[(ST, 0), (ST, LZ)], [(BW - ST, 0), (BW - ST, LZ)]]
    band.notes.append("両縁をファスナーテープに重ねて縫う（務歯のきわから %g mm のステッチ）。務歯が革の面とほぼ同じ高さに沈むよう、縁を務歯に突き合わせる" % ST)
    pieces.append(band)

    # 持ち手：左端の下寄りに横向きのループ。両端を前面・後面の左の縫い目に挟み込む
    hw, hb, out, sin = hd["width_mm"], hd["from_bottom_mm"], hd["loop_out_mm"], hd["seam_in_mm"]
    loop_len = round(math.pi / 2 * (out + D / 2) + (D / 2 - out / 2) * 0 + 2 * sin)          # 半楕円の弧 ≈ π/2 × (張り出し＋半マチ)
    hdl = rect_piece("handle", "持ち手", LEA, 2, loop_len, hw)
    hdl.guides += [((sin, 0), (sin, hw), "縫い込み"), ((loop_len - sin, 0), (loop_len - sin, hw), "縫い込み")]
    hdl.stitches.append([(ST, ST), (loop_len - ST, ST), (loop_len - ST, hw - ST), (ST, hw - ST), (ST, ST)])
    hdl.notes.append("2枚貼り・全周ステッチ・コバ仕上げ。両端 %g mm を本体の左の縫い目（前・後）に挟む。底から %g mm（持ち手の中心）、端面から外へ約 %g mm" % (sin, hb, out))
    pieces.append(hdl)
    # 本体の左の辺に持ち手の位置の合印
    body.notches += [((-SA, H - hb), (-SA + 4, H - hb)), ((-SA, H + D + hb), (-SA + 4, H + D + hb))]
    body.places += [(rect(-SA, H - hb - hw / 2, 0, H - hb + hw / 2), "持ち手"), (rect(-SA, H + D + hb - hw / 2, 0, H + D + hb + hw / 2), "持ち手")]

    # 内側のループ
    loop = rect_piece("inner_loop", "内側のループ", LEA, 2, lp["length_mm"], lp["width_mm"])
    loop.places.append((rect(lp["length_mm"] - 18, lp["width_mm"] / 2 - 4, lp["length_mm"] - 10, lp["width_mm"] / 2 + 4), "スナップ"))
    loop.notes.append("2枚貼り。前面の内側（裏地）に縫い付け、スナップで留める")
    pieces.append(loop)

    # パイピング
    if pp:
        PL = 4 * H + 2 * D
        pip = rect_piece("piping", "パイピング（玉縁）", LEA, 1, PL, pp["width_mm"], grain=False)
        pip.notes.append("芯 φ%g を包む。左右の端面の縦の縫い目（脇と前面・後面の左右の辺）4 本と、両端の底の縫い目に挟む。上面の前後の稜線は折りなので入れない。長いので2〜3本に分けて裁ち、斜めに漉いて継ぐ" % pp["core_mm"])
        pieces.append(pip)

    # 裏地
    LIN = "裏地"
    lb = rect_piece("lining_body", "裏地 本体（前・底・後）", LIN, 1, W, LB, allow=(SA,) * 4)
    py = LB - H + ip["from_top_mm"]
    lb.places.append((rect((W - ip["opening_mm"]) / 2, py - 4, (W + ip["opening_mm"]) / 2, py + 4), "内ポケット口（後面）"))
    lb.places.append((rect(W - 40 - lp["length_mm"], H - lp["from_top_mm"] - 8, W - 40, H - lp["from_top_mm"] + 8), "ループ位置（前面）"))
    pieces.append(lb)
    ll = rect_piece("lining_end", "裏地 端（左右）", LIN, 2, D - 2 * SW - 2 * ZW, H, allow=(SA,) * 4)
    ll.notes.append("両端面のファスナーマチ（ベルト）の裏")
    pieces.append(ll)
    pk = rect_piece("inner_pocket", "内ポケット袋布", LIN, 1, ip["opening_mm"] + 20, ip["depth_mm"] * 2)
    pk.folds.append(((0, ip["depth_mm"]), (ip["opening_mm"] + 20, ip["depth_mm"]), "底（わ）"))
    pieces.append(pk)

    zz = zp["zip"]
    pieces += [_zip("zip_a", "ファスナー（前）%s" % zz, LZ, "左下から上面を通って右下まで（コの字）。スライダーは左下で閉じる"),
               _zip("zip_b", "ファスナー（後）%s" % zz, LZ, "前と同じ"),
               _zip("zip_inner", "内ポケット用ファスナー %s" % ip["zip"], ip["opening_mm"], "後面の内側")]

    # 整合チェック
    checks.append(("ファスナーマチの幅 ＝ マチ（脇×2＋ファスナー×2＋ベルト）", abs(2 * SW + 2 * ZW + BW - D) < 0.5,
                   "%g×2 + %g×2 + %g = %g mm" % (SW, ZW, BW, D)))
    checks.append(("ファスナーマチの長さ ＝ 左端面＋上面＋右端面（脇の長さと同じ）", LZ == W + 2 * H, "%g + %g + %g = %g mm" % (H, W, H, LZ)))
    checks.append(("脇の張り出し ＝ 前面・後面の左右の辺（高さ）", True, "%g mm（入隅 R%g）" % (H, r)))
    checks.append(("本体の左右の辺：前 H・後 H は脇の張り出し、底 D はベルトの下端と縫う", True, "%g + %g + %g mm" % (H, D, H)))
    checks.append(("持ち手が底と引き手に当たらない高さ", hw / 2 + 5 < hb < H / 2, "底から %g mm（幅 %g）" % (hb, hw)))
    checks.append(("持ち手の長さ ＝ 弧（張り出し %g・マチ %g）＋縫い込み %g×2" % (out, D, sin), True, "%g mm" % loop_len))
    checks.append(("内ポケット口 < 幅", ip["opening_mm"] < W - 30, "%g < %g mm" % (ip["opening_mm"], W - 30)))
    checks.append(("脇の幅 ≥ 中縫いの縫い代＋ステッチ", SW >= ST + 6, "%g ≥ %g mm" % (SW, ST + 6)))

    hardware = [
        {"name": "金属ファスナー %s（シルバー）" % zz, "qty": 2, "spec": "務歯 %g mm（左端面＋上面＋右端面）、引き手 %s" % (LZ, zp.get("pull", "")), "use": "メイン開閉"},
        {"name": "ファスナー %s" % ip["zip"], "qty": 1, "spec": "務歯 %g mm" % ip["opening_mm"], "use": "内ポケット"},
        {"name": "スナップボタン", "qty": 1, "spec": "小", "use": "内側のループ"},
    ]
    if pp:
        hardware.append({"name": "パイピング芯（ロープ芯）", "qty": 1, "spec": "φ%g × 約 %g mm" % (pp["core_mm"], 4 * H + 2 * D), "use": "稜線の玉縁"})
    hardware.append({"name": "裏地（ナイロンツイル 黒）", "qty": 1, "spec": "約 50 × 50 cm", "use": "内装"})
    steps = [
        "持ち手と内側のループを貼り合わせて縫う",
        "ファスナー2本の外側のテープに本体の脇（前・後）を、内側のテープに中央ベルトを重ねて縫う",

        "パイピングを端面の縦の縫い目と両端の底の縫い目に仮止めする",
        "脇の張り出しと前面・後面の左右の辺、底の端とベルトの下端を中表に縫う。左の縦の縫い目には持ち手の両端を挟み込む。ファスナーを開けて表に返す",
        "裏地に内ポケットとループを付けて袋に縫い、表袋に入れてファスナーテープにまつる",
    ]
    return Pattern(spec, pieces, hardware, steps, checks)

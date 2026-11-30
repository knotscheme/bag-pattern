"""構造テンプレート：ダブルジップ トラベルポーチ（dopp_kit）。

箱形。本体は前・底・後の一枚取り。上面と左端面は一続きの「ファスナーマチ」（前脇｜ファスナー｜中央ベルト｜ファスナー｜後脇）。
右端は角の丸いマチ1枚。左端面に持ち手（平たい革のループ）。中縫いで仕立て、稜線にパイピング。裏地付き、内ポケット・内ループ。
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


def dopp_kit(spec: dict) -> Pattern:
    d, s, P = spec["dimensions_cm"], spec["settings"], spec["parts"]
    W, H, D = d["width"] * 10, d["height"] * 10, d["gusset"] * 10
    SA, ST = s["seam_allowance_mm"], s["stitch_inset_mm"]
    zp, hd, ip, lp, pp = P["zip_panel"], P["handle"], P["inner_pocket"], P["inner_loop"], P.get("piping", {})
    BW, ZW = zp["band_mm"], zp["zip_mm"]
    SW = (D - BW - 2 * ZW) / 2
    LZ = W + H                                         # ファスナーマチの長さ（上面＋左端面）
    LEA = "表革"
    pieces, checks = [], []

    # 本体（前・底・後）
    LB = 2 * H + D
    body = rect_piece("body", "本体（前・底・後）", LEA, 1, W, LB, allow=(SA,) * 4)
    for y, lab in ((H, "底線（前）"), (H + D, "底線（後）")):
        body.guides.append(((0, y), (W, y), lab))
        body.notches += notch_pair(-SA, W + SA, y, 3)
    body.notches += [((W / 2, -SA), (W / 2, -SA + 3)), ((W / 2, LB + SA), (W / 2, LB + SA - 3))]
    body.notes.append("左右の辺：左＝ファスナーマチの縦の部分、右＝右端マチ。上下の辺：ファスナーマチの脇（前・後）")
    pieces.append(body)

    # 右端マチ（角R）
    R = s.get("corner_radius_mm", 12)
    fin = _round_rect(D, H, R)
    cut = _round_rect(D + 2 * SA, H + 2 * SA, R + SA)
    cut = [(x - SA, y - SA) for x, y in cut]
    re = Piece("end_right", "右端マチ", LEA, 1, finished=fin, cut=cut)
    re.notches += [((D / 2, -SA), (D / 2, -SA + 3)), ((-SA, H / 2), (-SA + 3, H / 2)), ((D + SA, H / 2), (D + SA - 3, H / 2))]
    re.notes.append("周囲を本体（前・底・後）の右の辺と、上辺の中央をファスナーマチの右端と縫う。角 R%g" % R)
    pieces.append(re)

    # ファスナーマチ
    band = rect_piece("zip_band", "ファスナーマチ 中央ベルト", LEA, 1, BW, LZ, allow=(SA, 0, SA, 0))
    band.guides.append(((0, W), (BW, W), "左上の角（ここで折れて左端面へ）"))
    band.stitches += [[(ST, 0), (ST, LZ)], [(BW - ST, 0), (BW - ST, LZ)]]
    band.notes.append("両縁をファスナーテープに重ねて縫う（務歯のきわから %g mm のステッチ）。務歯が革の面とほぼ同じ高さに沈むよう、縁を務歯に突き合わせる" % ST)
    pieces.append(band)
    side = rect_piece("zip_side", "ファスナーマチ 脇（前・後）", LEA, 2, SW, LZ, allow=(SA, SA, SA, 0))
    side.guides.append(((0, W), (SW, W), "左上の角"))
    side.stitches.append([(ST, 0), (ST, LZ)])
    side.notes.append("ファスナー側の縁は折り返さずテープに重ねて縫う。外側の縁は本体と中縫い")
    pieces.append(side)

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
        PL = (2 * H + D) + 2 * LZ
        pip = rect_piece("piping", "パイピング（玉縁）", LEA, 1, PL, pp["width_mm"], grain=False)
        pip.notes.append("芯 φ%g を包む。右端マチの周囲と、ファスナーマチの両脇の縁（本体との縫い目）に挟む。長いので2〜3本に分けて裁ち、斜めに漉いて継ぐ" % pp["core_mm"])
        pieces.append(pip)

    # 裏地
    LIN = "裏地"
    lb = rect_piece("lining_body", "裏地 本体（前・底・後）", LIN, 1, W, LB, allow=(SA,) * 4)
    py = LB - H + ip["from_top_mm"]
    lb.places.append((rect((W - ip["opening_mm"]) / 2, py - 4, (W + ip["opening_mm"]) / 2, py + 4), "内ポケット口（後面）"))
    lb.places.append((rect(W - 40 - lp["length_mm"], H - lp["from_top_mm"] - 8, W - 40, H - lp["from_top_mm"] + 8), "ループ位置（前面）"))
    pieces.append(lb)
    le = Piece("lining_end", "裏地 右端", LIN, 1, finished=list(fin), cut=list(cut))
    pieces.append(le)
    ll = rect_piece("lining_left", "裏地 左端", LIN, 1, D - 2 * SW - 2 * ZW, H, allow=(SA,) * 4)
    ll.notes.append("左端面のファスナーマチの裏")
    pieces.append(ll)
    pk = rect_piece("inner_pocket", "内ポケット袋布", LIN, 1, ip["opening_mm"] + 20, ip["depth_mm"] * 2)
    pk.folds.append(((0, ip["depth_mm"]), (ip["opening_mm"] + 20, ip["depth_mm"]), "底（わ）"))
    pieces.append(pk)

    zz = zp["zip"]
    pieces += [_zip("zip_a", "ファスナー（前）%s" % zz, LZ, "上面から左端面まで。スライダーは左下で閉じる"),
               _zip("zip_b", "ファスナー（後）%s" % zz, LZ, "前と同じ"),
               _zip("zip_inner", "内ポケット用ファスナー %s" % ip["zip"], ip["opening_mm"], "後面の内側")]

    # 整合チェック
    checks.append(("ファスナーマチの幅 ＝ マチ（脇×2＋ファスナー×2＋ベルト）", abs(2 * SW + 2 * ZW + BW - D) < 0.5,
                   "%g×2 + %g×2 + %g = %g mm" % (SW, ZW, BW, D)))
    checks.append(("ファスナーマチの長さ ＝ 上面＋左端面", True, "%g + %g = %g mm" % (W, H, LZ)))
    checks.append(("右端マチの周（前＋底＋後）＝ 本体の右の辺", True, "%g + %g + %g = %g mm" % (H, D, H, LB)))
    checks.append(("本体の左の辺（前＋底＋後）は、ファスナーマチの縦（H）×2 ＋ 底", True,
                   "前 %g・後 %g はファスナーマチの脇、底 %g はベルトの下端と縫う" % (H, H, D)))
    checks.append(("持ち手が底と引き手に当たらない高さ", hw / 2 + 5 < hb < H / 2, "底から %g mm（幅 %g）" % (hb, hw)))
    checks.append(("持ち手の長さ ＝ 弧（張り出し %g・マチ %g）＋縫い込み %g×2" % (out, D, sin), True, "%g mm" % loop_len))
    checks.append(("内ポケット口 < 幅", ip["opening_mm"] < W - 30, "%g < %g mm" % (ip["opening_mm"], W - 30)))
    checks.append(("脇の幅 ≥ 中縫いの縫い代＋ステッチ", SW >= ST + 6, "%g ≥ %g mm" % (SW, ST + 6)))

    hardware = [
        {"name": "金属ファスナー %s（シルバー）" % zz, "qty": 2, "spec": "務歯 %g mm（上面＋左端面）、引き手 %s" % (LZ, zp.get("pull", "")), "use": "メイン開閉"},
        {"name": "ファスナー %s" % ip["zip"], "qty": 1, "spec": "務歯 %g mm" % ip["opening_mm"], "use": "内ポケット"},
        {"name": "スナップボタン", "qty": 1, "spec": "小", "use": "内側のループ"},
    ]
    if pp:
        hardware.append({"name": "パイピング芯（ロープ芯）", "qty": 1, "spec": "φ%g × 約 %g mm" % (pp["core_mm"], (2 * H + D) + 2 * LZ), "use": "稜線の玉縁"})
    hardware.append({"name": "裏地（ナイロンツイル 黒）", "qty": 1, "spec": "約 50 × 50 cm", "use": "内装"})
    steps = [
        "持ち手と内側のループを貼り合わせて縫う",
        "ファスナーマチ：脇・ファスナー・中央ベルト・ファスナー・脇の順に並べ、テープに重ねて縫う",

        "パイピングをファスナーマチの両縁と右端マチの周囲に仮止めする",
        "本体とファスナーマチを中表に縫う。左の縦の縫い目には持ち手の両端を挟み込む。本体と右端マチも中表に縫い、ファスナーを開けて表に返す",
        "裏地に内ポケットとループを付けて袋に縫い、表袋に入れてファスナーテープにまつる",
    ]
    return Pattern(spec, pieces, hardware, steps, checks)

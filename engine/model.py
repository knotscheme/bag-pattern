"""型紙パーツのデータモデル。座標はすべて mm、y は下向き（SVG と同じ）。"""
from dataclasses import dataclass, field

Point = tuple[float, float]


@dataclass
class Piece:
    pid: str                 # 英数字ID（ファイル内の識別用）
    name: str                # パーツ名（日本語）
    material: str            # 表革 / 裏地 など
    qty: int
    finished: list[Point]    # 仕上がり線（閉じた多角形）
    cut: list[Point]         # 裁断線（閉じた多角形）
    folds: list[tuple[Point, Point, str]] = field(default_factory=list)    # 折り線
    guides: list[tuple[Point, Point, str]] = field(default_factory=list)   # 基準線（底線・芯止まり等）
    notches: list[tuple[Point, Point]] = field(default_factory=list)       # 合印（短い線）
    places: list[tuple[list[Point], str]] = field(default_factory=list)    # 付け位置（閉じた形）
    holes: list[tuple[Point, float, str]] = field(default_factory=list)    # 穴（中心, 半径, ラベル）
    stitches: list[list[Point]] = field(default_factory=list)              # ステッチ線
    skives: list[list[Point]] = field(default_factory=list)                # 漉き範囲の境界
    inner_cuts: list[list[Point]] = field(default_factory=list)            # 内側の切り込み（窓・スリット）
    notes: list[str] = field(default_factory=list)
    grain: bool = True       # 方向矢印を描くか

    def bbox(self):
        pts = list(self.cut) + [q for n in self.notches for q in n]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)

    def cut_area_cm2(self) -> float:
        """裁断形状の面積（靴ひも公式）。"""
        a = 0.0
        pts = self.cut
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            a += x1 * y2 - x2 * y1
        return abs(a) / 2 / 100.0


def rect(x0, y0, x1, y1) -> list[Point]:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rect_piece(pid, name, material, qty, w, h, allow=(0, 0, 0, 0), **kw) -> Piece:
    """仕上がり w×h の長方形パーツ。allow = (上, 右, 下, 左) の縫い代。"""
    t, r, b, l = allow
    return Piece(pid, name, material, qty,
                 finished=rect(0, 0, w, h),
                 cut=rect(-l, -t, w + r, h + b), **kw)


def notch_pair(x_left, x_right, y, length=4.0):
    """左右の辺の外側（裁断線側）に向かう合印。"""
    return [((x_left, y), (x_left - length, y)), ((x_right, y), (x_right + length, y))]


@dataclass
class Pattern:
    spec: dict
    pieces: list[Piece]
    hardware: list[dict]
    steps: list[str]
    checks: list[tuple[str, bool, str]]


def edge_turn_piece(pid, name, material, qty, w, h, turn, relief=1.5, stitch=3.0, skive=None,
                    plain=(0, 0, 0, 0), **kw) -> Piece:
    """ヘリ返し仕立ての長方形パーツ。

    turn   : ヘリ返し代 (上, 右, 下, 左)。0 の辺は切り目（コバ）。
    relief : 角の逃げ。両隣の辺がヘリ返しの角は、角から relief mm 外側を通る45°で切り落とす。
    stitch : 仕上がり線からステッチまでの距離（ヘリ返しの辺のみ）。
    skive  : 漉き幅（仕上がり線から内側）。None ならヘリ返し代と同じ。
    plain  : ヘリ返ししない辺の縫い代（ぬりたし） (上, 右, 下, 左)。
    """
    a4 = [turn[i] or plain[i] for i in range(4)]
    t, r, b, l = a4
    tt, tr, tb, tl = [e > 0 for e in turn]
    corners = [((0, 0), l, t, (-1, -1), tl and tt), ((w, 0), r, t, (1, -1), tr and tt),
               ((w, h), r, b, (1, 1), tr and tb), ((0, h), l, b, (-1, 1), tl and tb)]
    cut = []
    for i, ((cx, cy), ex, ey, (sx, sy), both) in enumerate(corners):
        if both:
            # 角を 45° に切り落とす： |x-cx| + |y-cy| = relief の線
            a = (cx + sx * ex, cy + sy * (relief - ex)) if ex > relief else (cx + sx * relief, cy)
            bpt = (cx + sx * (relief - ey), cy + sy * ey) if ey > relief else (cx, cy + sy * relief)
            # 時計回り順に並べる（上辺→右辺→下辺→左辺）
            pair = [a, bpt] if i in (0, 2) else [bpt, a]
            cut += pair
        else:
            cut.append((cx + sx * ex, cy + sy * ey))
    p = Piece(pid, name, material, qty, finished=rect(0, 0, w, h), cut=cut, **kw)
    sk = skive
    # 漉き線（ヘリ返しのある辺だけ内側へ）
    if any(turn):
        s_t, s_r, s_b, s_l = [(sk if sk is not None else e) if e else 0 for e in turn]
        r_ = rect(s_l, s_t, w - s_r, h - s_b); p.skives.append(r_ + r_[:1])
        st = [stitch if e else 0 for e in turn]
        r_ = rect(st[3], st[0], w - st[1], h - st[2]); p.stitches.append(r_ + r_[:1])
    return p


def estimate_weight(spec, area):
    """素材ごとの面積(cm²)から重量を見積もる。革（厚み×密度）か、布（目付 g/m²）。戻り値：(内訳文字列, 合計g)"""
    s = spec["settings"]
    if "material_gsm" in s:
        parts = [(m, a / 10000 * s["material_gsm"].get(m, 0)) for m, a in area.items()]
        hw = s.get("hardware_g", 25)
        txt = " + ".join("%s %.0f g" % (m, g) for m, g in parts if g) + " + 副資材 約 %d g" % hw
        return txt, sum(g for _, g in parts) + hw
    lg = area.get("表革", 0) * s["leather_thickness_mm"] / 10 * s["leather_density_g_cm3"]
    li = area.get("裏地", 0) / 10000 * s["lining_gsm"]
    return "革 %.0f g + 裏地 %.0f g + 副資材 約 26 g" % (lg, li), lg + li + 26

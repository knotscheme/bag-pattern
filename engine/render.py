"""型紙の出力：Illustrator 編集用の原寸 SVG、A4 分割印刷 PDF、資材表 Markdown。"""
from html import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm as MM
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

from .model import Pattern, Piece

# 線の種類（Illustrator 上でもグループ名で区別できる）
STYLES = {
    "cut":    {"label": "裁断線",     "stroke": "#000000", "w": 0.35, "dash": None},
    "finish": {"label": "仕上がり線", "stroke": "#1F5FBF", "w": 0.25, "dash": [3, 1.5]},
    "fold":   {"label": "折り線",     "stroke": "#C0392B", "w": 0.25, "dash": [6, 1.5, 1, 1.5]},
    "stitch": {"label": "ステッチ線", "stroke": "#8E44AD", "w": 0.2,  "dash": [0.8, 0.8]},
    "skive":  {"label": "漉き線",     "stroke": "#D68910", "w": 0.2,  "dash": [4, 1, 1, 1, 1, 1]},
    "guide":  {"label": "基準線",     "stroke": "#7A7A7A", "w": 0.2,  "dash": [1, 1]},
    "notch":  {"label": "合印",       "stroke": "#000000", "w": 0.35, "dash": None},
    "place":  {"label": "付け位置",   "stroke": "#2E8B57", "w": 0.25, "dash": [2, 1]},
    "hole":   {"label": "穴",         "stroke": "#000000", "w": 0.25, "dash": None},
    "grain":  {"label": "方向",       "stroke": "#7A7A7A", "w": 0.2,  "dash": None},
}
GAP = 18          # パーツ間の余白 mm
LABEL_H = 16      # 小さいパーツの下に取るラベル領域 mm
SHEET_W = 900     # 配置シートの幅 mm


# --------------------------------------------------------------------------
# パーツ → 描画要素（パーツ原点基準の mm 座標）
# --------------------------------------------------------------------------
def piece_ops(p: Piece):
    """{レイヤー名: [要素]} を返す。要素は ('path', pts, closed) / ('circle', c, r) / ('text', pt, str, size, anchor)。"""
    L = {k: [] for k in STYLES}
    L["text"] = []
    L["cut"].append(("path", p.cut, True))
    if p.finished != p.cut:
        L["finish"].append(("path", p.finished, True))
    for pts in p.inner_cuts:
        L["cut"].append(("path", pts, False))
    for pts in p.stitches:
        L["stitch"].append(("path", pts, False))
    for pts in p.skives:
        L["skive"].append(("path", pts, False))
    for a, b, lab in p.folds:
        L["fold"].append(("path", [a, b], False))
        L["text"].append(("text", _mid(a, b, 1.5), lab, 2.5, "middle"))
    for a, b, lab in p.guides:
        L["guide"].append(("path", [a, b], False))
        L["text"].append(("text", _mid(a, b, 1.5), lab, 2.5, "middle"))
    for a, b in p.notches:
        L["notch"].append(("path", [a, b], False))
    for pts, lab in p.places:
        L["place"].append(("path", pts, True))
        xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
        L["text"].append(("text", ((min(xs) + max(xs)) / 2, max(ys) + 3), lab, 2.2, "middle"))
    for c, r, lab in p.holes:
        L["hole"].append(("circle", c, r))
        L["text"].append(("text", (c[0], c[1] + r + 3), lab, 2.2, "middle"))

    x0, y0, x1, y1 = p.bbox()
    w, h = x1 - x0, y1 - y0
    inside = w >= 70 and h >= 70
    lines = ["%s  %s ×%d" % (p.name, p.material, p.qty)]
    fx = [q[0] for q in p.finished]; fy = [q[1] for q in p.finished]
    lines.append("仕上がり %g×%g / 裁断 %g×%g mm" % (round(max(fx) - min(fx), 1), round(max(fy) - min(fy), 1),
                                                   round(w, 1), round(h, 1)))
    lines += p.notes
    if inside:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - 4 * len(lines) / 2
        for i, s in enumerate(lines):
            L["text"].append(("text", (cx, cy + i * 5), s, 3.5 if i == 0 else 2.8, "middle"))
        if p.grain:
            gy = cy + len(lines) * 5 + 6
            L["grain"].append(("path", [(cx, gy), (cx, gy + 40)], False))
            L["grain"].append(("path", [(cx - 2, gy + 4), (cx, gy), (cx + 2, gy + 4)], False))
            L["grain"].append(("path", [(cx - 2, gy + 36), (cx, gy + 40), (cx + 2, gy + 36)], False))
        label_w = 0
    else:
        label_w = 0
        for i, s in enumerate(lines[:3]):
            size = 3.0 if i == 0 else 2.5
            L["text"].append(("text", (x0, y1 + 5 + i * 4.2), s, size, "start"))
            label_w = max(label_w, sum(size if ord(ch) > 0x2000 else size * 0.55 for ch in s))
    piece_ops.label_w = label_w
    return L, (0 if inside else LABEL_H)


def _mid(a, b, dy):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - dy)


# --------------------------------------------------------------------------
# 配置（棚詰め）
# --------------------------------------------------------------------------
def layout(pattern: Pattern):
    items = []
    for p in pattern.pieces:
        ops, extra = piece_ops(p)
        x0, y0, x1, y1 = p.bbox()
        items.append((p, ops, x0, y0, max(x1 - x0, piece_ops.label_w), y1 - y0 + extra))
    items.sort(key=lambda t: -t[5])
    placed, x, y, row_h = [], GAP, GAP + 20, 0
    for p, ops, x0, y0, w, h in items:
        if x + w > SHEET_W - GAP and x > GAP:
            x, y, row_h = GAP, y + row_h + GAP, 0
        placed.append((p, ops, x - x0, y - y0))
        x += w + GAP
        row_h = max(row_h, h)
    width = max(SHEET_W, x)
    return placed, width, y + row_h + GAP


# --------------------------------------------------------------------------
# SVG（Illustrator 用）
# --------------------------------------------------------------------------
def _d(pts, closed, ox, oy):
    s = "M" + " L".join("%.3f,%.3f" % (x + ox, y + oy) for x, y in pts)
    return s + (" Z" if closed else "")


def _attrs(key):
    st = STYLES[key]
    a = 'fill="none" stroke="%s" stroke-width="%g" stroke-linejoin="miter"' % (st["stroke"], st["w"])
    if st["dash"]:
        a += ' stroke-dasharray="%s"' % ",".join("%g" % v for v in st["dash"])
    return a


def _gid(s):
    return s.replace(" ", "_").replace("（", "_").replace("）", "").replace("・", "_").replace("×", "x")


def write_svg(pattern: Pattern, path):
    placed, W, H = layout(pattern)
    spec = pattern.spec
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">' % (W, H, W, H),
           '<g id="タイトル">',
           '<text x="%g" y="%g" font-family="sans-serif" font-size="7" fill="#000">%s  型紙（原寸 1:1・単位 mm）</text>'
           % (GAP, GAP + 6, escape(spec["name"])),
           '<text x="%g" y="%g" font-family="sans-serif" font-size="3.2" fill="#333">%s</text>'
           % (GAP, GAP + 13, escape(_legend_text())),
           '</g>']
    for i, (p, ops, ox, oy) in enumerate(placed, 1):
        out.append('<g id="P%02d_%s">' % (i, _gid(p.name)))
        for key, elems in ops.items():
            if not elems:
                continue
            label = STYLES[key]["label"] if key in STYLES else "文字"
            out.append('<g id="P%02d_%s">' % (i, label))
            for e in elems:
                if e[0] == "path":
                    out.append('<path d="%s" %s/>' % (_d(e[1], e[2], ox, oy), _attrs(key)))
                elif e[0] == "circle":
                    (cx, cy), r = e[1], e[2]
                    out.append('<circle cx="%.3f" cy="%.3f" r="%g" %s/>' % (cx + ox, cy + oy, r, _attrs(key)))
                elif e[0] == "text":
                    (tx, ty), s, size, anchor = e[1], e[2], e[3], e[4]
                    out.append('<text x="%.3f" y="%.3f" font-family="sans-serif" font-size="%g" text-anchor="%s" fill="#000">%s</text>'
                               % (tx + ox, ty + oy, size, anchor, escape(s)))
            out.append('</g>')
        out.append('</g>')
    out.append('</svg>')
    path.write_text("\n".join(out), encoding="utf-8")
    return W, H


def _legend_text():
    return "凡例：実線=裁断線 / 青破線=仕上がり線 / 赤一点鎖線=折り線 / 紫点線=ステッチ / 橙鎖線=漉き幅 / 灰点線=基準線 / 緑破線=付け位置 / 短線=合印"


# --------------------------------------------------------------------------
# PDF（1ページ目：全体図＋資材、以降：A4 原寸分割）
# --------------------------------------------------------------------------
FONT = "JP"
_FONT_FILES = ["/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
               "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf"]


def _register_font():
    """日本語フォントを PDF に埋め込む（見つからなければ非埋め込みの CID フォント）。"""
    global FONT
    if FONT in pdfmetrics.getRegisteredFontNames():
        return
    import os
    from reportlab.pdfbase.ttfonts import TTFont
    for f in _FONT_FILES:
        if os.path.exists(f):
            pdfmetrics.registerFont(TTFont("JP", f))
            return
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))
    FONT = "HeiseiKakuGo-W5"


def write_pdf(pattern: Pattern, path, bom_lines):
    _register_font()
    placed, W, H = layout(pattern)
    pw, ph = A4
    c = canvas.Canvas(str(path), pagesize=A4)
    margin, overlap = 10, 10
    tw, th = pw / MM - 2 * margin, ph / MM - 2 * margin
    sx, sy = tw - overlap, th - overlap
    cols, rows = int(W // sx) + 1, int(H // sy) + 1

    # 1ページ目：全体図
    scale = min(tw / W, (th * 0.55) / H)
    c.setFont(FONT, 12)
    c.drawString(margin * MM, ph - 15 * MM, "%s  型紙 全体図（縮小）" % pattern.spec["name"])
    org = (margin, 22)
    _draw_all(c, placed, scale, org, ph)
    c.setStrokeColorRGB(0.7, 0.7, 0.7); c.setLineWidth(0.3); c.setDash([])
    for r in range(rows):
        for q in range(cols):
            x, y = org[0] + q * sx * scale, org[1] + r * sy * scale
            c.rect(x * MM, ph - (y + sy * scale) * MM, sx * scale * MM, sy * scale * MM)
            c.setFont(FONT, 6); c.setFillColorRGB(0.5, 0.5, 0.5)
            c.drawString((x + 1) * MM, ph - (y + 3) * MM, _tile(r, q))
    c.setFillColorRGB(0, 0, 0)
    ty = org[1] + H * scale + 8
    c.setFont(FONT, 7)
    for line in bom_lines:
        if ty > th + margin - 2:
            c.showPage(); c.setFont(FONT, 7); ty = 15
        c.drawString(margin * MM, ph - ty * MM, line)
        ty += 3.6
    c.showPage()

    # 原寸タイル
    for r in range(rows):
        for q in range(cols):
            ox, oy = q * sx, r * sy
            c.saveState()
            p = c.beginPath()
            p.rect(margin * MM, ph - (margin + th) * MM, tw * MM, th * MM)
            c.clipPath(p, stroke=0, fill=0)
            _draw_all(c, placed, 1.0, (margin - ox, margin - oy), ph)
            c.restoreState()
            c.setStrokeColorRGB(0.6, 0.6, 0.6); c.setLineWidth(0.3); c.setDash([2, 2])
            c.rect(margin * MM, ph - (margin + th) * MM, tw * MM, th * MM)
            c.setDash([])
            c.line((margin + sx) * MM, ph - margin * MM, (margin + sx) * MM, ph - (margin + th) * MM)
            c.line(margin * MM, ph - (margin + sy) * MM, (margin + tw) * MM, ph - (margin + sy) * MM)
            c.setFont(FONT, 8); c.setFillColorRGB(0.3, 0.3, 0.3)
            c.drawString(margin * MM, ph - 6 * MM,
                         "%s  [%s]  %d列×%d行  右・下の灰線で次のページと重ねる（重なり %dmm）"
                         % (pattern.spec["name"], _tile(r, q), cols, rows, overlap))
            if r == 0 and q == 0:
                c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.4)
                c.rect((margin + 3) * MM, ph - (margin + th - 3) * MM, 50 * MM, 50 * MM)
                c.drawString((margin + 5) * MM, ph - (margin + th - 57) * MM, "5cm 確認用（実寸で印刷）")
            c.setFillColorRGB(0, 0, 0)
            c.showPage()
    c.save()
    return cols * rows


def _tile(r, q):
    return "%s%d" % (chr(ord("A") + q), r + 1)


def _draw_all(c, placed, s, org, ph, min_text=1.2):
    def X(x): return (org[0] + x * s) * MM
    def Y(y): return ph - (org[1] + y * s) * MM
    for p, ops, ox, oy in placed:
        for key, elems in ops.items():
            if key == "text":
                c.setFillColorRGB(0, 0, 0)
                for _, (tx, ty), txt, size, anchor in elems:
                    if size * s < min_text:
                        continue
                    c.setFont(FONT, size * s / 0.3528)
                    fn = c.drawCentredString if anchor == "middle" else c.drawString
                    fn(X(tx + ox), Y(ty + oy), txt)
                continue
            st = STYLES[key]
            r_, g_, b_ = (int(st["stroke"][i:i + 2], 16) / 255 for i in (1, 3, 5))
            c.setStrokeColorRGB(r_, g_, b_)
            c.setLineWidth(st["w"] * MM * max(s, 0.3))
            c.setDash([v * MM * s for v in st["dash"]] if st["dash"] else [])
            for e in elems:
                if e[0] == "path":
                    pa = c.beginPath()
                    pts = e[1]
                    pa.moveTo(X(pts[0][0] + ox), Y(pts[0][1] + oy))
                    for x, y in pts[1:]:
                        pa.lineTo(X(x + ox), Y(y + oy))
                    if e[2]:
                        pa.close()
                    c.drawPath(pa, stroke=1, fill=0)
                elif e[0] == "circle":
                    (cx, cy), r = e[1], e[2]
                    c.circle(X(cx + ox), Y(cy + oy), r * s * MM, stroke=1, fill=0)
    c.setDash([])


# --------------------------------------------------------------------------
# 資材表・重量見積もり
# --------------------------------------------------------------------------
def bom(pattern: Pattern):
    s = pattern.spec["settings"]
    rows, area = [], {}
    for p in pattern.pieces:
        a = p.cut_area_cm2() * p.qty
        area[p.material] = area.get(p.material, 0) + a
        rows.append((p.name, p.material, p.qty, p.cut_area_cm2(), a))
    leather_g = area.get("表革", 0) * s["leather_thickness_mm"] / 10 * s["leather_density_g_cm3"]
    lining_g = area.get("裏地", 0) / 10000 * s["lining_gsm"]
    hw_g = 15 + 5 + 4 + 2   # 金属ファスナー・内ファスナー・芯・カシメ等（概算）
    total = leather_g + lining_g + hw_g
    target = pattern.spec["dimensions_cm"].get("weight_g")

    md = ["# %s 資材表" % pattern.spec["name"], "",
          "寸法：幅 %(width)g × 高さ %(height)g × マチ %(gusset)g cm、持ち手 %(handle_length)g cm" % pattern.spec["dimensions_cm"],
          "仕立て設定：" + "、".join("%s=%s" % kv for kv in s.items()),
          "", "## パーツ", "", "| パーツ | 素材 | 枚数 | 1枚の面積 cm² | 合計 cm² |", "|---|---|---|---|---|"]
    md += ["| %s | %s | %d | %.0f | %.0f |" % r for r in rows]
    md += ["", "必要面積：" + " / ".join("%s %.0f cm²" % kv for kv in area.items()) + "（裁ち合わせのロスは含まない）",
           "", "## 副資材", "", "| 品名 | 数量 | 仕様 | 用途 |", "|---|---|---|---|"]
    md += ["| %(name)s | %(qty)d | %(spec)s | %(use)s |" % h for h in pattern.hardware]
    md += ["", "## 重量の見積もり", "",
           "革 %.0f g + 裏地 %.0f g + 副資材 約 %d g = **約 %.0f g**" % (leather_g, lining_g, hw_g, total)]
    if target:
        md.append("公称 %g g との差：%+.0f g（革の厚み・密度の設定で調整）" % (target, total - target))
    md += ["", "## 整合チェック", ""]
    md += ["- %s %s：%s" % ("OK" if ok else "**要確認**", name, detail) for name, ok, detail in pattern.checks]
    md += ["", "## 縫製手順（案）", ""]
    md += ["%d. %s" % (i, t) for i, t in enumerate(pattern.steps, 1)]
    md += ["", "## 写真から読み取った構造", ""]
    md += ["- [%s] %s（%s）" % (o["confidence"], o["item"], o["evidence"]) for o in pattern.spec.get("observations", [])]
    if pattern.spec.get("dimension_notes"):
        md += ["", "> " + pattern.spec["dimension_notes"]]
    pdf_lines = [l.replace("**", "").replace("| ", "").replace(" |", "  ").strip("|") for l in md
                 if l and not l.startswith("|---")]
    return "\n".join(md) + "\n", pdf_lines


# --------------------------------------------------------------------------
# ミニチュア（縮小）PDF：指定ページ数に収まる最大の縮尺で、パーツを分割せずに詰める
# --------------------------------------------------------------------------
NICE_SCALES = [1/2, 2/5, 1/3, 3/10, 1/4, 1/5, 1/6, 1/8, 1/10]


def _skyline_place(sky, W, H, pw, ph):
    """スカイライン法：最も低く（同じなら左に）置ける位置を探す。sky = [(x, w, y)]。"""
    best = None
    for i, (x, _, _) in enumerate(sky):
        if x + W > pw + 1e-6:
            break
        y, rem, j = 0, W, i
        while rem > 1e-6 and j < len(sky):
            y = max(y, sky[j][2]); rem -= sky[j][1]; j += 1
        if rem > 1e-6 or y + H > ph:
            continue
        if best is None or (y, x) < (best[1], best[0]):
            best = (x, y)
    return best


def _skyline_add(sky, x, W, top):
    out = []
    for sx, sw, sy in sky:
        ex = sx + sw
        if ex <= x or sx >= x + W:
            out.append((sx, sw, sy)); continue
        if sx < x:
            out.append((sx, x - sx, sy))
        if ex > x + W:
            out.append((x + W, ex - x - W, sy))
    out.append((x, W, top))
    out.sort()
    return out


def _pack_pages(items, s, pw_mm, ph_mm, gap):
    """items: (piece, ops, x0, y0, w, h) を縮尺 s でページに詰める（スカイライン法、パーツは分割しない）。"""
    pages = []
    for p, ops, x0, y0, w, h in items:
        W, H = w * s + gap, h * s + gap
        if W - gap > pw_mm or H - gap > ph_mm:
            return None
        for pg in pages:
            pos = _skyline_place(pg["sky"], W, H, pw_mm + gap, ph_mm + gap)
            if pos:
                break
        else:
            pages.append({"sky": [(0, pw_mm + gap, 0)], "placed": []})
            pg = pages[-1]
            pos = (0, 0)
        x, y = pos
        pg["sky"] = _skyline_add(pg["sky"], x, W, y + H)
        pg["placed"].append((p, ops, x / s - x0, y / s - y0))
    return [pg["placed"] for pg in pages]


ORDERS = [lambda t: (-t[5], -t[4]), lambda t: -t[4] * t[5], lambda t: (-t[4], -t[5]),
          lambda t: -max(t[4], t[5])]


def _best_pack(items, s, aw, ah, max_pages):
    """並べ順を何通りか試し、max_pages 以内に収まる配置を返す。"""
    for key in ORDERS:
        pk = _pack_pages(sorted(items, key=key), s, aw, ah, 4)
        if pk and len(pk) <= max_pages:
            return pk
    return None


def write_mini_pdf(pattern: Pattern, path, max_pages=2, page_groups=(("表革",), ("裏地",)), exclude=(),
                   expand_qty=False):
    """縮小型紙。page_groups ごとに1ページ（全ページ同じ縮尺）。収まらなければ全パーツを max_pages に詰める。"""
    _register_font()
    pw, ph = A4
    margin, head = 8, 12
    aw, ah = pw / MM - 2 * margin, ph / MM - 2 * margin - head

    def collect(mats):
        out = []
        for p in pattern.pieces:
            if (mats and p.material not in mats) or p.pid in exclude:
                continue
            ops, extra = piece_ops(p)
            x0, y0, x1, y1 = p.bbox()
            item = (p, ops, x0, y0, max(x1 - x0, piece_ops.label_w), y1 - y0 + extra)
            out += [item] * (p.qty if expand_qty else 1)
        return out

    plan = None
    if page_groups and len(page_groups) <= max_pages:
        groups = [collect(g) for g in page_groups]
        for s in NICE_SCALES:
            packed = [_best_pack(g, s, aw, ah, 1) for g in groups]
            if all(pk and len(pk) == 1 for pk in packed):
                plan = (s, [pk[0] for pk in packed], ["・".join(g) for g in page_groups])
                break
    if plan is None:
        items = collect(None)
        for s in NICE_SCALES:
            pages = _best_pack(items, s, aw, ah, max_pages)
            if pages and len(pages) <= max_pages:
                plan = (s, pages, ["全パーツ"] * len(pages))
                break
    if plan is None:
        raise SystemExit("%d ページに収まりません" % max_pages)
    s, pages, titles = plan

    ratio = "1/%g" % round(1 / s, 2)
    c = canvas.Canvas(str(path), pagesize=A4)
    for i, (placed, title) in enumerate(zip(pages, titles), 1):
        c.setFont(FONT, 9)
        c.drawString(margin * MM, ph - (margin + 4) * MM,
                     "%s  ミニチュア型紙  縮尺 %s  %d/%d  %s" % (pattern.spec["name"], ratio, i, len(pages), title))
        c.setFont(FONT, 6)
        c.drawString(margin * MM, ph - (margin + 8) * MM,
                     "「実際のサイズ」で印刷（拡大縮小なし）。右上のバーが %.0f mm なら正しい縮尺（原寸5cm）。"
                     "実線=切る / 赤一点鎖線=折る / 紫点線=ステッチ / 緑破線=付け位置%s" % (50 * s, "（枚数分すべて配置済み）" if expand_qty else ""))
        _draw_all(c, placed, s, (margin, margin + head), ph, min_text=0.9)
        # 縮尺確認バー（ヘッダー右上）：原寸5cm を縮尺で描く
        q = 50 * s
        bx, by = pw / MM - margin - q, margin + 2.5
        c.setStrokeColorRGB(0, 0, 0); c.setLineWidth(0.5); c.setDash([])
        c.line(bx * MM, ph - by * MM, (bx + q) * MM, ph - by * MM)
        for tx in (bx, bx + q):
            c.line(tx * MM, ph - (by - 1.5) * MM, tx * MM, ph - (by + 1.5) * MM)
        c.setFont(FONT, 6)
        c.drawRightString((bx - 1.5) * MM, ph - (by + 0.8) * MM, "原寸5cm = %.0f mm" % q)
        c.showPage()
    c.save()
    return s, len(pages)

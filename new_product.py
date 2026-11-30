"""新しい商品の準備：写真の取り込み → 分割タイル → 写真の実測 → 仕様書と分析表のひな形。

使い方（例）:
  python3 new_product.py tote02 "ミニトート" --photos ~/Downloads/a.jpg ~/Downloads/b.jpg \
      --size 22 18 9 --handle 24.5 --weight 200 --category トートバッグ --material "牛革 1.0mm"

この後：Claude が photos/<id>/tiles/*_sheet.png を全部見て分析表を埋め、仕様書を完成させ、generate.py を実行する（CLAUDE.md の手順）。
"""
import argparse, copy, json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import tiles  # noqa: E402


def measure(photo):
    """写真の本体らしき範囲（背景より暗い所）と縦横比。写真ごとの縮尺の手がかり。"""
    import compare
    import numpy as np
    m = compare.mask_from_photo(photo)
    ys, xs = np.where(m)
    if len(ys) == 0:
        return None
    try:
        t, b, l, r = compare.body_box(m)
    except ValueError:                       # 背景が暗い・模様がある写真は自動では測れない（分析で手で測る）
        return {"全体の範囲px": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], "本体の範囲px": None, "注意": "自動測定できず（背景が暗い）"}
    return {"全体の範囲px": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
            "本体の範囲px": [int(l), int(t), int(r), int(b)], "本体 高さ/幅": round(float((b - t) / max(1, r - l)), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("id"); ap.add_argument("name")
    ap.add_argument("--photos", nargs="+", required=True)
    ap.add_argument("--size", nargs=3, type=float, metavar=("幅cm", "高さcm", "マチcm"), required=True)
    ap.add_argument("--handle", type=float, default=None); ap.add_argument("--weight", type=float, default=None)
    ap.add_argument("--template", default="tote_panels_edge_turned")
    ap.add_argument("--category", default=""); ap.add_argument("--material", default=""); ap.add_argument("--notes", default="")
    a = ap.parse_args()

    pdir = ROOT / "photos" / a.id
    pdir.mkdir(parents=True, exist_ok=True)
    names = []
    for i, src in enumerate(a.photos, 1):
        dst = pdir / ("%d%s" % (i, Path(src).suffix.lower()))
        shutil.copyfile(src, dst); names.append(str(dst.relative_to(ROOT)))
    tiles.main(str(pdir))
    meas = {n: measure(ROOT / n) for n in names}
    (pdir / "measure.json").write_text(json.dumps(meas, ensure_ascii=False, indent=2), encoding="utf-8")

    base = json.loads((ROOT / "specs" / "_template.json").read_text(encoding="utf-8"))
    sp = copy.deepcopy(base)
    sp.update({"id": a.id, "name": a.name, "template": a.template, "source_photos": names,
               "analysis": "specs/%s_analysis.md" % a.id})
    sp["dimensions_cm"] = {"width": a.size[0], "height": a.size[1], "gusset": a.size[2]}
    if a.handle: sp["dimensions_cm"]["handle_length"] = a.handle
    if a.weight: sp["dimensions_cm"]["weight_g"] = a.weight
    sp["plan"].update({"category": a.category, "material": a.material, "status": "分析中"})
    if a.notes: sp["plan"]["notes"] = a.notes
    sp["compare"], sp["views"] = [], []
    out = ROOT / "specs" / ("%s.json" % a.id)
    if out.exists():
        print("specs/%s.json は既にあるので上書きしません" % a.id)
    else:
        out.write_text(json.dumps(sp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    an = ROOT / "specs" / ("%s_analysis.md" % a.id)
    if not an.exists():
        an.write_text((ROOT / "specs" / "_analysis_template.md").read_text(encoding="utf-8")
                      .replace("{id}", a.id).replace("{name}", a.name)
                      .replace("{size}", "幅 %g × 高さ %g × マチ %g cm" % tuple(a.size))
                      .replace("{measure}", json.dumps(meas, ensure_ascii=False, indent=2)), encoding="utf-8")
    print("準備完了：photos/%s/tiles/*_sheet.png を全部見て specs/%s_analysis.md を埋め、specs/%s.json を完成させてから\n"
          "  python3 generate.py specs/%s.json" % (a.id, a.id, a.id, a.id))


if __name__ == "__main__":
    main()

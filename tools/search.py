"""仕様書の数値を少しずつ変えて、写真とのシルエット一致度が最も高い組み合わせを探す。"""
import copy, itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.viewer3d.build import write_viewer
import compare

ROOT = Path(__file__).resolve().parent.parent

def setp(d, path, v):
    ks = path.split("."); 
    for k in ks[:-1]: d = d.setdefault(k, {})
    d[ks[-1]] = v

def run(spec_path, grid):
    base = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    best = None
    keys = list(grid)
    for vals in itertools.product(*grid.values()):
        sp = copy.deepcopy(base)
        for k, v in zip(keys, vals): setp(sp, k, v)
        write_viewer(sp, ROOT / "output" / sp["id"] / "3D_ビューア.html")
        tmp = ROOT / "output" / sp["id"] / "_search.json"
        tmp.write_text(json.dumps(sp, ensure_ascii=False), encoding="utf-8")
        score = compare.main(str(tmp), quiet=True)
        print(dict(zip(keys, vals)), "→ %.1f%%" % score, flush=True)
        if best is None or score > best[0]: best = (score, dict(zip(keys, vals)))
    tmp.unlink()
    write_viewer(base, ROOT / "output" / base["id"] / "3D_ビューア.html")
    return best

if __name__ == "__main__":
    grid = json.loads(sys.argv[2])
    print("最良:", run(sys.argv[1], grid))

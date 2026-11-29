#!/usr/bin/env python3
"""把 .cube LUT 转成 X-T3 自定义胶片行（xt3-cfw / Palette 引擎），生成 SD 启动卡文件。

前置：
  1) 已在 _work/xt3-cfw/repo/xt3-cfw-main 里跑通 tools/xt3_build.py build（生成 build/{standard,fast}）
  2) pip install numpy
用法：
  python build_5207.py --lut 素材/vision3-250d-2383-v1.cube --name "KODAK 5207" \
      --desc "Vision3 250D negative" "2383 print emulation" "Kodak film look" \
      --icon K5 --out 卡文件_5207快速
"""
import argparse
import hashlib
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent / "_work" / "xt3-cfw" / "repo" / "xt3-cfw-main"


def parse_cube(path: Path):
    size = None
    rows = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("LUT_3D_SIZE"):
                size = int(line.split()[1])
                continue
            if line.startswith(("DOMAIN_MIN", "DOMAIN_MAX", "TITLE")):
                continue
            p = line.split()
            if len(p) == 3:
                rows.append((float(p[0]), float(p[1]), float(p[2])))
    arr = np.array(rows, dtype=np.float64)
    if size is None or arr.shape[0] != size ** 3:
        raise SystemExit(f"not a 3D cube LUT: size={size} entries={arr.shape[0]}")
    return size, arr


def sample_to_16cube(size: int, arr: np.ndarray) -> bytes:
    """三线性降采样到 16³；输出为 Palette 的 lut 格式（R,G,B 嵌套、R 最慢）12,288 B。"""
    n = 16
    g = np.linspace(0.0, 1.0, n)
    grid = np.stack(np.meshgrid(g, g, g, indexing="ij"), -1).reshape(-1, 3)
    x = grid * (size - 1)
    i0 = np.clip(np.floor(x).astype(int), 0, size - 2)
    f = x - i0
    out = np.zeros((grid.shape[0], 3), np.float64)
    # .cube 顺序：红变化最快 → index = b*n² + g*n + r
    for dr in (0, 1):
        for dg in (0, 1):
            for db in (0, 1):
                w = (f[:, 0] if dr else 1 - f[:, 0]) * (f[:, 1] if dg else 1 - f[:, 1]) * (f[:, 2] if db else 1 - f[:, 2])
                idx = (i0[:, 2] + db) * (size * size) + (i0[:, 1] + dg) * size + (i0[:, 0] + dr)
                out += w[:, None] * arr[idx]
    return np.clip(np.rint(out * 255.0), 0, 255).astype(np.uint8).reshape(n, n, n, 3).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lut", required=True, help=".cube 路径（16³ 或更高，sRGB 输入输出）")
    ap.add_argument("--name", required=True, help="胶片行名称，≤12 个 ASCII 字符")
    ap.add_argument("--desc", nargs=3, required=True, help="三行描述，每行 ≤28 ASCII 字符")
    ap.add_argument("--icon", default="K5", help="两个字符：大字+小字，如 K5")
    ap.add_argument("--row", type=int, default=1, help="放在第几行（默认第 1 行，其余行隐藏）")
    ap.add_argument("--out", default=str(HERE / "卡文件_自定义"))
    a = ap.parse_args()

    size, arr = parse_cube(Path(a.lut))
    tbl = sample_to_16cube(size, arr)
    print(f"LUT {a.lut}: {size}³ -> 16³ table, {len(tbl)} bytes, sha256 {hashlib.sha256(tbl).hexdigest()}")

    sys.path.insert(0, str(REPO / "palette"))
    os.chdir(REPO)
    import engine as G

    eng = G.Engine()
    rows = [None] * eng.rows
    rows[a.row - 1] = dict(name=a.name, lines=list(a.desc), lut=tbl, icon=a.icon,
                           base="PRO Neg. Std", plain=False)
    image = G.apply(eng, rows)
    changed = G.check_diff(eng, image)
    G.require(eng.code_hash(image) == eng.code_hash(), "code range changed")
    G.check_store_sum(eng, image)
    std_ffinit = G.make_ffinit(eng, image)
    G.check_pair(eng, image, std_ffinit)
    fast_ffinit, small = G.make_fast(eng, image)
    G.check_fast(eng, image, fast_ffinit, small)
    back = G.read_rows(eng, lambda at, sz: image[at:at + sz])
    print("rows read back:", [(r["name"], r["lines"]) for r in back])

    out = Path(a.out)
    (out / "fast").mkdir(parents=True, exist_ok=True)
    (out / "standard").mkdir(parents=True, exist_ok=True)
    (out / "fast" / "ffboot.bin").write_bytes(small)
    (out / "fast" / "ffinit.bin").write_bytes(fast_ffinit)
    (out / "standard" / "ffboot.bin").write_bytes(image)
    (out / "standard" / "ffinit.bin").write_bytes(std_ffinit)
    (out / "table.bin").write_bytes(tbl)
    for p in ("fast/ffboot.bin", "fast/ffinit.bin", "standard/ffboot.bin", "standard/ffinit.bin"):
        fp = out / p
        print(p, fp.stat().st_size, hashlib.sha256(fp.read_bytes()).hexdigest())
    print(f"\nOK: card files in {out / 'fast'} (copy ffinit.bin + ffboot.bin to card root)")


if __name__ == "__main__":
    main()

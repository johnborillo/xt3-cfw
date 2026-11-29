# 自开发（Self-developed）

本目录是本仓库的**自开发内容**：在 `xt3-cfw` 框架之上加入的第三方胶片模拟（custom film rows）与相关工具/文档。原仓库其余部分是上游代码，未改动。

## 已实现内容

| 项 | 说明 |
| --- | --- |
| **KODAK 5207 胶片行** | 基于开源 LUT `vision3-250d-2383-v1.cube`（Kodak Vision3 250D 负片 + 2383 打印片，65³，sRGB 输入输出）降采样为相机 16³ 色彩表；在胶片模拟菜单里作为独立一行，带名称、3 行描述、胶片罐图标（`K5`），并接入 Q 菜单 / I.Q. 菜单 / RAW CONVERSION / 回放与拍摄信息图标 |
| **固定 16 行结构** | 第 1 行 = KODAK 5207，第 2–16 行 = NEUTRAL 02–16（identity 表，仅用于保持相机验证过的 16 行列表结构；后续可替换成其它 LUT） |
| **构建脚本** | `scripts/build_5207_16row.py`：LUT → 16³ 表 → Palette 引擎 → 卡文件；`scripts/build_5207.py`：单行版本（第一版，未在真机通过） |
| **文档** | `docs/说明.md`（完整流程/输入/哈希/测试方法）、`docs/排障记录.md`（首次上机"卡错误"的排查） |
| **素材** | `assets/vision3_250d_table_16x16x16.bin`（生成好的 12,288 B 色彩表） |
| **哈希** | `hashes/SHA256SUMS.txt` |

## 构建产物（不入库，见 .gitignore）

```
build_5207_16row/
  fast/ffinit.bin      40,808 B       58c29557830592320fe54cc2ccf40e88efa46e70a561015c1506990f84a44732
  fast/ffboot.bin      31,318,016 B   e9a7a0a90c2be7d70e0fc30a33c2f3a32d75cd0a6d3caf03d0121d9f45aad820
  standard/ffinit.bin  40,808 B       4eef5108a90e30f660d4d2470415925bff5aa96115823dcfcf42ea5e9d0cb454
  standard/ffboot.bin  64,684,032 B   651f7f7c3c3ff8ee0b53682c78e0b7a3644c01f0bdf215cca26f2cb7f5ab105a
```

## 复现步骤

1. 输入（自行下载，不入库）：
   - 官方 **X-T3 5.11** `FWUP0019.DAT`（SHA-256 `9f2c75fd…`）
   - **FujiMod** 的 X-T3 5.11 recovery SD boot zip（https://fujimod.com/recovery/ 生成，内含 `ffinit.bin` `ffboot.bin`，哈希 `c51adc52…` / `f6663dda…`）
   - 官方 **X-T4 2.12** `FWUP0024.DAT`（SHA-256 `853d273b…`）
2. 构建引擎：`python tools/xt3_build.py build <recovery.zip> build --x4 FWUP0024.DAT`（产物应与上游锁定哈希一致）
3. 生成自定义行：`python 自开发/scripts/build_5207_16row.py`（需要 numpy；读取 `assets/vision3_250d_table_16x16x16.bin`，调用 `palette/engine.py` 只改数据区）
4. 卡文件：把 `fast/ffinit.bin` + `fast/ffboot.bin` 放到 SD 卡根目录（**先拷 ffboot.bin 再拷 ffinit.bin**，卡在相机内格式化）。

## 边界与风险

- 运行在**官方 5.11** 之上、**SD 卡启动**（零刷机）；拔卡即回原厂/R10。
- 不含 R10 的 NN/RA、WA/AA、0.5 档 H/S；含 CN/BB/FX Blue/大颗粒。
- 行颜色数据直接来自第三方 LUT 的 sRGB 映射，属于第一版近似；用相机实测后可再迭代（换域映射，或用 Palette 正规拟合流程）。
- 第三方 LUT 不随本目录分发（见 .gitignore / 许可）；本目录自有内容（脚本、16³ 表、文档）可随项目 MIT 许可分发。

## 致谢

- [johnborillo/xt3-cfw](https://github.com/johnborillo/xt3-cfw)（本仓框架）
- [FujiMod](https://github.com/justjake/fujimod)（SD boot / recovery）
- [sjclijie/grmod-origin-luts](https://github.com/sjclijie/grmod-origin-luts)（5207 LUT 来源，CC BY-SA 4.0 / MIT 混合）

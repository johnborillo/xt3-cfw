# 自开发（Self-developed）

本目录是本仓库的**自开发内容**：在 `xt3-cfw` 框架之上加入的第三方胶片模拟（custom film rows）与相关工具/文档。原仓库其余部分是上游代码，未改动。

> 已通过 fork `rubinxiao31-coder/xt3-cfw` 推送，PR: https://github.com/johnborillo/xt3-cfw/pull/7

## 已实现内容

| 项 | 说明 |
| --- | --- |
| **16 行自定义胶片** | 第 1 行 `KODAK 5207`（Vision3 250D + 2383 打印模拟）；其余 15 行为真实胶片/风格 look：PORTRA 400/800、PRO 400H、EKTAR 100、VELVIA 100、EKTACHROME、VISION3 500T、KODACHROME、GOLD 200、SUPERIA 400、AEROCOLOR、ETERNA 500T、AMBER、FADE、NEUTRAL（中性对照） |
| **全链路接入** | 每行有名称、3 行描述、胶片罐图标（GVFF）；接入胶片菜单、Q 菜单、I.Q. 菜单、RAW CONVERSION、回放/拍摄信息图标 |
| **色彩表** | 每个 look 从 65³（Amber/Fade 为 33³）LUT 三线性降采样到相机 16³/12,288 B 表；共 16 张表（`assets/tables/`） |
| **构建脚本** | `scripts/build_16looks.py`（最终 16 行版）、`scripts/build_5207_16row.py`（单 look 版）、`scripts/build_5207.py`（第一版） |
| **文档** | `docs/说明.md`、`docs/排障记录.md`、`docs/验收报告.md` |
| **哈希** | `hashes/SHA256SUMS.txt` |

## 最终卡文件（未入库，见 .gitignore；可用脚本重建）

| 文件 | 大小 | SHA-256 |
| --- | ---: | --- |
| `fast/ffinit.bin` | 40,808 | `94905169812845338ededb9fcaedaea7f22809f745de35427e82e595e0320763` |
| `fast/ffboot.bin` | 31,305,728 | `1c8abc4e675d9ec0e314f030fe51225175fc9a520008396814f694ee1964346c` |
| `standard/ffinit.bin` | 40,808 | `5ab84c897532700c84d69e8a0483eca031afb5bd6ae02fb03b5349a76433b7b0` |
| `standard/ffboot.bin` | 64,684,032 | `4fed9f50f0d14bf8ffb1ec3a1b0d4536085d9f45dcec65669470d9e3e453c659` |


## 当前进度（2026-11-29）

- **cfw 卡（官方 5.11 基底）**：16 look 全保真；二级菜单实验：A/A2 失败（子页在 RAM 区不被相机接受），A3（资源区子页）待真机验证，A4/A5 备用。
- **R10 原生槽合并**：已逆向 R10 20 槽自定义胶片机制（film ID 0x1147..0x115A、文本 0x2000..0x2013、记录表/曲线表地址）；结论：R10 原生颜色格式=单条 30 点 14-bit 曲线+参数矩阵，**不支持 16³ LUT**，LUT→曲线误差下限 5.3%（不可接受）。
- **LUT 引擎移植（终极路线）**：已确认可行并开工（阶段 9）——cfw LUT 引擎可原位复制进 R10 空闲区 0x1513000+；keystone trampoline→重打包→离线校验链路已通（M1）；槽记录 f3 已解出（0x8917C4 20×12B 记录表 + UTF-16 名称区 0x8918C0+）。剩余：9 个颜色 hook 合并、room 块迁移、槽登记、1 槽 5207 候选镜像。
- 详细文档：docs/合并分析_R10加滤镜.md（阶段 1-8）、docs/二级菜单可行性分析.md、docs/二级菜单实现_A纯数据版.md。

## 复现步骤

1. 输入（自行下载，不入库）：
   - 官方 **X-T3 5.11** `FWUP0019.DAT`（`9f2c75fd…`）
   - **FujiMod** X-T3 5.11 recovery SD boot zip（https://fujimod.com/recovery/，`ffinit` `c51adc52…` / `ffboot` `f6663dda…`）
   - 官方 **X-T4 2.12** `FWUP0024.DAT`（`853d273b…`）
   - 第三方 LUT 集：[sjclijie/grmod-origin-luts](https://github.com/sjclijie/grmod-origin-luts) 的 `lut/*.cube`
2. `python tools/xt3_build.py build <recovery.zip> build --x4 FWUP0024.DAT`（应与上游锁定哈希一致）
3. `python 自开发/scripts/build_16looks.py`（需要 numpy；读取 `assets/tables/*.bin`，调用 `palette/engine.py` 只改数据区）
4. 卡文件：把 `fast/ffinit.bin` + `fast/ffboot.bin` 放到 SD 卡根目录（**先拷 ffboot.bin 再拷 ffinit.bin**，卡在相机内格式化）。

## 边界与风险

- 运行在**官方 5.11** 之上、**SD 卡启动**（零刷机）；拔卡即回原厂/R10。
- 不含 R10 的 NN/RA、WA/AA、0.5 档 H/S；含 CN/BB/FX Blue/大颗粒。
- 颜色是**第三方胶片模拟 LUT 的直接映射**（第一版近似，非厂商官方色彩科学）；相机实测可再迭代：换域映射、或走 Palette 正规拟合（需要相机 RAW + Lightroom 参考）。
- 第三方 LUT 不随本目录分发（许可见 `.gitignore`/NOTICE）；本目录自有内容（脚本、16³ 表、文档）可随项目 MIT 许可分发。

## 致谢

- [johnborillo/xt3-cfw](https://github.com/johnborillo/xt3-cfw)
- [FujiMod](https://github.com/justjake/fujimod)
- [sjclijie/grmod-origin-luts](https://github.com/sjclijie/grmod-origin-luts)（LUT 来源，混合许可 CC BY-SA 4.0 / MIT）

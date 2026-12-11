# 仓库工作约定

## 手工布线与最终截图验收

- **所有 PCB 布线必须手工完成。** 每个网络的路径、走线层、折点和过孔位置都要手工确定。绝对禁止使用自动布线工具、插件或脚本自动寻路、补线或重布，整板、局部和单个网络均适用。脚本可以写入已手工确定的几何坐标。
- **禁止锐角走线与锐角分叉，异网电源留足裕量。** 走线折转统一采用 135°（45° 折线）或 90°，杜绝 `< 90°` 尖角、45° 斜插 T/Y 叉及重叠残段（分支应从直段 90° 垂直分出后再 135° 折转，或收敛为 `90° / 135° / 135°` 汇合）。不同电源网络（如 `+3V3` 与 `+5V`/`VBUS_USB`）在空旷区不得贴着 `0.15 mm` DRC 底线绕行，应主动让开至 `≥ 0.30 mm`（优先 `0.50 mm` 以上）并保持主干等宽；新增或移动过孔须同步避让正/背面丝印文字。
- **确认最终效果前，必须截图并实际查看。** 每次修改 PCB 或原理图后，从最终保存的工程截取 KiCad 视图，或用 KiCad 从该文件导出渲染图。打开图片查看总览，再放大改动区域，核对方向、所在面及图形和文字有无重叠、遮挡或裁切。涉及背面或内层时查看对应视图。发现问题先修正，再重新截图核对。交付时附上已核对的最终截图。即使 ERC、DRC 或 QA 通过，也必须完成这一步。

## 当前 `U2` LDO 腹下专属直连地孔精修版（2026-12-11）

- **打开 `U2`（`AP2112K-3.3` LDO）腹下 `+5V` U 型槽，为 `U2.2 (GND)` 紧贴直落专属地孔 `G_U2`（73 → 75 孔，GND 33 → 34 孔，0 器件挪动）**：
  - **拆开腹下 `F.Cu +5V` 竖桥改走 `In2.Cu`**：在 `U2.3 (EN, < 1 µA)` 上方手工新增双面盖油过孔 **`EN_V (113.850, 126.550)`**，经 `F.Cu` `90°` 短段（`0.20 mm`）接入，并沿 `U2` 下方空旷的 `In2.Cu` 走 `0.20 mm` `90°/135°` 折线直连既有 `+5V` 过孔 `(112.600, 129.100)`（距 `B.Cu +3V3` `≥ 0.625 mm`、距 `G_U2` `0.442 mm`、距 `In2.Cu GPIO15`/`+3V3` `≥ 0.99 mm`，完整避让 `SW2`/`U2` 正面丝印与背面 `18` `+0.893 mm`）；
  - **腹下直落 `G_U2 (112.400, 128.250)`**：在腾出的 `U2` 腹下正中手工落入 `U2.2` 专属低感/散热地孔 `G_U2`，经 `0.30 mm` `F.Cu` 实心铜桥直连 `U2.2` 焊盘左侧并汇入正面主地铜——将 `U2.2` 真实表层接地铜路径由原绕东侧窄颈约 **`4.8 mm`** 骤降至 **`0.525 mm`**（焊盘边到孔心，缩近 9 倍；距 `U2.1`/`U2.5` 焊盘 `≥ 0.456 mm`、距 `B.Cu +3V3` `0.325 mm`、距背面 `TX` `+2.344 mm`），同时保留 `G_LDO1 (113.590, 125.750)` 加强中下区地铜缝合。
- **正面地铜反增 `+0.74 mm²` + 8 份非铜/NPTH 生产层逐行零变动**：重填后 `F.Cu` 地铜由 `244.13` 增至 **`244.87 mm²`**，`In1.Cu` 仍为单块整片 **`363.32 mm²`**，`In2.Cu` `259.58 mm²`，`B.Cu` 双片 `317.27 mm²`。同步刷新 [U2 腹下地孔四层核对图](output/iter13-zoom-u2-gndvia-20261211.png)、[四层铜](output/iter13-copper-20261211.png)、[正反面 3D](output/silkscreen-front-back.png) 与 [3D 焊接图](output/board-3d-solder-guide.png)。
- 共 44 个器件、372 段走线、75 个过孔（34 颗 GND 孔：9 颗 `U1.33` 散热孔 + 25 颗非散热地孔）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（105 个孔槽：75 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 75 个 0.40 mm 过孔盘；`F.Mask`/`B.Mask`/`F.Paste`/`B.Paste`/`F.SilkS`/`B.SilkS`/`Edge.Cuts`/`NPTH` 共 8 份文件与上一版逐行零变动）。当前 PCB SHA-256 为 `4185448628d27b71a81d0ac2d11b247f1581e2f1f7e6e8ff469d32ec95380441`。[当前裸板 ZIP](output/production/esp32-c6-pico_RevB_JLC_20261211_ldo_direct_gnd_via.zip) · [制造校验清单](output/production/esp32-c6-pico_RevB_JLC_20261211_ldo_direct_gnd_via.manifest.json)

## 补 `G_U2` 前的方案 A · Cap / 晶振 / IC 零移线补 7 颗 GND 过孔精修版（2026-12-11）

- **按射频工程师复审意见零移线增补 7 颗双面盖油 GND 过孔（66 → 73 孔，GND 26 → 33 孔，0 器件挪动、0 走线改动）**：
  - **`G_CAP1 (106.650, 113.960)`**：对称插于 `C19` 与 `C20` 之间（与 `G03` 镜像对齐），将模拟/RF 电源滤波电容 `C19.2 (10 µF, V3A)` 接地距由 `1.543 mm` 降至 **`0.634 mm`**（`C20.2` 亦享双孔；阻焊净距 `0.126 mm`，距背面 `REV B` `+1.21 mm`）；
  - **`G_CAP2 (112.410, 113.980)`**：插于 `C15` 与 `C14` 正中，将 `+3V3` 去耦电容 `C15.2 (10 nF)`/`C14.2 (1 µF)` 各自直落 **`0.620 mm`**，彻底解耦 `C15` 与天线匹配电容 `C2.2` 共用 `G01` 的电源噪声回流（阻焊净距 `0.112 mm`，距背面 `C6 PICO` `+1.23 mm`）；
  - **`G_CAP3 (105.550, 118.550)`** 与 **`G_IC1 (106.200, 118.350)`**：前者紧贴左列去耦 `C10.2` 右侧（`1.921 → 0.670 mm`，打破左列 5 颗电容共 1 孔瓶颈），后者落于 `U1` 西角外侧（四层净距 `≥ 0.538 mm`），消除 `U1` 左侧 `8.1 mm` 无地孔空档；
  - **`G_XTAL1 (117.150, 118.850)`**：落于 40 MHz 晶振负载电容 `C5.2` 右下（`0.779 mm`，避让背面 `22` `+0.208 mm`），与 `GV09` 形成 `C5.2`/`Y1.4` 双孔夹护；
  - **`G_LDO1 (113.590, 125.750)`**：落于 `U2` 北侧 / `SW2` 底部塑料体下方（完整避让 `SW2` 正面丝印框线 `+0.240 mm` 与背面 `18` `+1.153 mm`，四层净距 `≥ 0.510 mm`），将 `U2.2`（LDO GND）最近地孔距由 `3.666 mm` 缩至 **`2.350 mm`**；
  - **`G_CAP4 (102.800, 114.980)`**：补于左上 `C8`/`J2.1`/`J2.2` 边沿（距 `C8.2` `1.376 mm`，四层净距 `≥ 0.304 mm`，避让背面 `1` `+0.253 mm`）。
- **四层铜零割裂 + 8 份非铜/NPTH 生产层逐行零变动**：全部 7 颗新孔均与各自目标焊盘同属 `F.Cu` 地铜岛，距四层异网线均 `≥ 0.270 mm`、距背面丝印均 `≥ 0.208 mm`；重填后四层铜面积与连通块数完全不变（`In1.Cu` 整片单块 **`363.71 mm²`**，`F.Cu` `244.13 mm²`，`In2.Cu` `261.18 mm²`，`B.Cu` `317.66 mm²`）。同步刷新 [7 孔局部核对图](output/iter12-zoom-gndvias-20261211.png)、[四层铜](output/iter12-copper-20261211.png)、[正反面 3D](output/silkscreen-front-back.png) 与 [3D 焊接图](output/board-3d-solder-guide.png)。
- 共 44 个器件、369 段走线、73 个过孔（33 颗 GND 孔：9 颗 `U1.33` 散热孔 + 24 颗非散热地孔）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（103 个孔槽：73 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 73 个 0.40 mm 过孔盘；`F.Mask`/`B.Mask`/`F.Paste`/`B.Paste`/`F.SilkS`/`B.SilkS`/`Edge.Cuts`/`NPTH` 共 8 份文件与上一版逐行零变动）。当时 PCB SHA-256 为 `a7b08e70741386188a072c1bb4bb3fc30ecc668fbebd130691995abb5ef1a7b3`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_cap_xtal_ic_gnd_vias.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_cap_xtal_ic_gnd_vias.manifest.json)

## 补 7 颗地孔前的 `BOOT` 丝印对称居中精修版（2026-12-11）

- **上移居中正面 `BOOT` 丝印与左侧 `RST` 对称齐平**：删除 `R19` 腾出 `SW2` 右上方空位后，手工将正面 `BOOT` 丝印垂直上移 `0.770 mm`，字框中心由 `(116.320, 125.320)` 调整至 **`(116.320, 124.550)`**（与 `SW1`/`SW2` 按键中心线 `Y = 124.550` 精确居中对齐，镜像呼应左侧 `RST` 的 `(103.755, 124.529)`；水平距 `SW2`/`J3` 焊盘对称 `0.340 / 0.355 mm`，上下距 `C25`/`C23` 焊盘 `1.165 / 0.815 mm`）。同步刷新 [正反面 3D](output/silkscreen-front-back.png) 与 [3D 焊接图](output/board-3d-solder-guide.png)。
- **除正面丝印外 12 份生产层文件逐行零变动**：四层铜（`F_Cu`/`In1_Cu`/`In2_Cu`/`B_Cu`）、双面阻焊/钢网、背面丝印、板框与 PTH/NPTH 钻孔经去时间戳逐行比对与上一版完全一致（44 器件 / 369 走线 / 66 过孔 / 96 孔槽；ERC/DRC/未连接/一致性全 0，独立 QA 52/63）。当时 PCB SHA-256 为 `c9f2347a77d15bf6a248682049b5f5766c274463723d7c8f0ed7a0912d036c22`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_boot_silk_center.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_boot_silk_center.manifest.json)

## 居中前的 RF 专属与共面接地过孔升级版（2026-12-11）

- **按射频工程师复审意见升级射频区 GND 过孔（63 → 66 孔，GND 23 → 26 孔，零器件挪动）**：
  - **`G_RF1 (110.050, 114.550)`**：在 `C3.2 (2.2 pF)` 正下方新增独立专属低感地孔，以 `0.25 mm` 实心铜颈直连（焊盘中心距由原 `1.36 mm` 骤降至 **`0.510 mm`**，钻孔距焊盘 `0.160 mm`），彻底解耦 `C3` 与 `C2`（专属地孔 `G01 (111.350, 113.660)`，`0.555 mm`）的共地过孔电感，避免 2.45 GHz 谐振漂移及二/三次谐波抑制劣化，并兼作 `U1.1 → C3.1` 右侧共面屏蔽（距 `RF_CHIP` `0.295 mm`）；
  - **`G_RF2 (108.820, 113.600)`**：在 `RF_CHIP`（`L1.1`/`C3.1`）左侧共面地铜舌区新增四层共面地屏蔽过孔（距 `RF_CHIP` `0.235 mm`、距 `C11.2` `0.230 mm`）；
  - **`G_RF3 (113.650, 113.680)`**：在 `C14.2` 右侧新增天线参考地前沿缝合过孔，使顶边 6 颗射频地孔（`G03`/`G_RF2`/`G_RF1`/`G01`/`G_RF3`/`G02`）形成 **`1.2–2.3 mm`**（`< λg / 28`）密集缝合。
- **内层 2 与底层匹配区正下方清线成整片地**：手工将 `In2.Cu GPIO0` 下让至 `Y = 115.35`（距 `G_RF1`/`S02`/`U1.29` ≥ `0.295 mm`）、`B.Cu +3V3` 下让至 `Y = 115.30`（距 `G_RF1` `0.375 mm`），使 `C3`/`L1`/`C2` 正下方 `In1.Cu`/`In2.Cu`/`B.Cu` 三层全部成为无走线割裂的连续地平面；新增 3 颗双面盖油地孔距异网线均 `≥ 0.23 mm`、距背面丝印（`C6 PICO` / `REV B` / `0`）均 `≥ 1.11 mm`。同步在 [verify_design.py](tools/verify_design.py) 固化 `C3.2`/`C2.2` 各自独立地孔 `≤ 0.60 mm` 校验，并刷新 [RF 地孔四联核对图](output/iter10-zoom-rf-gndvias-20261211.png)、[四层铜](output/iter10-copper-20261211.png)、[正反面 3D](output/silkscreen-front-back.png) 与 [3D 焊接图](output/board-3d-solder-guide.png)。
- 共 44 个器件、369 段走线、66 个过孔（26 颗 GND 孔），四个地铜区已重填（`In1.Cu` 整片单块地平面 **`363.71 mm²`**，`F.Cu` 地铜 `244.13 mm²`，`B.Cu` 地铜 `317.66 mm²`，全板异网电源 `≥ 0.400 mm`、GND 孔距异网线 `≥ 0.200 mm`）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（96 个孔槽：66 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 66 个 0.40 mm 过孔盘；`F.Mask`/`B.Mask`/`F.Paste`/`B.Paste`/`F.SilkS`/`B.SilkS`/`Edge.Cuts`/`NPTH` 共 8 份文件与上一版逐行零变动）。当时 PCB SHA-256 为 `7b438d007ef760bc6253cd033aaa94febcda859213c278cc53140adb2a93abca`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_rf_gnd_vias.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_rf_gnd_vias.manifest.json)

## 补地孔前的方案 A 零分支内联 50 Ω 射频匹配精修版（2026-12-11）

- **零短截线内联 π 型射频网络 + `0.30 mm` 近 50 Ω 线宽**：手工重构 `U1.1 → C3 → L1 → C2 → AE1.1` 2.4 GHz 匹配段——将 `C3 (2.2 pF)` 与 `L1 (3.0 nH)` 双横排于 `(109.725, 114.040)` / `(109.725, 113.240)`（`0°`），使 `C3.1`/`L1.1` 精确落于 `X = 109.405` 与 `U1.1` 严格垂直共线；将 `C2 (2.4 pF)` 竖放于 `(110.840, 113.560)`（`-90°`），使 `L1.2 → C2.1` 在 `Y = 113.240` 水平直连后由 `C2.1` 垂直直进 `AE1.1` 馈电焊盘。彻底消除原 `U1.1` 左偏折返、`78.6°` 锐角与 `C3` 的 `0.871 mm` 旁路短截线；`RF_CHIP`/`ANT_FEED` 线宽加粗至 **`0.30 mm`**（匹配嘉立创默认四层 7628 叠层近 50 Ω 共面微带，距 `U1.2` `0.225 mm`、距 `V3A` `0.251 mm`），有效露出射频总铜长由原 `5.325 mm`（含短截线）降至 **`3.905 mm`**（焊盘中心路径 `4.984 mm`）。
- **清除 `In1.Cu` 遗留挖空与参考地全覆盖**：删除 `In1.Cu` 历史遗留挖空 `RF_GND_STUB_L2_CLEAR`，将 `GND_In1.Cu` 与 `ANT_REFERENCE` 左上前沿扩展至 `X = 109.15`（严守 `Y ≥ 112.80` 净空线），实现 `C3`/`L1`/`C2` 全程正下方连续完整参考地；`G01` 微移至 `(111.350, 113.660)`（距 `In2.Cu GPIO0` `0.265 mm`、直连 `C3.2`/`C2.2` 地焊盘），`C15 (111.920, 114.080)`、`C14 (112.900, 114.080)` 与 `R18 (114.350, 115.020)` 顺势微右移 `0.10–0.30 mm`（`Y1`/`C4`/`C11` 零改动）。同步更新 [esp32-c6-pico.kicad_dru](esp32-c6-pico.kicad_dru)、[verify_design.py](tools/verify_design.py)、[render_solder_guide.py](tools/render_solder_guide.py)、`output/placement.csv`、[四联射频核对图](output/iter9-zoom-rf-inline-20261211.png)、[四层铜](output/iter9-copper-20261211.png)、[正反面 3D](output/silkscreen-front-back.png) 与 [3D 焊接图](output/board-3d-solder-guide.png)。
- 共 44 个器件、368 段走线、63 个过孔（23 颗 GND 孔），四个地铜区已重填（`In1.Cu` 整片单块地平面增至 **`363.71 mm²`**，`F.Cu` 地铜 `244.13 mm²`，`B.Cu` 地铜 `317.94 mm²`，全板异网电源 `≥ 0.400 mm`、GND 孔距异网线 `≥ 0.200 mm`）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（93 个孔槽：63 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 63 个 0.40 mm 过孔盘；`B.Mask`/`B.Paste`/`B.SilkS`/`Edge.Cuts`/`NPTH` 与上一版逐行一致）。当时 PCB SHA-256 为 `656dbcdbd35c526b5476489b2b57a7a9045e8d13fa9ec44e23e17a41d6f50ad9`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_rf_inline_50ohm.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_rf_inline_50ohm.manifest.json)

## 精修射频前的删 U5 直驱 RGB 与新增红色 3.3 V 电源指示灯版（2026-12-11）

- **移除 `U5` 电平转换芯片及周边（`-U5`/`-C26`/`-R19`，改 `GPIO8` 直驱 RGB）**：`WS2812B-2020-V6`（`C52917434`）规格书明确支持 `VDD = 3.3–5.3 V` 且 `VIH ≥ 0.55 × VDD`（5 V 供电时 `VIH ≤ 2.75–2.89 V`），3.3 V `GPIO8` 推挽输出满足稳健高电平裕量。两页原理图与 PCB 同步删除 `U5 (SN74LV1T34)`、`C26 (100 nF)`、`R19 (10 kΩ)` 与 `LED_DATA_5V` 网络，保留 `R9 = 3.3 kΩ` 上拉至 `+3V3`；`R15` 由 `0 Ω` 改为 **`499 Ω`**（复用 `R14` 的 `0402WGF4990TCE` / `C4125` 串联限流阻尼），`GPIO8` 经 `R15` 直驱 5 V 供电的 `D2.3 (DIN)`。同步删除 5 颗废弃过孔（`S09`/`G12`/`S35`/`S37`/`S38`）及全部左路 `+5V` 与双侧 `LED_DATA_5V` 废弃分支，手工将 `F.Cu GPIO8` 改为 `R9.2 → S32` 45° 短直连（省去整段左下长线）、`In2.Cu GPIO8` 从 `S32` 45° 斜穿中路直达 `S36 → R15.1`。
- **新增 `+3V3` 红色电源指示灯（`D7` + `R20`，零新增过孔）**：在 `power-io.kicad_sch` `+3V3` 输出端及原 `U5` 腾出的左侧黄金位置新增 **`R20`（`1.0 kΩ`，`0402WGF1001TCE` / `C11702`）** 与 **`D7`（`0603` 红色 LED，`KT-0603R` / `C2286`，工作电流约 `1.35 mA`）**。手工将 `R20` 置于 `(104.40, 120.55)` 精确续接左侧 `R7–R9` `1.00 mm` 等距阻容列并直连 `F.Cu +3V3` 竖干线；`D7` 置于 `(104.60, 121.89)`（`0°`，阴极 `K` 朝左直接汇入正面地铜、阳极 `A` 朝右短直连 `R20.2`，与上方 `R20` 及下方 `SW1` 丝印对称净距 `0.105 mm`，距 `USB_D−` ≥ `0.35 mm`）。同步更新两页原理图与 [本地符号库](libs/Pico_Design.kicad_sym)、`output/netlist.xml`、`design-spec.json`、`output/bom.csv`、[采购 Excel](output/esp32-c6-pico_RevB_采购BOM.xlsx)（44 颗 / 27 种立创料号，单板净料降至约 **¥17.02**）、`output/placement.csv`、[verify_design.py](tools/verify_design.py)、[verify_schematic_wiring.py](tools/verify_schematic_wiring.py)、[render_solder_guide.py](tools/render_solder_guide.py)、[3D 焊接图](output/board-3d-solder-guide.png)、[正反面 3D](output/silkscreen-front-back.png)、[四联局部核对图](output/iter8-zoom-pwrled-20261211.png) 与 [四层铜](output/iter8-copper-20261211.png)。
- 共 44 个器件、369 段走线、63 个过孔（23 颗 GND 孔），四个地铜区已重填（`In1.Cu` 整片单块地平面增至 **`363.26 mm²`**，`B.Cu` 双片地铜增至 **`317.94 mm²`**，全板异网电源 `≥ 0.400 mm`、GND 孔距异网线 `≥ 0.200 mm`）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（93 个孔槽：63 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 63 个 0.40 mm 过孔盘；`B.Mask`/`B.Paste`/`B.SilkS`/`Edge.Cuts`/`NPTH` 与上一版逐行一致）。当时 PCB SHA-256 为 `e818dc4892578cfe02028115c9b826ca6697ce25b6748ca9789af3d34e94a470`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_pwrled_direct_rgb.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_pwrled_direct_rgb.manifest.json)

## 删 U5 前的顶排阻容对齐、C2 回缩与晶振区布局布线精修版（2026-12-11）

- **`C15`/`C14` 精确齐平与 `L1`/`C2`/`C3` 射频匹配回缩**：手工将 `C15` 下移至 `(111.62, 114.08)`、`C14` 微右移至 `(112.64, 114.08)`（`90°`，`1.02 mm` 间距零庭院重叠），与左侧 `C8`/`L2`/`C19`/`C20`/`C11`（`Y = 114.05`）视觉拉直成排且严守 `ANT_RIGHT` 下沿，`F.Cu +3V3` 改为水平直连。同步将 0201 射频匹配三件微收至 `L1 (109.15, 113.80)`、`C2 (110.30, 113.225)`（顶庭院 `112.830` 完整退离 `ANT_NO_CU = 112.800`）、`C3 (110.30, 114.02)`（零触碰 `U1` 顶角庭院），射频主铜总长由 `4.487` 进一步缩至 **`4.454 mm`**（`≤ 4.50 mm`）；`G01 → (111.02, 113.62)`、`S02 → (110.88, 114.78)`，使 `In2.Cu GPIO0` 改走 `Y = 114.20` 完全退出 `ANT_REFERENCE (≤ 114.10)` 且两侧过孔对称净距达 **`0.305 mm`**。
- **晶振区布局收紧、`G02` 避让背面 `0` 丝印与 `XTAL_N` 45° 直连**：将 `C4` 改为 `90°` 竖放于 `Y1.1` 正上方 `(115.86, 114.55)`（填补右上空带并改 `XTAL_LOAD_P` 为垂直直连），`G02` 由 `(116.30, 113.925)` 左移至 `(115.20, 113.75)`（彻底移出背面排针 `"0"` 丝印字框、净距 `+0.544 mm`，且 `C4.2` 接地距由 `0.825` 缩至 **`0.733 mm`**），`R18` 下沉右靠至 `(114.25, 115.02)` 与 `C4.1` 水平直连，`XTAL_N` 借删 `G04` 腾出的空位 45° 斜穿直达 `Y1.3`，晶振总铜长由 `12.374` 降至 **`11.804 mm`**（`-0.570 mm`）。同步刷新 `output/placement.csv`、[3D 焊接图](output/board-3d-solder-guide.png)、[正反面 3D](output/silkscreen-front-back.png)、[四联局部核对图](output/iter7-zoom-rf-xtal-20261211.png) 与 [四层铜](output/iter7-copper-20261211.png)。
- 共 45 个器件、396 段走线、68 个过孔（24 颗 GND 孔），四个地铜区已重填（`In1.Cu` 仍为单块连续 `361.70 mm²` 地平面，全板异网电源 `≥ 0.400 mm`、GND 孔距异网线 `≥ 0.200 mm`）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（98 个孔槽：68 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 68 个 0.40 mm 过孔盘；`B.Mask`/`B.Paste`/`B.SilkS`/`Edge.Cuts`/`NPTH` 与上一版逐行一致）。当时 PCB SHA-256 为 `347405d8b82af489c7db94fa395e65cabb48b9bb1ea570d7c2de73fe7c7f57fa`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_rf_xtal_align.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_rf_xtal_align.manifest.json)

## 对齐前的冗余 GND 过孔清理与布线通道精修版（2026-12-11）

- **评估并删除 9 颗冗余/卡线 GND 过孔（77 → 68 孔，GND 33 → 24 孔）**：逐岛逐焊盘核对回流路径后，手工移除 9 颗无独立归属且挤占通道的 GND 过孔——`G04 (113.30, 116.30)`（无任何 GND 焊盘的 0.81 mm² 孤岛，严重卡死 `GPIO22`/`GPIO23`/`XTAL_N`）、`G07 (116.60, 117.48)`（与 `G09` 仅距 0.587 mm 重复，保留 `G06`/`G09` 后晶振四地焊盘仍全部 `≤ 0.962 mm`）、`G08 (105.71, 117.81)`（与 `G05` 同岛且卡死 `GPIO2` 与 `S35`/`S09`）、`G14 (107.70, 125.40)`、`G17 (106.77, 126.22)`、`G19 (112.05, 128.20)`（位于 `U2` 底部 `+5V` 异侧，未直连 `U2.2` 且迫使 `+5V` 缩细至 `0.28 mm`）、`G20 (116.88, 129.58)`（贴近 `B.Cu U0RXD` `0.170 mm` 与背面 `RX` 丝印）、`G21 (113.70, 130.10)`（踩 `0.150 mm` 底线紧贴 `F.Cu VBUS_USB`，`J1.A12/B1` 已有 `1.41 mm` 处 `J1.SH` 金属壳通孔与 `G23` 接地）及 `G24 (109.75, 132.65)`（USB 差分线下方孤立孔）。其余 24 颗 GND 过孔（9 颗 `U1.33` 散热孔 + 15 颗独立地岛/射频/晶振/ESD/去耦回流孔）逐一保留。
- **手工微调 8 颗过孔并理顺 13 条信号/电源通道（全板异网电源 `≥ 0.400 mm`、GND 孔距异网线 `≥ 0.200 mm`）**：手工微移 `G11 → (113.10, 122.70)`、`G13 → (105.72, 124.85)`、`G23 → (116.25, 131.05)`、`S35 (LED_DATA_5V) → (105.55, 118.10)`、`S37 (LED_DATA_5V) → (105.47, 122.62)`、`S09 (+5V) → (105.85, 118.78)`、`S41 (VBUS_USB) → (108.55, 126.75)`（左移远离 `B.Cu +5V` 由 `0.160 → > 1.15 mm`）与 `S21 (GPIO19) → (113.45, 119.48)`，8 颗移动孔均避让正/背面丝印 `≥ 0.250 mm`。同步手工改直 `In2.Cu` 的 `GPIO0`/`GPIO2`/`GPIO8`/`GPIO9_BOOT`/`GPIO14`/`GPIO15`/`GPIO18`/`GPIO19`/`GPIO22`/`GPIO23`/`U0TXD`/`LED_DATA_5V`、`B.Cu` 的 `U0RXD`/`CHIP_EN`/`+3V3`（至 `S05` 分支）/`+5V`（全主干等宽 `0.30–0.35 mm`，距 `S08 +3V3` 达 `0.550 mm`）及 `F.Cu` 的 `VBUS_USB`（在 `S43 (112.45, 130.03)` 90° 水平直连 `D3.2`，距 `+5V` 由 `0.263 → 0.630 mm`）与 `U2 +5V` 桥（`0.28 → 0.35 mm`）。背面地铜由 4 块碎片收敛为 2 块整片地铜；射频匹配、40 MHz 晶振、`USB_D+`/`D-`、`U1` 散热焊盘、双层辉光 `LOGO_GEMINI` 及全部 45 颗器件封装位置零改动。[四联局部放大核对图](output/iter6-zoom-vias-20261211.png) · [四层铜](output/iter6-copper-20261211.png) · [正反面 3D](output/silkscreen-front-back.png) · [3D 焊接图](output/board-3d-solder-guide.png)
- 共 45 个器件、402 段走线、68 个过孔，四个地铜区已重填（`In1.Cu` 仍为单块连续 `361.70 mm²` 地平面）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（98 个孔槽：68 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 68 个 0.40 mm 过孔盘；`F.Mask`/`B.Mask`/`F.Paste`/`B.Paste`/`F.SilkS`/`B.SilkS`/`Edge.Cuts`/`NPTH` 共 8 份文件与上一版逐行零变动）。当时 PCB SHA-256 为 `87e7c0645187bce050f8e5c0a0944a2cec6c140d51d7d3cb9658457ad82ab418`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_via_routing_polish.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_via_routing_polish.manifest.json)

## 精修前的板头双层辉光 Gemini Logo 丝印版（2026-12-11）

- **板头丝印 `LOGO_CODEX` 替换为方案 C 双层辉光 `LOGO_GEMINI`**：采用 Google Gemini 官方四圆弧星芒曲线，在 `AE1` 天线馈电白点右侧与奥特曼 `LOGO_KZL` 之间绘制纯 `F.SilkS` 原生图形（`0.15 mm` 线宽外轮廓星芒 + 实心白油内星核 + 左上/右下双小伴星，组名 `LOGO_GEMINI`，共 79 个图形单元）。实测外轮廓与内星核间绿油留白全周 `≥ 0.187 mm`（无糊墨风险），包络 `[112.54, 110.305]–[115.82, 113.215] mm`，距上板边 `0.305 mm`、距奥特曼 `0.420 mm`，高度与奥特曼（`110.26–113.21 mm`）精确齐平。同步更新 [verify_design.py](tools/verify_design.py) 为 `LOGO_GEMINI` 校验。[板头特写](output/gemini-logo-zoom-20261211.png) · [正反面 3D](output/silkscreen-front-back.png) · [3D 焊接图](output/board-3d-solder-guide.png)
- **除正面丝印外 12 份生产层文件逐行零变动**：四层铜（`F_Cu`/`In1_Cu`/`In2_Cu`/`B_Cu`）、双面阻焊/钢网、背面丝印、板框与 PTH/NPTH 钻孔经去时间戳逐行比对与上一版完全一致（45 器件 / 409 走线 / 77 过孔 / 107 孔槽；ERC/DRC/未连接/一致性全 0，独立 QA 52/63）。当时 PCB SHA-256 为 `2c8e9b2f35aaf0822c47af759fe14f55bc180bc3000db1a3988b30279b362a3a`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_gemini_logo.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261211_gemini_logo.manifest.json)

## 换 Logo 前的电源净距拉开与锐角分叉清零版（2026-12-10）

- **拉开两处 `+3V3` 走线对 `+5V` 过孔净距（`0.175 → 0.525–0.650 mm`）**：在用户最新手调版基础上，手工将内层 2（`In2.Cu`）底部 `+3V3` 主干从 `(110.60, 128.15)` 45° 右让至 `X = 111.10` 且全段统一为 **`0.40 mm`**，至 `+5V` 过孔 `(110.05, 129.10)` 净距由 `0.175 mm` 增至 **`0.650 mm`**；将底层 `B.Cu +3V3`（`0.35 mm`）在 `Y = 123.15` 以下右让至 `X = 112.60`，至 `+5V` 过孔 `(111.70, 123.89)` 净距由 `0.175 mm` 增至 **`0.525 mm`**。
- **消除全部 6 处电源锐角分叉（T 叉锐角 4 → 0）**：手工改直 `B.Cu +5V @ (111.65, 125.25)`（90° 水平分出 + 135° 折转）、`F.Cu +5V @ (114.15, 122.66)`（90°/135°/135° 汇合）、`F.Cu +3V3 @ (115.47, 127.96)`（90° 竖落并删去 `0.11 mm` 重叠残段）、`B.Cu +3V3 @ (111.96, 118.92)`（90° 水平分出），并顺带将 `F.Cu +5V @ U5.5` 与 `F.Cu VBUS_USB @ (107.55, 130.12)` 改为 90° T 叉。射频匹配（`AE1`/`L1`/`C2`/`C3`/`L2`）、40 MHz 晶振（`Y1`/`C4`/`C5`/`R18`）、`USB_D+`/`D-`、`U1` 散热盘及全部 45 颗器件封装位置零改动。[四联放大核对图](output/iter5-zoom-fixes-20261210.png) · [四层铜](output/iter5-copper-20261210.png) · [正反面](output/silkscreen-front-back.png)
- 共 45 个器件、409 段走线、77 个过孔，四个地铜区已重填（`In1.Cu` 仍为单块连续地平面）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（107 个孔槽：77 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 77 个 0.40 mm 过孔盘；`F.Mask` U1.33 12.96 mm²、`F.Paste` 9 窗、`B.Mask` 0 开窗）。当时 PCB SHA-256 为 `a47ad715203712b7606f1db0a4106f2c70a726b616902029d842f87fe846803e`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_clean_angles_pwr.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_clean_angles_pwr.manifest.json)

## 清锐角前的电源加粗、补地孔与整板细节精修（2026-12-10）

- **电源主干加粗（手工按段设宽）**：内层 2（0.5 oz）`+3V3` 主干（`U2.5 → J2.11`）由 `0.20 mm` 加粗至 **`0.35–0.40 mm`**；底层 `B.Cu` 与顶层 `F.Cu` 的 `+3V3`、`+5V`、`VBUS_USB` 空旷主供电段加粗至 **`0.25–0.40 mm`**（其中 `B.Cu` `VBUS_USB` 汇流桥为 `0.40 mm`，`B.Cu` `+3V3`/`+5V` 主干为 `0.30–0.35 mm`），`tools/verify_design.py` 同步更新电源线宽校验为 `0.20–0.40 mm`（信号线保持严格 `0.15 mm`）。
- **新增 3 颗双面盖油 GND 缝合过孔（74 → 77 孔）与过孔对余量拉开**：在 `C22.2` 旁 `(116.88, 129.58)`、`U2` 底部 `(112.05, 128.20)` 与 `C24.2`/`R10.2` 旁 `(104.90, 130.90)` 手工补齐 3 颗 `0.30 / 0.40 mm` 双面盖油 GND 过孔，且实测完整避让背面 `RX`（`0.17 mm`）、`TX`（`2.93 mm`）与 `14`（`0.43 mm`）丝印；将 `+3V3` 过孔由 `(111.98, 120.78)` 手工移至 `(111.96, 120.73)`，至 `GPIO15` 过孔孔心距由踩线 `0.550 mm` 拉开至 **`0.580 mm`**。
- **阻容微对齐、`BOOT` 居中与微残段清理**：`C24` 移至 `X = 104.20` 与 `R10` 齐列（与右侧 `D3`/`R11` `X = 115.80` 镜像对称），`C23` 移至 `Y = 127.45` 与 `R8` 水平齐平，`R15` 移至 `X = 115.90` 与 `C5` 齐列，`R19` 移至 `X = 116.43` 与 `C25` 齐列；正面 `BOOT` 丝印保持 1.00 mm 实际字高与 ≥ 0.15 mm 字距，居中至走廊中心 `X = 116.32` 且上下均匀避让 `R19.2` 与 `C23.2`；删除 `0.0005 mm` `B.Cu GND` 孤立残段与多处微折，理顺 `In2.Cu GPIO15`、`F.Cu U0TXD_MCU`、`B.Cu U0RXD`/`LED_DATA_5V`/`+3V3`/`VBUS_USB` 为标准 45°/90°。射频匹配（`AE1`/`L1`/`C2`/`C3`/`L2`）、40 MHz 晶振（`Y1`/`C4`/`C5`/`R18`）、`USB_D+`/`D-` 与 `U1` 散热焊盘零改动。[局部四联核对图](output/iter4-zoom-polish-20261210.png) · [四层铜](output/iter4-copper-20261210.png) · [正反面](output/silkscreen-front-back.png) · [3D 焊接图](output/board-3d-solder-guide.png) · [阻容焊接图](output/hand-solder-rc-map.png)
- 共 45 个器件、413 段走线、77 个过孔，四个地铜区已重填（`In1.Cu` 仍为单块连续 `361.77 mm²` 地平面）。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（107 个孔槽：77 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 77 个 0.40 mm 过孔盘；`F.Mask` U1.33 12.96 mm²、`F.Paste` 9 窗、`B.Mask` 0 开窗）。当时 PCB SHA-256 为 `0d21f219ba4f1ac8d5be7cbbf15ee00ab7bef0e4259a038b177fa84f74adbf16`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_power_gnd_polish.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_power_gnd_polish.manifest.json)

## 精修前的韩荣 USB-C 替换与全立创 BOM 降本统一（2026-12-10）

- **USB-C 母座换为韩荣 `TYPE-C-31-M-12`（立创 `C165948`）**：新建本地封装 `Pico:USB_C_HRO_TYPE-C-31-M-12`（基于 KiCad 原生韩荣 16P 封装，裁去伸出底板外的 3 段 `F.SilkS` 轮廓，复用 KiCad 内置 16P 卧贴 3D 模型），放置于 `(110.00, 135.10)` mm（底边外探 `0.75 mm`，庭院完整避让 `D4`/`D5`/`U2`/`R10`/`R11`）。焊盘至 Ø0.65 mm 定位孔净距由原 `0.234 mm` 增至 **`0.395 mm`**（无需倒角切脚）。手工微调两颗 `VBUS_USB` 过孔（`(107.55, 129.98)` / `(112.45, 129.96)`）、`USB_D-` 进出短线、对称 `CC1`/`CC2` 及 `In2.Cu +3V3`（距左定位孔 `0.735 mm`），背面 `USB` 与排针丝印无遮挡。[USB-C 局部四联图](output/iter3-zoom-usbc-20261210.png) · [四层铜](output/iter3-copper-20261210.png) · [正反面](output/silkscreen-front-back.png)
- **非射频全立创平替与料号精简（28 → 26 种，零得捷运费）**：射频匹配段（`AE1`/`L1`/`C2`/`C3`/`L2`）保持华新科/村田不动；其余常规电容全部统一为三星基础/现货料——`C8`/`C19`/`C20`/`C22`/`C23` 合并为 `10 µF 10 V`（`CL05A106MP5NUNC` / `C315248`），`C9`/`C14`/`C21`/`C25` 合并为 `1 µF 25 V`（`CL05A105KA5NQNC` / `C52923`），`C10`–`C13`/`C24`/`C26` 统一为 `100 nF 16 V`（`C1525`），`C15` 换为 `10 nF 50 V`（`C15195`）。同步换料：`Y1` 换凯越翔 `K2B400000810`（`C2835990`，40 MHz / 2016 / 8 pF / ±10 ppm），`D4` 换台舟 `USBLC6-2SC6`（`C2827654`），`D5` 换 `1N5819WS`（`C191023`，SOD-323 40 V 1 A），`D2` 更新为 `WS2812B-2020-V6`（`C52917434`）。两页原理图、PCB、`design-spec.json`、`output/bom.csv`、[采购 Excel](output/esp32-c6-pico_RevB_采购BOM.xlsx)（含单价与小计公式）、[3D 焊接图](output/board-3d-solder-guide.png) 与 [阻容焊接图](output/hand-solder-rc-map.png) 全部同步，小批量单板净料 BOM 降至约 **¥17.94**。
- 共 45 个器件、418 段走线、74 个过孔，四个地铜区已重填。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（104 个孔槽：74 颗 0.30 mm 过孔、24 颗 0.80 mm 排针孔、4 个 0.60 mm G85 USB 槽、2 颗 0.65 mm 定位孔；四层各 74 个 0.40 mm 过孔盘；`F.Mask` U1.33 12.96 mm²、`F.Paste` 9 窗、`B.Mask` 0 开窗）。当时 PCB SHA-256 为 `10d0c1a083c01ece798b1b2f3c742e0d35478528da6573c5151e5be1800b55bb`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_hro_usbc_costdown.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_hro_usbc_costdown.manifest.json)

## 改韩荣 USB-C 前的左上角齐列与直连、R18/C14 晶振理顺及椭圆按键（2026-12-10）

- **左上角布局与走线优化**：`R7`/`C12`/`C9`/`C10`/`R9` 统一对齐至 `X = 104.40 mm`、`1.00 mm` 等距排布（`Y = 115.55…119.55 mm`），形成垂直 `+3V3` 干线；将 `C8` 旁 `GND` 过孔由 `(103.52, 114.66)` 手工移至 `(105.55, 116.75)`（`C8.2` 经 `R7` 焊盘中缝 `X = 104.40` 接入 `C12.2` 地铜与地孔），`+3V3` 干线内收至 `X = 103.48 mm`，至 `J2.1` 铜边净距由 `0.197 mm` 增至 `0.555 mm`。`CHIP_EN` 改为顶层 `F.Cu` 直连（`R7.2 → C21.1 → U1.4`），删去冗余过孔 `(107.74, 115.74)` 及 3 段背面跳线（全板过孔由 75 减至 74）。
- **R18 & C14 区域与晶振优化**：`C14`（1 µF）移至 `(112.55, 114.08)` mm、`90°` 竖放紧贴 `C15`（避开天线右侧禁铺区）；`R18`（0 Ω）下移至 `(113.96, 114.75)` mm、`0°` 与 `C4` 水平齐平；`XTAL_P` / `XTAL_LOAD_P` / `XTAL_N` 全程顶层零过孔平行理顺，晶振总铜长由 `13.912` 缩至 `12.374 mm`（缩短 `1.538 mm`，其中 `XTAL_N` 缩短 `1.234 mm`），`AE1`/`L1`/`C2`/`C3`、`Y1`/`C4`/`C5` 与 `In1.Cu` 晶振参考地保持不变。
- **椭圆轻触开关替换（C3001423）**：`SW1`（RESET，`(107.15, 124.55)` mm）与 `SW2`（BOOT，`(112.88, 124.55)` mm）换为怡远 `YTS1T0163ABJ00`（立创 `C3001423`，`4.2 × 3.2 × 2.5 mm` 黑色椭圆顶按），采用 KiCad 内置 `Button_Switch_SMD:SW_SPST_PTS810` 封装（原理图、BOM、`design-spec.json` 与网表同步）。`R14` 微移至 `(111.80, 122.235)` mm，手工避让 3 颗周边过孔（`CHIP_EN (105.10, 124.55)`、`GND (107.70, 125.40)`、`U0TXD (111.62, 122.86)`）并理直背面 `+3V3`；`USB_D+`/`USB_D−`、`RF_CHIP`/`ANT_FEED` 与 `V3A` 逐段零改动。[改动区放大图](output/iter2-zoom-areas-20261210.png) · [四层铜](output/iter2-copper-20261210.png)
- 共 45 个器件、416 段走线、74 个过孔，四个地铜区已重填。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（相同 11 项既有历史差异）。当时 PCB SHA-256 为 `158c0d9d2587f61b36ca2a66dc2f381c697b800ec8b81d33946e5b87cb422637`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_tl_xtal_oval_sw.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_tl_xtal_oval_sw.manifest.json)

## 改左上角与椭圆按键前的 U1 全开窗散热焊盘、C21/C26 贴边 45° 与 R10 竖放对齐（2026-12-10）

- `Pico:QFN32_ESP32_C6FH4` 及 PCB 中 U1.33 改为整片 `3.60 × 3.60 mm` 正面露铜开窗（`F.Cu` + `F.Mask`，12.96 mm²），钢网由外圈六窗改为 `3 × 3` 圆角阵列（单格 `0.92 × 0.92 mm`，覆盖率 55.6%）。9 颗 `0.30 / 0.40 mm` 散热地孔保持原 `0.55 mm` 阵列，正面随焊盘裸露、背面绿油盖油塞油，继续适配嘉立创国内四层免费券；自定义 DRC 仅对 `U1.33` 放行过孔入焊盘，其余 66 孔双面阻焊净距检查保持不变。[U1 散热焊盘四联图](output/u1-epad-full-20261210.png) · [改动区放大图](output/iter-zoom-areas-20261210.png)
- 手工旋转 C21 至 `(106.50, 115.95)` mm、`−135°`（平行 U1 左上边，1 脚直连 U1.4 的 `CHIP_EN` 过孔，2 脚直接汇入正面地铜），C26 至 `(106.82, 121.10)` mm、`−45°`（平行 U1 左下边），手工将 `GPIO7`/`GPIO8` 两颗扇出过孔交替调为内排 `(107.92, 120.84)` / 外排 `(107.96, 121.50)` 以留出充裕净距。R10 改为 `(104.20, 132.50)` mm、`90°` 竖放，与右侧 R11 `(115.80, 132.50)` mm 左右对称，`CC1`/`GND` 走线同步镜像整理。射频、晶振与 USB D+/D− 全部走线逐段保持不变。[四层铜](output/iter-copper-20261210.png)
- 共 45 个器件、425 段走线、75 个过孔，四个地铜区已重填。ERC、DRC（含告警）、未连接与原理图一致性问题均为 0，独立 QA 为 52/63（与上一版相同的 11 项既有历史差异）。生产 Gerber/钻孔已回读校验（105 个孔槽、四层各 75 个 0.40 mm 过孔盘、`F.Mask` 12.96 mm²、`F.Paste` 9 窗、`B.Mask` U1 下方 0 开窗）。当时 PCB SHA-256 为 `8beee29366085155cb46f7d74cb8ac1cbba1ec75e65b7c74a1eac99707519de7`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_epad_full_45deg_r10.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261210_epad_full_45deg_r10.manifest.json)

## 改散热盘前的排针圆头与方形 GND 焊盘（2026-11-24）

- 天线端 J2.1（GPIO1）、J3.1（GPIO0）采用 Ø1.35 mm 圆焊盘。USB 端 J2.12、J3.12（GND）采用 1.35 × 1.35 mm 方焊盘。两列中间各脚均为圆形，全部 24 孔钻孔 Ø0.80 mm。工程封装与生成脚本同步维护此约定。[局部实测与截图](output/header-pad-clearance.png) · [四层铜](output/header-pad-copper.png) · [正反面](output/silkscreen-front-back.png)
- J2.1 到正面 +3V3 走线的铜边净距由 0.1150 增至 0.1967 mm，两只地焊盘到异网铜最小均为 0.650 mm。426 段走线、75 个过孔、45 个器件位置及网络均与右移版一致。四个铜区再次重填几何一致。ERC、DRC、未连接与一致性问题均为 0，独立 QA 52/63，原有 11 个失败项相同。
- 当时 PCB SHA-256 为 `cc4bb8c8e9bd303744c825e34ef756814187b8036df9ceb3dae1fbdc02294cc4`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_header_gnd_square.zip) · [制造校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_header_gnd_square.manifest.json)

## 改排针焊盘前的主控右移 0.30 mm 版（2026-11-24）

- U1 位于 (109.90, 118.35) mm、−45°。微调 C13、C14、R14，天线、晶振及左侧阻容原位。C10 处水平庭院净距 0.893 mm，C10 焊盘到最近过孔孔边 0.530 mm。U1 到 Y1 的最小庭院净距 0.027 mm。[前后对比](output/u1-right-comparison.png) · [整板正反面](output/silkscreen-front-back.png)
- 原有 74 个过孔全部保留，38 个移动，为 C13 在 (113.24, 118.46) mm 增加一个 GND 孔。75 孔全部 0.30 / 0.40 mm。沿用国内四层 OSP 免费券工艺、九个覆盖在绿油下的主控地孔和六个钢网开窗。ERC、DRC、未连接与原理图一致性均为 0。独立 QA 为 51/62，11 项与输入相同。[四层铜](output/u1-right-copper.png) · [焊接图](output/hand-solder-rc-map.png) · [复核记录](docs/U1_RIGHT_030_20261124.md)
- 当前 PCB SHA-256 为 `cc7ffbca3c066c137a77ce326fa9668cb4b1778029a33b615d5c7def42592199`。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_u1_right_030.zip) · [校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_u1_right_030.manifest.json)。国内四层免费券规则收录于 PCB 工作区共用的 `pcbs/AGENTS.md`，本仓库另存[详细工艺记录](docs/JLC_FREE_4L_20261124.md)。

## 主控右移前的国内四层免费券工艺（2026-11-24）

- 全部 74 个贯通过孔为 0.30 mm 钻孔 / 0.40 mm 铜盘。手工移动 58 个孔，45 个器件位置及安装面保持。采用 4 层、18 × 28 mm、1.6 mm、绿油白字、OSP、标准四层塞油，按 5 片单片和无阻抗管控下单。[归档生产包](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_free4l_030.zip) · [工艺规则](docs/JLC_FREE_4L_20261124.md)
- U1.33 是连续 3.60 mm 方形铜盘。保留 3 × 3 个接地孔，中心距 0.55 mm，均处于中央绿油覆盖区内。封装库、PCB、正面阻焊和六个钢网开窗须同步维护。其余普通孔也双面盖油。最新制造包采用常规工艺，取代历史版本的九孔树脂电镀要求。[最终开窗截图](output/via-030-thermal-pad.png) · [四层铜](output/via-030-copper.png) · [正反面](output/silkscreen-front-back.png)
- 当前 PCB SHA-256 为 `aef8bcdb60bbf7a2bc3eee71d1f8f062a34367dfa00027959f2e0c700796afe7`。ERC、DRC、未连接和一致性问题均为 0，独立 QA 51/62，11 项与输入相同。四层分别回读 74 个外径 0.40 mm 铜盘和全板 104 个孔槽。[校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_free4l_030.manifest.json)

## 改孔前的简洁丝印与顶部板名（2026-11-24）

- 背面 C6 PICO 与 REV B 居中成行，文字距上板边和第一排引脚文字各 1.25 mm，两段间的净距为 0.65 mm。USB 保留在接口旁，24 个排针标号逐脚对齐。正面只印 RST、BOOT 两项文字，保留两枚 Logo、封装轮廓及极性和方向标记。全部 29 个阻容可查独立焊接图。[板名位置对比](output/silkscreen-title-comparison.png) · [最终正反面](output/silkscreen-front-back.png) · [阻容焊接图](output/hand-solder-rc-map.png)
- 源 PCB SHA-256 为 `e1576bc922aa553bd81db99ac754631bdf6171bb22b87c0261e1cbfbf184d9cf`。四个铜区重填后几何一致，背面 Gerber 的 572 段文字笔画均已回读。相较板名在底部的简洁版，包内只更新背面丝印，其他 15 个文件逐字节一致。ERC、DRC、未连接和一致性均为 0，独立 QA 49/60，11 项与上版相同。[归档裸板 ZIP](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_back_title_top.zip) · [校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_back_title_top.manifest.json) · [板名在底部的上一版](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_minimal_silk.zip)

## 左置天线与推挽 RGB（简化丝印之前，2026-11-24）

- AE1 位于 (107.950, 111.270) mm、−90°，馈电端朝右，开路端铜片在左。U1 保持 −45°，Y1 位置不变。天线与晶振本体净距 5.263 mm，天线主线 4.453 mm。正面两枚原图案都在右侧，Codex 位于奥特曼左边，两图净距 0.547 mm。[前后截图](output/antenna-left-comparison.png) · [当时的正反面截图](output/silkscreen-front-back-antenna-left-20261124.png)
- GPIO8 和 WS2812B-2020 按用户决定保留。当前通过 U5 SN74LV1T34DCKR 推挽驱动，C26 为 100 nF。U5、D2、R19 和 C25 取 D5 后 +5V。R9 / R19 / R15 为 3.3 kΩ / 10 kΩ / 0 Ω。C11 / C14 / C15 为 100 nF / 1 µF / 10 nF。两页已同步，45 个器件、29 个阻容。[焊接图](output/hand-solder-rc-map.png) · [BOM](output/bom.csv)
- J1 采用 `Pico:USB_C_GCT_USB4105_GroundCorner`，两处定位孔至地焊盘均为 0.234 mm，孔距规则 0.20 mm。板框 18 × 28 mm，指定 JLC04161H-2116 / 1.6 mm / 有铅喷锡。74 个过孔均为 0.15/0.30 mm，U1.33 九孔填孔盖铜，其余 65 孔双面盖油。原生 ERC、DRC、未连接、一致性和补充 DFM 均 0，专项原理图 18/18，独立 QA 49/60。PCB SHA-256 为 `a874037c8856c7566a9b43572b7482ac1e19a2312b94bfe56aa83716f884df6f`。[投板复核](docs/PREFLIGHT_ANTENNA_LEFT_20261124.md) · [当时的裸板 ZIP](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_antenna_left.zip)

## 左置天线之前的丝印与整板复核（2026-11-24）

- 排针标称字高 0.85 mm，24 个标号的实际笔画中心逐脚对齐。正面八个阻容位号和背面 28 个定位位号均保留。定距采用 KiCad 支持的薄空格，核对网络时只忽略这些排印空格。C24 的正面标号是封装字段 `Solder legend`。更改位号时同步核对该字段、背面定位图和焊接图。67 处实印文字的最小实际字高约 1.00 mm，笔宽 0.15 mm，字内最小笔画间距 0.152 mm。[最终截图](output/silkscreen-front-back.png) · [焊接图](output/hand-solder-rc-map.png)
- R19 上移、C23 下移各 0.08 mm。仅手工微调供电和 RGB 短线，并为 C8、C23、D3 加了三个就近地孔。387 段线、70 个 0.15/0.30 mm 过孔，其中 U1.33 九孔填孔盖铜，61 个普通孔双面盖油。J1 两个定位孔的四层铺铜净距约 0.222 mm，固定焊盘两处 0.1944 mm 仍须 CAM 确认。[铜层截图](output/review-copper-20261124.png)
- 18 × 28 mm，四层、1.6 mm、有铅喷锡。ERC、工程 DRC、未连接、原理图一致性均 0。原理图专项 16/16，独立 QA 43/58。该版 PCB SHA-256 为 `40be644dd64079c7b3c1d2d21662df929d0d095aed61da7ffd9b522d95e50135`。[当时的复核](docs/PROJECT_REVIEW_20261124.md) · [当时的裸板 ZIP](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_silk_review.zip) · [校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_silk_review.manifest.json)

## 上一版排针与阻容丝印（2026-11-23）

- J2、J3 背面共 24 个功能标号均横排。标称字高 0.90 mm，笔宽 0.15 mm。每个字的实际笔画中心与对应焊盘同高，近端距焊盘中心 1.29 mm。须按背面视角和焊盘网络核对，保留 J2.8 为 GPIO8、J2.9 为 GPIO9_BOOT。[当时的正反面截图](output/silkscreen-front-back-20261123.png)
- 正面在焊位附近标出 C2、C4、C8、C24、R9、R10、R11、R18。背面中央的 `PASSIVE_PLACEMENT_TOP_VIEW` 组覆盖全部 19 个电容和 9 个电阻。按正面朝向、天线朝上读图，密集处的间距已拉开。以后移动阻容时同步核对背面定位图和焊接图。[带阻容值的正面焊接图](output/hand-solder-rc-map.png)
- 板框 18 × 28 mm。仅 R10 从 (104.15, 132.50) 移至 (103.70, 133.25) mm，角度从 90° 改为 180°，手工调整 CC1 和 GND 短线。共 44 个器件、380 段线、67 个 0.15/0.30 mm 过孔。原生 ERC、DRC、未连接及原理图一致性问题均为 0。独立 QA 同一套 57 项检查从 40 项通过升至 42 项，保留 15 项原有差异。[DRC](output/drc-final.json) · [独立 QA](output/qa.json)
- 当时的 PCB SHA-256 为 `b36bcb406786c022109bee486e2bc15a50aaec5eff0c30fae6929bc6ebeef58b`。两面丝印 Gerber 已回读，九孔填孔盖铜和 USB 两处 0.1944 mm 孔距仍需 CAM 确认。[当时的裸板 ZIP](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261123_header_RC.zip) · [制板包、孔位和丝印校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261123_header_RC.manifest.json)

## 此前手工 45° 布局与板头图案（2026-11-23）

- 用户要求手工 layout。根目录 U1 从 −90° 变为 −45°，中心为 (109.60, 118.35) mm。AE1 从 −90° 变为 +90°，中心为 (111.805025, 111.45) mm。周边元件、扇出、过孔和折点均手工指定。44 个器件的封装、网络与安装面经核对一致，20 个器件的位置或朝向有变动。[前后对比](output/rf-rotation-comparison.png)
- U1.1 → L1.1 与 L1.2 → AE1.1 的 F.Cu 主线合计 6.9033 → 3.2902 mm，全程无过孔。天线分区随馈电端调整，整板天线禁铺区、18 × 28 mm 板框、J1/J2/J3、按键、Y1/C4/C5 和晶振禁布区保留。晶振至天线本体 3.65 mm，晶振两地脚和两颗负载电容的最近地孔均在 0.825 mm 以内。晶振网络总铜长 11.96 → 14.26 mm。
- 共 379 段走线、67 个 0.15/0.30 mm 贯通过孔。U1.33 仍是原九个孔随封装旋转，填孔并盖铜，其余 58 孔双面盖油。重填铜后原生 ERC、DRC 错误/警告、未连接及一致性均 0。独立 QA 随封装角度变换原九孔白名单并检查直馈及两条匹配支路，同一脚本输入 36/54、最终 39/54，15 项既有失败保留。工程规则及阈值保持输入。[独立 QA](output/qa.json)
- 丝印复核发现两个图形组的成员实际都在 F.Silkscreen。奥特曼保持原位，将 Codex 整体向右移动 2.80 mm、向下移动 0.25 mm 后，两组丝印外框水平净距为 1.384688 mm。前后正面 Gerber 回读仅一个多边形平移。独立 QA 增加按实际图形层检查间距，输入 39/55、修正后 40/55，15 项既有失败保留。[正面截图](output/logo-spacing-comparison.png)
- 此版生产包为 1.6 mm、有铅喷锡。CAM 须确认九个填孔盖铜及 USB 两处 0.1944 mm 孔距。当时的 PCB SHA-256 为 `2bfec92b423a678fafff5a572bad5aabe49cd3fb21ebc0b750f6e072fb1462e0`。旋转前文件在 `tmp/manual-rotation-1795440072644/original/`，丝印修正前文件在 `tmp/logo-spacing-1795442449476/original/`。[当时的裸板 ZIP](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261123_45deg_logo.zip) · [丝印校验清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261123_45deg_logo.manifest.json) · [手工旋转记录](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261123_45deg.manifest.json)

## 旋转前的过孔与连接（2026-11-23）

- 根目录 PCB 共 63 个贯通过孔，全部为 0.15 mm 钻孔、0.30 mm 铜盘。U1.33 的 9 个孔填孔盖铜，其余 54 个双面盖油。Default 与 Power 网络类均使用这组布线默认值。
- 本轮以用户当前的 61 孔、402 段线、44 器件版本为输入，原位调整 34 个过孔。新增 C20.1 至 C11.1 的 1.00 mm 正面 V3A 走线，以及 (104.50, 117.10) 和 (109.45, 114.00) mm 处的两个 GND 过孔。已逐对象核对原有走线、器件和区域边界，四个铜区已重填。
- ERC、工程 DRC 错误及警告、未连接、原理图一致性问题均为 0。独立 QA 从本轮输入的 34/54 升至 36/54，剩余 18 项在输入中已存在，其中包括部分晶振地焊盘至最近地孔超过 1 mm。[DRC](output/drc-final.json) · [独立 QA](output/qa.json)
- 当前裸板仍为 4 层、1.6 mm、有铅喷锡。生产文件回读核对了 93 个孔和槽，四层铜图各有 63 个 0.30 mm 过孔铜盘。U1.33 九孔填孔盖铜及 J1 两处 0.1944 mm 孔距须由板厂 CAM 确认。[裸板 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261123_015via.zip) · [源文件校验和与逐项核对结果](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261123_015via.manifest.json)

## 板厚与过孔费用评估（2026-09-20 历史版本）

- 用户明确不介意板厚，要求优先使用厂商默认配置，不应再把历史 0.8 mm 或沉金当作硬性要求。根目录 PCB 现已改为 **1.6 mm / HASL**，订单说明采用免费默认的**有铅喷锡**；交付 [归档 JLC ZIP](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260920_1p6_HASL.zip) 和[评估报告](docs/VIA_SIZE_COST_REVIEW_20260920.md)。此前 0.8 mm ZIP 均为历史选项，不再作为当前默认。
- 44 个器件、398 段线、65 个过孔、板框、区域定义及填铜几何逐对象保持；仅厚度、表面处理、介质约束和一个绘图备注改变。CAD 介质 0.1/1.295/0.1 mm 仅为凑足名义板厚的示意模型，介质约束关闭；生产 job 不包含这套示意 MaterialStackup，按工厂标准 1.6 mm 四层叠层，不要求阻抗管控。没有承诺 RF/实板性能通过。
- 当前过孔仍为 49 个 0.15/0.30 mm、16 个 0.20/0.45 mm（孔径/铜盘），其中九个 MCU 填孔盖铜孔为 5 个 0.15、4 个 0.20。**当前生产包仍应选择 0.15 mm 孔径档**；未把任何扩大孔径的失败候选写回。
- 免费档原位试算：0.30/0.45 mm 出现 193 错误、2 警告、1 未连接，涉及 40 个过孔，含一对 GPIO20/GPIO21 在四层上的短路；0.30/0.40 mm 除 65 个旧铜环阈值差异外仍有 135 个实际间距错误。0.25 档有 93 错误；0.20 档有 17 错误/7 个直接相关孔。全部是评估副本，不能用于生产。未通过放宽规则宣称通过。
- 最终板厚版本 ERC / DRC 错误、警告、未连接、原理图一致性均 0；独立 QA 仍 37/54，无新增失败。`verify_design.py` 的报告板厚从写死 0.8 改为读取实际 PCB，未改通过条件。13 个制造铜图/阻焊/丝印/轮廓/钻孔文件与之前回读版本除时间和校验摘要外完全一致。
- 当前 PCB SHA-256：`57b9e4af1a0bc16ef15461600ab0bbed13079ff4dcc3899046e04a296230ddb8`。最新证据在 `output/archive/pcb-releases/review-20260920/`，65 孔清单及试验报告在 `output/via-size-audit-20260920/`；九孔填孔盖铜及 USB 两处 0.1944 mm CAM 确认事项保留。原始 PCB 备份为 `tmp/default-16-20260920-003348/original/`。

## 下单成本偏好与无铅喷锡备选包（2026-09-19）

- 用户明确认为沉金额外费用没有必要；沉金是可选的平整度优化，不作为本板硬性条件。已提供 [0.8 mm 无铅喷锡版 ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919_LFHASL.zip)，供下单替换；尚未代用户选项、上传或下单，不声称用户已确认最终报价。
- 此备选包只改 `FABRICATION_NOTES.txt` 和 job 的表面处理字段，所有 Gerber、钻孔及填孔位置图与原版逐字节一致，源 CAD 未改。源 CAD 中历史 ENIG 元数据暂保留，后续导出须按最终选择同步，勿覆盖为强制沉金。
- 维持四层/0.8 mm、九孔树脂填孔盖铜、USB 两处 0.1944 mm CAM 确认项。没有因更换表面处理改板厚、放宽规则或取消填孔。无铅喷锡并非已确认免费，以下单助手更新报价为准；原沉金包保留为历史选项。

## 裸板生产前复核与 JLC 交付（2026-09-19）

- 用户确认仅 PCB 裸板。交付 [JLC ZIP（归档）](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919.zip)、[生产前 review](docs/PREPRODUCTION_REVIEW_20260919.md) 和 [SHA-256 清单](output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919.manifest.json)。14 个制造文件采用 at820_tiga 的 `output/` 结构，额外附工艺说明及九孔填孔盖铜图；没有上传或下单。
- 44 个器件及焊盘位置/网络/参数不变，板框和区域定义不变。7 个过孔及相邻短线微调，最大铜端点移动 0.04 mm；65 孔、398 段线。J2.8=GPIO8、J2.9=GPIO9_BOOT，背面丝印已按实际脚序修正，28 个功能文字增至 1 mm / 0.15 mm 笔宽。原理图与规则未变，GND 区局部间距仍 0.15 mm。
- 当前根目录 PCB 已填铜，ERC 0、DRC 错误/警告/未连接/一致性均 0，专项原理图核对 16/16；原始独立 QA 37/54，17 项已在 review 中逐项解释，不得声称全部 QA 通过。没有增加 DRC 忽略或单项排除。生产 Gerber 已独立回读，95 个孔/槽与源文件匹配。
- **投产前仍需 CAM 确认**：U1.33 九孔树脂填孔并电镀盖铜；USB 两处 NPTH 到邻近 GND 焊盘约 0.1944 mm，保守 0.20 mm 补充检查仍有 4 条报告，保留标准封装交用户/板厂处理。源规则未放宽。
- 当前板框 18 × 28 mm，X=101…119、Y=110…138，4 层/0.8 mm；42 个正面器件、背面 J2/J3。排针实际列距 15.70 mm；天线禁铺区定义 18 × 3.3 mm，板内约 18 × 2.8 mm。射频、晶振、RGB 裕量和热/实际叠层仍待验证，只能按待实测样板看待。
- 本次 PCB SHA-256 为 `49e80da9bb63761bb72459a16cdcd4d7e22c338e6e865a073966d4cdeb440b91`；后续修改必须重新导出 ZIP。job 文件的尺寸已按板框中心线改为 18 × 28，阻抗已验证标志设为 false；这些仅是生产元数据修正。最新 Gerber 图、原始 QA、补充 DFM、逐对象变更记录在 `output/archive/pcb-releases/review-20260919/`。旧 3D 仍是历史图。

## 绘图层备注整理（2026-09-19）

- 已将板下两条过时备注整理为标题及统一工程说明：18 × 28 mm、四层/标称 0.80 mm、当前层叠和安装面、固定线宽、0.15/0.30 与 0.20/0.45 mm 的孔径/铜盘、九个 MCU 填孔盖铜孔及普通孔双面盖油。上方天线文字也同步：禁铺区定义总高 3.30 mm，其中板框内为 2.80 mm，保留 RF/阻抗待实测确认说明。
- 本轮仅修改三个 `User.Drawings` 文字块，其他 PCB 内容保持，未覆铜、未重跑 DRC / QA；下方 DRC 修复结果对应相同电气几何、文字修改前的文件哈希。见[备注记录](output/board-notes-20260919.json)和[预览](output/board-notes-preview.png)。原始备份为 `tmp/board-notes-20260919-180843/original/esp32-c6-pico.kicad_pcb`。

## 当前单面布局 DRC 微调修复（2026-09-19）

- 以用户最新优化的单面布局为输入，**ERC 0，DRC 错误 0 / 警告 0，未连接 0，一致性问题 0**，已重填铜并写回根目录 PCB。仅移动 C23 向右 0.05 mm 至 (116.00, 127.45)、C25 向右 0.10 mm 至 (115.95, 121.30)、D4 向左 0.25 mm 至 (105.9125, 128.10) mm，其余 41 个器件位置不变，安装面/角度/封装/参数保持。
- 保留用户的单面安装：包括 L2、D4、D6 在正面；排针仍在背面。当前网表为 J2.8=GPIO8、J2.9=GPIO9_BOOT，原理图/PCB 一致；不要照旧文档自动恢复相反的脚序或双面器件位置。板框仍为 X=101–119、Y=110–138 mm，所有禁布区及铜区边界保持输入。
- 微移 R19 旁 LED_DATA_5V 过孔 0.325 mm、GPIO23 局部折角 0.05 mm，修正七段电源线宽为 0.20 mm，局部修整器件端短线。新增三颗地岛连接孔、一颗 +3V3 连接孔和两条短连线；删除一颗同层冗余过孔，13 颗普通孔显式双面盖油。最终 65 个过孔。KZL 丝印等比缩小至 90%，RST / BOOT 移至按键两侧，器件库图形保持原样。
- 独立 QA **31/54 → 37/54，无新增失败**，剩余 17 项包含历史几何/安装面/脚序目标及输入已有的网表、符号核对差异，不能称全部验证通过。本轮原理图、规则、检查条件均未更改；没有通过放宽或忽略取得 DRC 通过。见[修复说明](docs/DRC_MICRO_FIX_20260919.md)与[详细记录](output/drc-micro-fix-20260919.json)。输入备份为 `tmp/drc-micro-20260919-164138/original/`。二维预览和坐标已更新，3D 图仍为历史状态。

## 当前板框与 USB 下移 0.50 mm（2026-09-19）

- 按用户要求，在其最新编辑状态上将顶部缩短 0.50 mm、底部扩充 0.50 mm：板框仍为 18 × 28 mm，X=101.00–119.00 mm，**顶边 Y=110.00、底边 Y=138.00 mm**。辅助原点随底边改为 (101.00, 138.00) mm；四个 GND 区域仅将下界从 137.25 延伸到 137.75 mm，保持输入未填铜状态。
- J1 从 (110.00, 134.225) 下移至 **(110.00, 134.725) mm**，含封装焊盘、定位孔和图形整体移动。局部调整直接相连的 27 段线及两处 USB 扇出孔：USB_D+ 孔从 (110.55, 131.75) 微调至 (110.50, 131.90)，VBUS_USB 孔从 (112.30, 131.30) 下移至 (112.30, 131.80) mm；原有 J1 各网络的焊盘连通分组保持。
- 其他 43 个器件、用户已修改的天线/禁布区/图形、其他线路与过孔保持输入。没有替用户翻面或重新摆放器件，没有覆铜、DRC 或独立 QA。剩余布局布线交由用户继续；此前检查报告不代表当前状态。见[本次记录](output/outline-usb-down-05.json)和[预览](output/outline-usb-down-05-front.png)，输入备份为 `tmp/outline-usb-down-05-20260919-152810/original/esp32-c6-pico.kicad_pcb`。

## 用户继续手动布线、全部过孔解锁（2026-09-19）

- 以用户在第一版之后继续修改的根目录 PCB 为准，仅移除 59 个过孔的锁定标记；当前全部 105 个过孔均未锁定，其余 PCB 字节保持输入不变。未覆铜、未补线、未运行 DRC / QA，方便用户继续微操连接。见[解锁记录](output/unlock-vias-20260919.json)，备份为 `tmp/unlock-vias-20260919-105754/esp32-c6-pico.kicad_pcb`。
- 下方第一版的两处未连接、DRC / QA 数字与预览为用户继续编辑之前的记录，不代表当前编辑状态；后续不要恢复旧候选板覆盖用户修改。

## 当前 layout 第一版（2026-09-19）

- 用户授权完成布线、小幅移动器件，并在只剩少于三根难接线时交接。本版已写入根目录 PCB，**仅剩 GPIO2（U1.8 ↔ J2.2）和 GPIO8（已连通的 U1.14/R9.2/J2.9 ↔ 背面 D6.1）两处未连接**。后续保留已有成果，不为这两处整体重布。见[交接说明](docs/LAYOUT_V1_20260919.md)与[定位图](output/layout-v1-pending.png)。
- 44 个器件中仅移动 R14 至 (109.10, 122.30)、C13 至 (111.00, 122.20)、D2 至 (113.65, 121.80) mm；其余位置、全部安装面/角度/参数/封装不变。U1 仍为 (109.00, 118.50) mm，USB 走线及过孔几何不变。当前输入排针实际 X=102.15 / 117.85 mm，15.70 mm 列距，已保留；不要按历史记录擅自改回 15.50 mm。
- 第三层 In2.Cu 优先走排针信号，约占这些网络铜线中心线长度的 55.81%；第二层无非 GND 信号走线。射频/晶振仅正面无过孔。已重填铜并接通地岛，U1.33 实有九个填孔盖铜地孔，普通孔双面盖油；具体位置及严格检查已同步到 QA。
- **ERC 0，DRC 错误 0 / 警告 21，未连接 2，一致性 0；QA 44/54**。十项未通过在交接说明中逐项列出，不能称全部验证通过。板框、禁布区、规则、原理图保持输入；二维预览/坐标已更新，3D 图仍为历史状态。完整记录见 [layout-v1-20260919.json](output/layout-v1-20260919.json)，输入备份为 `tmp/layout-v1-20260919/original/`。

## 当前板框：从天线端缩为 18 × 28 mm（2026-09-13）

- 用户已纠正缩板方向：恢复底边 Y=137.50 mm，上边从 Y=108.50 收至 109.50 mm；X 保持 101.00–119.00 mm。后续不要再次从 USB / 底部排针端缩短。辅助原点恢复 (101.00, 137.50) mm，J2.12 / J3.12 铜环到下板边恢复为 0.825 mm。
- AE1 从 (113.42, 110.00) 下移到 (113.42, 111.00) mm，封装内天线铜箔和焊盘一起移动；ANT_LEFT / ANT_TIP / ANT_RIGHT / ANTENNA_NO_COPPER / ANT_REFERENCE 同步下移 1.00 mm，18 × 3.8 mm 禁布区现为 Y=109.50–113.30 mm。两组板头图形保持现有图案及安装层并下移 1.00 mm，避免被上边裁切。
- 四个 GND 铺铜区域的上下界改为 Y=113.30 / 137.25 mm。其余器件、走线和过孔保持输入状态；不覆铜、不补线、不跑 DRC / QA。新天线禁布区内仍有 4 个旧过孔及残线，留待用户继续重布局清理，不能称净空已验证。见 [修正后的板框记录](output/outline-18x28.json) 与 [预览](output/outline-18x28-front.png)。

## 此前手动布局调整与原理图复核（2026-09-13）

- 用户要求将上轮同一组 18 个器件再沿 +Y 下移 1.00 mm，U1 当前中心为 (109.00, 118.50) mm。已清理 132 段相关旧走线，剩余 564 段和 84 个过孔位置不变；清空旧填铜、保留区域定义，未覆铜、未补线、未跑 PCB DRC / QA。见 [移动记录](output/layout-down-1mm.json)。预览可见 R14 与 U1、R18/C4 与 Y1 有占位重叠，留待用户重布局。
- 两页原理图未修改；新网表 ERC 0，16 项连接核对通过。待复核项包括 V3A 缺少参考图的 100 nF、本地 VDDA1/2 去耦配比、D2 所引用 V1.3 的 0.7 V 低电平门槛与二极管驱动裕量、仅排针 5 V 输入时 RGB 无供电，以及阻容料号和实板参数。详见 [原理图复核](docs/ESP32_C6FH4_SCHEMATIC_REVIEW_20260913.md)。这些是建议/限制，本轮没有改原理图参数。
- 当前 PCB 尚待重新布局布线；此前 PCB DRC / QA、装配坐标和 3D 预览属于历史状态，不能据此声称当前板已验证。

## 此前手动布局调整（2026-09-12）

- 用户要求仅解锁和移动器件，继续自行 layout，不补线、不运行 DRC / QA。本轮解锁全部 7 个锁定过孔，将 U1 与其上方 17 个阻容/电感整体沿 +Y 下移 0.50 mm，U1 中心为 (109.00, 117.50) mm；走线和过孔几何保持输入状态，重新填铜。具体器件和备份见 [调整记录](output/manual-layout-adjustment.json)。
- 当前处于布局编辑中，先前 ERC / DRC / QA、贴装坐标及 PCB / 3D 预览均为移动前记录，不代表当前 PCB 已完成连接或验证。后续以当前根目录 PCB 和用户继续编辑的结果为准。

## 此前 Rev B：ESP32-C6FH4（2026-09-12）

- 2026-09-12 仅替换 U1 为已安装的官方 Espressif 库符号，外围实线按其原始引脚位置重新排版；165 组引脚/网络关系一致，PCB 与第二页文件逐字节未变。项目符号表指向官方插件库，已删除本地自绘 FH4 定义。见 [官方符号核对记录](output/official-fh4-symbol.json)。
- Rev B 正反面 3D 预览已更新。U1 / D2 使用 `libs/preview_models/` 内的标称尺寸示意模型，替代原先不存在的 STEP 引用；铜焊盘和电路不变。模型不作为精确 MCAD 或工艺数据。`output/board-3d-top.png` / `board-3d-bottom.png` 现对应 Rev B，下文关于旧 3D 图的说明仅描述历史时点。
- U1 为 ESP32-C6FH4 / QFN32，内置 4 MB Flash。使用官方 `espressif-kicad-addon:ESP32-C6FH4` 原始符号（图形、引脚位置和定义均未改写，不可恢复自绘 FH4 符号）及 `Pico:QFN32_ESP32_C6FH4`（KiCad 标准 5 × 5 mm / P0.5 mm / EP3.6 mm 铜焊盘，仅 1 脚丝印移至 Fab）。不可恢复 QFN40 或外置 Flash。
- 已删除 U3、R17、R1–R5、C6/C7，以及 C16、L3、C17、R6、C18、D1。射频仅保留芯片侧 C3 = 2.2 pF 对地、L1 = 3.0 nH 串联、天线侧 C2 = 2.4 pF 对地，均为 0201；L2 = 2.0 nH 属于供电滤波，保持背面。C2/C3 之外的 26 个 R/C 均为 0402。当前 44 个器件位，44 个默认装配。
- FH4 不引出 GPIO10/11；J2 从板头 1 脚依次为 GPIO1、GPIO2、GPIO3、GPIO4、GPIO5、GPIO6、GPIO7、GPIO9_BOOT、GPIO8、GPIO14、+3V3、GND。J3 为 GPIO0、GPIO23、GPIO22、GPIO21、GPIO20、GPIO19、GPIO18、U0TXD、U0RXD、GPIO15、+5V、GND。GPIO8 与 RGB 共用，R9 = 3.3 kΩ / R19 = 10 kΩ / R15 = 0 Ω 保持。背面功能丝印按此网表校正。
- PCB 仍为 18 × 29 mm、四层、标称 0.8 mm，排针 2.00 mm 针距和 15.50 mm 列距；所有保留器件中心位置、安装面、板框、天线/晶振禁布区、USB/按键居中及 D2 位号隐藏保持。主控扇出已重接，外置 Flash 区域释放。RF/晶振仅 F.Cu，USB 仍为双面且每线两次换层，In1.Cu 保留 GND。信号固定 0.15 mm，非 GND 电源固定 0.20 mm。
- 普通过孔双面盖油，孔边距两面 SMD 阻焊开窗至少 0.10 mm；仅 U1.33 的九孔位置可填孔盖铜，实际仍为七孔。C11 已补地孔。不可通过放宽线宽、间距、孔距或忽略违规取得通过。
- 当前 ERC 0、DRC 错误 0 / 既有板头丝印警告 1、未连接 0、一致性问题 0；QA 45/54，九项既有失败保留，无新增失败。参考值尚未在本板实测调谐。见 [改造说明](docs/ESP32_C6FH4_MIGRATION.md)、[报告](output/c6fh4-migration.json) 和 `docs/` 中保存的 Seeed 原始 PDF。以下 Rev A 状态和旧 3D 图为历史记录。

## 第一版 PCB 提交快照（2026-09-11）

- 保留用户在居中后继续调整的 PCB：R19 现为 (115.70, 120.40) mm，R15 现为 (115.70, 122.36) mm；相关短线和图形按当前文件保留，USB / 按键仍居中，D2 位号隐藏。重新填铜并更新坐标、二维预览和检查报告。
- 当前 ERC 0、DRC 错误 0 / 丝印警告 1、未连接 0、一致性问题 0，独立 QA 39/53；未放宽规则，未进行实板测试。当前证据见 [第一版提交快照](output/first-pcb-revision.json)。下文居中记录及其前后对比图、旧 3D 图是各自时点的历史记录。

## 最新 PCB 局部微调（2026-09-10）

- 在用户已基本完成的第一版 layout 上居中：J1 向右 1.00 mm 至 X=110.00 mm；SW1 / SW2 各向右 0.50 mm 至 X=107.15 / 112.85 mm，两键间距和 Y=125.10 mm 不变；RST / BOOT 丝印随按键移动。D2 仅隐藏位号丝印，封装轮廓和极性标记保留。
- 为避让 USB 定位孔及按键庭院，D4 另向右 0.20 mm、向下 0.10 mm，R15 向右 0.50 mm；只修整局部短线和既有过孔。其余 54 个器件的位置、所有器件的网络/参数/封装/安装面、89 个过孔总数、板框、射频、晶振与禁布区保持输入状态；本轮未修改原理图。后续不要用历史生成脚本覆盖用户 layout。
- 重新填铜后，ERC 0、DRC 错误 0、未连接 0、原理图一致性 0；保留输入板头 AE1 与图形的同一项丝印重叠警告。独立 QA 39/53，与本轮输入基线相同，无新增失败项，不能称全部通过。新网表、检查报告、贴装坐标和二维预览已更新；旧 3D 图属于历史记录。见 [居中记录](output/usb-buttons-centered.json) 和 [前后对比](output/usb-buttons-centered-comparison.png)。下文先前状态保留为历史参考。

## 最新原理图状态（2026-09-10，仅原理图）

- RGB 控制已切回 GPIO8（U1.14，与 J2.7 共用），D6 阴极接 GPIO8；GPIO21 / U1.34 已标记不连接。R9 上拉在原理图中移到 D6 阴极侧，接 +3V3；R19 在阳极侧接 VBUS_USB。用户已确认以官方 DevKitC-1 v1.4 为准，当前 R9 = 3.3 kΩ 上拉到 3.3 V、R19 = 10 kΩ 上拉到 5 V、R15 = 0 Ω 串联接入 DIN；两颗上拉均保留。BOM、设计清单、阻容清单和检查条件已同步。
- 此次只编辑原理图及派生记录，PCB 由用户自行 layout；下面的 GPIO21 布局说明和 DRC / QA 数字属于此前 PCB 状态。新网表 ERC 0、主控外围实线检查通过，PCB 尚未同步，未重跑 DRC / QA。见 [GPIO8 原理图记录](output/rgb-gpio8-schematic.json)。
- 当前第二页原理图的 J3 从 1 到 12 为 GPIO1、GPIO0、GPIO23、GPIO22、GPIO20、GPIO19、GPIO18、U0TXD、U0RXD、GPIO15、+5V、GND；这是本轮输入已有的脚序，已同步设计清单。D2 输入原理图已选标准 `LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm`，设计清单与 BOM 已同步；本轮未更改 D2 封装。

## 工程入口

- [下单目录](output/production/)只保留最新裸板 ZIP 和对应校验清单。发布新版时，将旧包、旧清单及历史制板资料移入[制板归档](output/archive/pcb-releases/)。
- 根目录的 `esp32-c6-pico.kicad_pro`、`.kicad_pcb`、`.kicad_sch`、`power-io.kicad_sch` 和 `.kicad_dru` 是可编辑工程；`output/` 是导出结果。
- 按任务需要阅读 [README.md](README.md)、[FABRICATION.md](FABRICATION.md) 和 [tools/README.md](tools/README.md)。历史生成、布线脚本不能无损重建当前 PCB，使用前先检查内容，不直接覆盖最终工程。

## Rev A 布局记录（历史）

后续用户明确调整设计时，同步更新相关工程、说明及检查条件。

- 板框为 18.0 × 29.0 mm，四层、标称 0.8 mm；L2 保留 GND 参考，遵守现有天线和射频禁布区。
- 陶瓷天线横放在板头右侧，馈电焊盘与 R6 对齐，Codex 图标位于左侧；AE1 的开路端铜箔不能接地。18.0 × 3.8 mm 净空是样板设计选择，性能尚未实测。
- 正面 `LOGO_CODEX`、背面 `LOGO_KZL` 是可编辑丝印图形组；源图和参数在 [docs/logo/](docs/logo/)。背面图形按背面视角显示，保持铜层禁布区；不要恢复已替换的 `2.4 GHz` / `NO COPPER` 丝印。
- 晶振及负载电容位于主控右侧；XTAL_P 串联器件按模组原理图采用 R18 = 0 Ω、0402 电阻（原 L4，对应官方模组 R4）。射频、晶振信号保持正面且不使用过孔，保留晶振下方的接地参考和禁布区。
- Flash、USB TVS、排针在背面，两颗按键在正面。Flash U3 使用 W25Q32JVSNIQ、150 mil SOIC-8（3.9 × 4.9 mm 本体，无中心焊盘）；USB 防反灌 D5 使用 at820_tiga 同款 BAT760-7 / SOD-323。排针针距 2.00 mm、列中心距 15.50 mm，1 脚朝天线；在此前两侧各内移 0.30 mm 的基础上，J2 又向右移动 2.00 mm，左板边同步收至 X=101.00 mm；J2 / J3 中心 X=102.25 / 117.75 mm，焊盘铜外缘距侧边仍各 0.575 mm。翻面时保持编号与网络顺序，功能丝印在背面。
- 最新排针顺序（板头为 1 脚）：J2 为 GPIO2、GPIO3、GPIO4、GPIO5、GPIO6、GPIO7、GPIO8、GPIO9_BOOT、GPIO10、GPIO11、+3V3、GND；J3 为 GPIO1、GPIO0、GPIO15、U0TXD、U0RXD、GPIO18、GPIO19、GPIO20、GPIO22、GPIO23、+5V、GND。GPIO5 的 U1.11 → J2.4 已完成，不再预留手动连接。当前 ERC 0、原理图一致性 0；工程仍处在右排针重新布线的过程中，DRC 5 项违规、9 项未连接、QA 45/53，与 RGB 改动前的同一工程基线（DRC 5、未连接 9、QA 44/52）逐项一致。引脚历史见 [引脚同步记录](output/pin-layout-sync.json)，USB 验证见 [USB 同步记录](output/usb-layout-sync.json)。C8、R8 保持背面的现有避让位置；C28 已随 USB 电路简化删除。
- USB 输入已删除 F1 保险丝，不设置替代磁珠；VBUS_USB 直接接 D5 阳极，保留 D5 防反灌。
- 射频供电滤波电感 L2（2 nH、0402）位于 B.Cu，中心 (111.55, 112.65) mm；+3V3 在背面接入，V3A 经 (110.50, 112.80) mm 的双面盖油过孔回正面。C11、C19、C20 保持正面，保留芯片侧去耦；不要恢复左排针旁的旧 L2 占位。
- USB 已删除 R12、R13、C27、C28，U1.18 / U1.19 直接连接 USB_D− / USB_D+；保留 CC 下拉和 D4 TVS，不恢复旧 USB_MCU_D± 网络。当前 59 个器件位、55 个默认装配，验证见 [USB 同步记录](output/usb-layout-sync.json) 与 [RGB 二极管驱动记录](output/rgb-diode-drive.json)。USB 走线尽量短、平行、自然等长，不为数值等长添加蛇形。整理器件时兼顾对齐、焊接空间与短连线。
- RGB 驱动按官方 ESP32-C6-DevKitC-1 v1.4 结构：GPIO21 → D6（1N4148WS / SOD-323，阴极朝 MCU）→ 数据节点，R19 = 10 kΩ 上拉到 VBUS_USB，再经 R15 = 330 Ω 接 D2.DIN。SN74LV1T125（U4）、其去耦 C26 和 GPIO21 下拉 R16 已删除，不要恢复；D6 在背面原 U4 位置，R19、R15 在 D2 右侧的正面空位，R15 需避开 (115.78, 122.8) mm 的接地过孔，R19 不占用背面排针功能丝印区。
- 射频匹配 R/C（C2、C3、C16、C17、C18、R6）保持英制 0201；其余全部 34 个电阻、电容统一英制 0402（公制 1005），包括 C8、C19、C20、C22、C23 和 R18、R17、R1–R5、R19。保持容量、阻值、网络和 DNP 状态；大容量电源电容最低 10V，核对实际偏压下的有效容量，维护 [POWER_PASSIVES.md](POWER_PASSIVES.md) 与 BOM。电感和其他器件不随该阻容约定替换。
- 原理图 U1 外围在主页面通过实线直接连接：供电去耦、EN/BOOT、晶振、Flash、USB 直连引出、UART、RGB 驱动。电源输入、USB 接口及排针留在第二页；标签辅助标注和跨页连接，不代替本地外围的实线。
- 信号走线（含 USB、射频和晶振）一律 0.15 mm，非 GND 电源走线一律 0.20 mm；GND 保留原有线宽。维护网络类及 `.kicad_dru` 中的固定线宽规则，扇出处也不得缩颈。
- 普通过孔孔边到两面 SMD 阻焊开窗至少 0.10 mm，包括同网络及 DNP 焊盘；普通孔双面盖油。当前 U1 的九个散热孔位于连续绿油内，孔与钢网及阻焊开窗按本文件顶部的国内四层工艺核对。

## 验证与交付

- 原理图修改后重新导出 `output/netlist.xml` 并运行 ERC。PCB 修改后先重新填铜，再运行 DRC 和独立 QA；不得通过放宽规则或忽略违规来获得通过结果。
- 以下命令在仓库根目录执行；QA 依赖与当前工程一致的网表、ERC 和 DRC 报告：

```sh
flatpak run --command=kicad-cli org.kicad.KiCad pcb drc --schematic-parity --format json --exit-code-violations -o output/drc-final.json esp32-c6-pico.kicad_pcb
flatpak run --command=python3 org.kicad.KiCad tools/verify_design.py
```

- 按修改范围更新预览、装配坐标、BOM 和相关说明；历史对比图保留为历史记录。临时文件、备份和实验日志放在已忽略的 `tmp/` 中。
- 交付说明改动、验证结果和文件路径。硬件实验保留原始命令与输出，重试另存日志；未进行的实板、射频或工艺验证不得声称已通过。
- 仅修改文档时检查内容、链接与格式，无需重跑电路检查。

## 其他

- **禁止全量文本 Diff**：绝对不要直接执行未受限的 `git diff` 或读取整个 `.kicad_sch`/`.kicad_pcb` 文件的变更，这会迅速耗尽 Token 与上下文窗口。
- **变更检查策略**：
  1. 先使用 `git status` 或 `git diff --stat` 确认修改涉及的文件列表。
  2. 变更对比可使用导出图或视觉 Diff 工具。确认最终效果时须执行上方的截图验收规则。
  3. 若必须查看文本，必须严格使用 `git diff -L <regex>` 锁定特定元件或网络块，禁止通篇输出。

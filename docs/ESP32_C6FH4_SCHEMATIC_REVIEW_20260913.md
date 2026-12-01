# ESP32-C6FH4 原理图复核 · 2026-09-13

当前两页原理图共 44 个器件、165 组引脚/网络关系。重新导出网表后，16 项连接核对通过，KiCad ERC 为 0。没有发现 FH4 管脚分配、USB 极性、EN/BOOT、UART 或二极管方向接错；仍有以下去耦差异、逻辑电平裕量和供电功能限制，不能仅凭 ERC 通过就认定设计已验证。本轮未修改原理图及器件参数。

记录：[逐引脚与外围核对](../output/schematic-review-20260913.json)、[网表](../output/netlist.xml)、[ERC](../output/erc.json)。ERC 沿用工程既有检查配置，未放宽或新增忽略项。

## 优先复核的部分

| 位号 / 网络 | 当前设计 | 判断与建议 |
| --- | --- | --- |
| L2 后的 V3A：C11、C19、C20 | 1 µF + 10 µF + 10 µF，没有本地 100 nF | 官方 QFN32 和 Seeed 都在滤波电感后放置 100 nF。建议评估将 C11 改为 **100 nF**，保留储能电容，并贴近 U1.2/3。属于参考去耦差异，尚无实测证据证明当前组合会失效。 |
| VDDA1 / VDDA2：C14、C15 | 两颗均为 100 nF | 两份参考图均采用本地 **1 µF + 10 nF**。建议评估 C14 = 1 µF、C15 = 10 nF，并靠近 U1.29/32。主电源上远处的 C9 不能单凭网络相同就视为等效本地去耦。 |

上述两项依据是[乐鑫 QFN32 原始参考图](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/_images/esp32c6-sche-core-qfn32.png)及本地 [Seeed XIAO 原理图](XIAO-ESP32-C6_v1.0_SCH_PDF_24028.pdf)的 MCU 页（PDF 第 5 页，图框标 4/5）。Seeed 对应滤波后 C16 = 100 nF、模拟电源 C5 = 1 µF / C12 = 10 nF。本次只提出换值建议，没有改料或加器件。

**D2 的低电平裕量需要确认。** 原理图引用的 WS2812B-2020 V1.3 数据手册在 VDD = 5 V 条件下规定 VIH 最低 2.7 V、VIL 最高 0.7 V。现有 D6 阴极接 GPIO8、阳极接 DIN 数据节点，因此拉低时 DIN 电压约为 `GPIO VOL + D6 VF`，不是 GPIO 的 VOL 本身。以 VF = 0.60 V、VOL = 0.10 V 作示例，就已经达到 0.70 V 上限；这只是裕量示例，不是测量值。[D2 数据手册，第 3 页](https://cdn-shop.adafruit.com/product-files/4684/4684_WS2812B-2020_V1.3_EN.pdf)

[1N4148WS 官方规格](https://www.diodes.com/part/view/1N4148WS)列出 1 mA 下 VF 最大 0.715 V；本电路的二极管电流由 R19 = 10 kΩ 限制，约为数百 µA，不能把该 1 mA 数字直接当成本电路实测压降，但现有资料不足以保证全温度、批次和供电范围内的 DIN 低电平裕量。[DevKitC-1 v1.4](esp32-c6-devkitc-1-schematics_v1.4.pdf)确实采用相同二极管方向及 10 kΩ / 0 Ω 结构，但其图中 LED 的型号标注和管脚定义与本板 2020 器件不同。应先固定实际采购版本，再核对低电平及数据边沿；本轮保留用户确认的驱动电路。此前按通用 `0.3 × VDD` 估计低电平门槛的历史说明，不适用于当前引用的 V1.3 数据手册。

**仅从排针供电时，RGB 不工作。** 当前 J3.11 接保护后的 `+5V`，能供给 U2；D5 阻止该电源回流到 `VBUS_USB`，而 D2.4、C25.1 和 R19.1 均接 `VBUS_USB`。因此在 USB VBUS 不存在、仅 J3.11 输入 5 V 的情况下，MCU 可供电而 RGB 没有设计上的供电路径。这是从当前网表推导出的功能限制。若要求此模式下 RGB 也工作，可评估把 D2/C25/R19 的供电统一改到保护后的 `+5V`，并重新核对压降及 LED 工作电压；本次未修改。

## 选料及实板验证待完成

- C8/C19/C20/C22 的 10 µF、C23 的 22 µF 均为 0402，BOM 中 MPN 仍是容量占位；L2 的 MPN 也仅为 `2.0nH`。需落实完整料号、直流偏压下有效容量、额定电流及 DCR。详见 [POWER_PASSIVES.md](../POWER_PASSIVES.md)。
- U2 AP2112 的额定输出是 600 mA，但不能据此把排针额外可用电流标成 600 mA。需扣除 MCU 负载并核对散热；例如外部 5 V 输入、3.3 V 输出且总负载为 300 mA 时，LDO 耗散约为 **0.51 W**，这是计算示例。稳定性还依赖实际电容。[AP2112 官方资料](https://www.diodes.com/datasheet/download/AP2112.pdf)
- C3 = 2.2 pF / L1 = 3.0 nH / C2 = 2.4 pF 保留用户指定的 Seeed 天线支路初值。本板天线与布局不同，三件网络不能因此视为已经匹配；乐鑫也明确要求按实际板调谐。[RF 调谐说明](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/schematic-checklist.html#rf-tuning)
- Y1 的 BOM 为 40 MHz、CL = 8 pF；C4/C5 各 12 pF 的串联等效是 6 pF，另需约 2 pF 寄生才能达到 8 pF。R18 = 0 Ω 与用户选择的 Seeed / 模组方案一致；裸芯片指南另给出 24 nH 初始方案。本轮保留已有选择，频偏和启动需在最终布局样板上验证。[晶振设计说明](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/schematic-checklist.html#schematic-checklist-external-crystal-source)

## 已核对的连接

| 检查对象 | 当前结果 |
| --- | --- |
| U1 官方符号 | `espressif-kicad-addon:ESP32-C6FH4`，缓存与官方参考完整定义一致；33 个引脚的网络逐项对应。 |
| Flash | FH4 封装内 Flash；旧 U3、相关串阻和 SPI 电源/信号网络已移除。 |
| EN / BOOT | R7 = 10 kΩ、C21 = 1 µF；GPIO9 有 R8 = 10 kΩ 上拉及 SW2 下拉，GPIO8 有 R9 = 3.3 kΩ 上拉。外接 GPIO8/9 电路需避免破坏下载启动电平。 |
| USB | U1.16 为 D−，U1.17 为 D+；USB-C 正反插对应脚并联正确，CC1/CC2 各独立 5.1 kΩ 下拉，D4 两路 TVS 与电源/地连接正确。 |
| UART | U1.21 经 R14 = 499 Ω 接 J3.8；U1.22 接 J3.9。 |
| LDO / 防反灌 | D5 阳极接 VBUS_USB、阴极接 +5V；U2 VIN/EN 接 +5V，OUT 接 +3V3，GND 对应。 |
| 晶振 | XTAL_P 经 R18 接 Y1.1，XTAL_N 接 Y1.3；Y1.2/4 接地，负载电容分别接两端。 |
| 排针和未用脚 | 两列 24 个脚序与当前 FH4 网表一致。NC 仅 AE1.2、D2.DOUT、USB SBU1/2、U2.NC。 |
| 实线与 ERC | 主页面外围实线检查通过；ERC 0。 |

## 本次 PCB 操作范围

上一轮同一组 18 个器件再沿 +Y 平移 **1.00 mm**，U1 从 (109.00, 117.50) 到 **(109.00, 118.50) mm**。清理 132 段接在移动器件旧焊盘上的走线及其连续支路，在过孔、分支或未移动器件处停止；其余 564 段走线和 84 个过孔的位置保持。清空旧填铜、保留区域定义，未重新覆铜、未运行 PCB DRC / QA，也未重新布线。

预览可见 U1 下缘与 R14、晶振上缘与 R18/C4 的占位重叠，需在用户下一步重新布局时移开；这是视觉观察，不是 DRC 结果。此次只移动用户指定的器件组，保留其他器件位置。

详见[移动与删线记录](../output/layout-down-1mm.json)及[当前正面布局预览](../output/layout-down-1mm-front.png)。旧 PCB 检查报告、装配坐标与 3D 图不代表此次未完成布局的状态。两页原理图文件均逐字节保持本次输入状态。

# ESP32-C6FH4 Pico Rev B 原理图与 PCB 复核

本页记录同日较早的右置天线版。后续已采用左置天线、推挽 RGB、模拟电源去耦修订和 USB 焊盘倒角。文内通用输出路径随当前工程更新，原版数据保存在其独立制板校验清单中。[后续处理结果](PREFLIGHT_ANTENNA_LEFT_20261124.md) · [调整前后截图](../output/antenna-left-comparison.png)

2026-11-24。复核对象是根目录两页原理图和 18 × 28 mm 四层 PCB。两页 ERC、整板 DRC、未连接和原理图一致性均为 0。按新网表独立核对 44 个器件、165 组引脚与网络关系，16 项原理图专项检查通过。新 Gerber 已回读，下面的实测事项仍会影响样板性能。[正反面最终截图](../output/silkscreen-front-back.png) · [制板 ZIP（归档）](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_silk_review.zip) · [源文件、Gerber 与逐项校验](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_silk_review.manifest.json)

## 优先复核结果

| 部位 | 从本版工程确认的情况 | 样板或 CAM 确认 |
| --- | --- | --- |
| 2.4 GHz 天线馈线 | U1.1 → L1.1 和 L1.2 → AE1.1 的顶层铜线各长 1.3102、1.9800 mm。前段中心线下方连续覆地。后段进入天线净空，约 1.85 mm 的中心线下方无第二层地平面。 | 保留陶瓷天线净空。用实板的叠层和天线环境验证匹配，测 S11 并核对辐射性能。固定线宽 0.15 mm、标准四层叠层和 3.2902 mm 的几何长度均不足以证明全段 50 Ω。[乐鑫 PCB 布局指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html) |
| 模拟电源与去耦 | L2 后的 V3A 为 C11 1 µF、C19/C20 各 10 µF。U1.29/32 旁 C14/C15 均为 100 nF。乐鑫 QFN32 参考图在滤波后设 100 nF，在另一组模拟电源旁设 1 µF 和 10 nF。 | 保留现有料值。首板测 Wi-Fi 发射时的 3V3、V3A 压降和纹波，再决定是否调整 C11、C14、C15。C22、C23 需按实际料号核对直流偏压下的有效容量。[乐鑫 QFN32 参考原理图](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/_images/esp32c6-sche-core-qfn32.png) |
| USB-C 与定位孔 | 正反插 D+/D− 均接到正确的 MCU 和 D4 管脚，两线全程走正面，无换层。两个插向的 D+/D− 路径长度差分别为 2.971 和 0.558 mm。两个定位孔边至四层铺铜已增到至少 0.222 mm。 | 标准 J1 封装中，两处孔边至相邻 GND 焊盘仍为 0.1944 mm，请板厂 CAM 确认。90 Ω 差分阻抗需结合生产叠层验证，样板应试两种插向枚举和下载。[乐鑫 USB 布局指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html#usb) |
| RGB 与供电方式 | GPIO8 经 D6 控制 D2，R9 为 3.3 kΩ、R19 为 10 kΩ、R15 为 0 Ω。D2 和 R19 取电于 USB VBUS。若仅给 J3.11 接入 5 V，D5 将其与 VBUS 隔离，RGB 无供电。图纸将两路电源排针标为输出。 | D2 所引用 V1.3 规格在 5 V 条件下给出 DIN 低电平最大 0.7 V。用实际采购批次测 DIN 低电平和边沿，特别是 GPIO 低电平叠加 D6 正向压降的裕量。[Worldsemi 器件规格第 3 页](https://cdn-shop.adafruit.com/product-files/4684/4684_WS2812B-2020_V1.3_EN.pdf) · [乐鑫 DevKitC-1 版本说明](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html) |

## 原理图与 PCB 对照

- 主控采用 ESP32-C6FH4 / QFN32，核对全部 33 个焊盘与官方符号的引脚、图形。EN 的 10 kΩ / 1 µF、BOOT 和 GPIO8 上拉、UART TX 的 499 Ω，以及两个按键的接点均与网表一致。24 个排针按实际网络逐脚检查，包括 J2.8 为 GPIO8、J2.9 为 GPIO9_BOOT。[主控页](../output/schematic/esp32-c6-pico.png) · [电源与接口页](<../output/schematic/esp32-c6-pico-Power, USB and interfaces.png>) · [ERC](../output/erc.json)
- USB-C 的 CC1、CC2 各有独立 5.1 kΩ 下拉。D4 两路保护分别接 D+ 和 D−，D3 接 VBUS，D5 从 USB 向稳压器输入供电，U2 为 AP2112K-3.3。稳压器的温升和 0402 大容量电容的有效容量应在实际负载下复核。[网表](../output/netlist.xml) · [器件清单](../output/bom.csv)
- 40 MHz 晶振及两颗 12 pF 电容在正面，晶振线无过孔。时钟焊盘距晶振本体 3.013 mm，晶振与负载电容的四个地焊盘到最近地孔均在 0.825 mm 以内。晶振本体下方第二层覆地完整，天线与晶振本体间距为 3.65 mm。按最多 0.005 mm 步长沿现有顶层中心线采样，USB 和晶振各线段均有第二层地铜覆盖。此项是版图几何检查。[第二层地平面](../output/pcb-in1.png) · [第三层](../output/pcb-in2.png) · [乐鑫晶振布局指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html#crystal)

## 本次布局与丝印

| 地焊盘 | 原板最近地孔 | 本版最近地孔 |
| --- | ---: | ---: |
| C8.2，芯片侧 3V3 储能 | 3.64 mm | 0.51 mm |
| C23.2，稳压器输出 | 3.88 mm | 1.03 mm |
| D3.1，USB 电源保护 | 2.24 mm | 0.53 mm |
| R11.2，USB-C 下拉 | 2.83 mm | 0.59 mm |

上述为焊盘与过孔的中心距。新增三个 0.15/0.30 mm 双面盖油地孔，手工接回正面铜线并核对与第二层地的连接，D3 与 R11 共用一孔。为给 BOOT 丝印留出笔画间距，R19 上移 0.08 mm、C23 下移 0.08 mm，其余 42 个器件保持原位。板上共 387 段走线、70 个过孔。U1 散热焊盘内的九孔须树脂填孔并盖铜，其余 61 个过孔双面盖油。[局部铜层截图](../output/review-copper-20261124.png) · [贴装坐标](../output/placement.csv) · [九孔坐标](../output/via-in-pad.csv)

两排 24 个标号标称字高从 0.90 缩至 0.85 mm，每一行的笔画中心仍对齐焊盘，行间最小净距从 0.929 增至 0.980 mm。正面八个阻容位号、背面 28 个位号均保留。正面 C24 使用附属于封装的可编辑“Solder legend”字段单独设置字距。BOOT 的原笔宽 0.13 mm，本版将其稍收窄、移回按键旁并把笔宽统一为 0.15 mm。所有 67 处可见文字均已比对 Gerber，共核对 1,893 段原生笔画。成图最小字高约 1.00 mm，笔宽 0.15 mm，字内相邻字符最小笔画净距 0.152 mm。图标和封装图形另按其原始笔画出图。[焊接定位图](../output/hand-solder-rc-map.png) · [嘉立创常规丝印说明](https://jlcpcb.com/help/article/instructions-for-ordering)

## 验证边界

- KiCad 10.0.4 重填铜后，原生 ERC、DRC 错误和警告、未连接及原理图一致性问题均为 0。独立 QA 同一套 58 项检查从 42 项通过升至 43 项。新增的实际字高、笔宽、字距检查通过。原理图、工程文件和电气规则的 SHA-256 与本轮输入相同。[DRC](../output/drc-final.json) · [独立 QA](../output/qa.json)
- 剩余 15 项中，两项是天线空脚的自动网名后缀和符号缓存文本比较。官方符号的管脚与图形已单独核对。八项涉及旧版的排针/RGB 管脚、USB TVS 安装面、排针间距及板边距、USB 换层数、标志所在面和 L2 安装面。其余五项是天线净空高度、板头标志距板边、天线与晶振间距、晶振与 MCU 的旧坐标对齐条件，以及晶振禁布区的旧坐标。实物相关的两处尺寸为奥特曼图形距顶边 0.120 mm、天线与晶振间距 3.65 mm。[逐项结果](../output/qa.json)
- Gerber 与 Excellon 回读核对了四层各 70 个过孔铜盘，以及全部 100 个孔槽。按两版各自保存的填铜进行 0.20 mm 补充孔距检查，原板报告 12 条，本版剩 4 条，分别对应 J1 两个定位孔旁同位置的 A/B 接点。投产前请同时确认这两处间距和 U1 九孔填孔盖铜。[制板校验清单](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_silk_review.manifest.json)

# ESP32-C6 Pico Rev B 左置天线与投板复核

本页记录左置天线与推挽 RGB 的电气复核。同日后续简化了两面丝印，背面板名移至顶部，阻容定位改看独立焊接图。新版的铜层、阻焊、锡膏、板框和钻孔均与本页复核的制板文件逐字节一致。[归档制板包](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_back_title_top.zip) · [丝印简化前后](../output/silkscreen-back-comparison.png) · [板名位置对比](../output/silkscreen-title-comparison.png)

2026-11-24。可编辑工程和制板包均采用 18 × 28 mm、四层、1.6 mm、有铅喷锡。KiCad 10.0.4 的两页 ERC、全板 DRC、未连接与原理图一致性问题均为 0。独立的 0.20 mm 孔距和 0.15 mm 焊盘间距补充检查也为 0。[工程入口](../esp32-c6-pico.kicad_pro) · [裸板 ZIP（归档）](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_antenna_left.zip) · [源文件及 CAM 校验清单](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_antenna_left.manifest.json)

## 板头布局

| 正面几何 | 调整前 | 最终工程 |
| --- | ---: | ---: |
| AE1 中心 X / Y | 111.805 / 111.450 mm | 107.950 / 111.270 mm |
| 天线角度 | +90° | −90° |
| 天线与晶振本体最近边缘 | 3.650 mm | **5.263 mm** |
| U1.1 → L1.1 → AE1.1 主线铜长 | 3.290 mm | **4.453 mm** |
| 天线端焊盘外、中心线下方无第二层地的铜线 | 0.850 mm | **0.667 mm** |

AE1 整体转了 180°，开路端铜片朝左、馈电焊盘朝右。两组图案移到右侧，按正面视角从左至右为 Codex、奥特曼。两组实际图形外框之间留出 0.547 mm，奥特曼到当时 C4 文字笔画的最近净距为 0.268 mm。两组的图形、比例和朝向都已逐对象核对。[同视角前后截图](../output/antenna-left-comparison.png) · [简化丝印之前的正反面截图](../output/silkscreen-front-back-antenna-left-20261124.png)

晶振和主控保留原位。天线远端铜片从中心向左伸出 6.65 mm，馈电焊盘向板顶伸出 1.00 mm。按现有板框及 0.25 mm 铜到板边规则，这个朝向下的本体间距理论上限约为 5.31 mm。工程仍保留 8.5 mm 的历史 QA 目标。射频仅在正面手工接线，芯片侧至匹配电感的 1.310 mm 保有第二层参考地。第二层地铜延伸到板头禁铺区边界。另有约 1.000 mm 的中心线在馈电焊盘内部。[正面铜图](../output/pcb-front.png) · [第二层地平面](../output/pcb-in1.png)

## 射频及 USB 叠层

本版按嘉立创标准 **JLC04161H-2116** 指定叠层。外层至相邻内层的压合介质为 0.1164 mm，Dk 取 4.16。外层铜 0.035 mm、内层铜 0.0152 mm、芯板介质 1.265 mm。USB 主干的平行区手工调为 0.15 mm 线宽和 0.15 mm 边到边间距，D+、D− 均无换层。两种插向的芯片至连接器路径长度差为 2.973 mm 和 0.556 mm。[嘉立创叠层表](https://jlcpcb.com/impedance) · [乐鑫 RF / USB 布局要求](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html)

按厂商阻焊参数、矩形导体和 0.15 mm 同层地间隙建二维静电截面模型。对实际介质和真空截面分别求电容，USB 用奇模激励。网格步长从 0.006 减至 0.0018 mm，均匀有参考地截面最终得到 RF **51.32 Ω**、USB 差分 **89.91 Ω**。这两个数适用于均匀段，焊盘、天线引入段和 USB-C 触点分叉需要实物验证。厂商公开的“无叠层要求”7628 截面在本 RF 线宽下估算约 61 Ω。订单应选择上面的 2116，阻抗服务费用及实际压合参数由板厂确认。[模型输入与收敛结果](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_antenna_left.manifest.json)

## USB-C 孔距

USB4105 的两个 Ø0.65 mm 定位孔、两孔中心距 5.78 mm、所有触点中心和四个外壳槽均保留。项目封装在两处接地焊盘朝定位孔的角各切去 0.24 mm 的等腰直角三角形，焊盘外包尺寸仍为 0.60 × 1.15 mm。两处各有重合的 A/B 触点编号，铜、阻焊和锡膏一并随形状出图。Gerber 回读得到两处孔边到焊盘均为 **0.2340 mm**，四层孔边到铺铜至少 **0.2223 mm**。工程最小孔边到铜间距从 0.18 提高至 0.20 mm。[Gerber 前后对照](../output/usb-peg-ground-review.png) · [项目封装](../libs/Pico.pretty/USB_C_GCT_USB4105_GroundCorner.kicad_mod) · [GCT 原厂图纸](https://gct.co/files/drawings/usb4105.pdf)

## 模拟电源与 RGB

| 位号 | 采用值与料号 | 用途 |
| --- | --- | --- |
| C11 | 100 nF，GRM155R71C104KA88D | L2 后 V3A 的就近去耦，C19/C20 各保留 10 µF |
| C14、C15 | C14 为 1 µF（GRM155Z71A105KE01D），C15 为 10 nF（GRM155R71E103KA01D） | 对应 FH4 模拟电源 U1.29 / U1.32 |
| C22 | 10 µF / 10 V，GRM155R61A106ME11D | 稳压器输入，5.25 V 偏压下典型约 1.69 µF |
| C23 | 22 µF / 10 V，GRM158R61A226ME15D | 稳压器输出，3.30 V 偏压下典型约 5.49 µF |

上述电容均为 0402。C22、C23 的偏压值来自村田 SimSurfing 的 25 °C、0.1 V RMS 典型曲线，实际批次、温度及无线突发负载还会影响裕量。C23 的厂商料表限定消费/移动用途。[乐鑫 QFN32 参考电路](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/_images/esp32c6-sche-core-qfn32.png) · [村田两颗电容的偏压曲线](https://ds.murata.com/simsurfing/mlcc.html?partnumbers=%5B%22GRM155R61A106ME11%22%2C%22GRM158R61A226ME15%22%5D) · [BOM](../output/bom.csv)

GPIO8 现在驱动 U5 **SN74LV1T34DCKR** 的输入，推挽输出经原 R15 送到原 WS2812B-2020 的 DIN。R9 为 3.3 kΩ，R19 为 10 kΩ，R15 为 0 Ω。U5 有独立的 C26 100 nF 去耦。以 5 V 上拉估算，输出拉低时 R19 电流约 0.5 mA。TI 在 4.5 V、灌电流 4 mA 条件下给出最高 0.20 V 的低电平，灯珠 V1.3 在 5 V 下的 DIN 低电平上限为 0.70 V。原二极管的正向压降已从这条信号路径移除。[主控与 RGB 原理图](../output/schematic/esp32-c6-pico.png) · [TI 缓冲器规格](https://www.ti.com/lit/ds/symlink/sn74lv1t34.pdf) · [Worldsemi 灯珠规格](https://cdn-shop.adafruit.com/product-files/4684/4684_WS2812B-2020_V1.3_EN.pdf)

U5、D2、R19 和 C25 均取电于 D5 后的 +5V。使用 USB 时 J3.11 可作为 5 V 电源输出。拔掉 USB 后可从 J3.11 接入稳压 5 V，MCU 和 RGB 均有供电路径。两种输入择一使用，J2.11 为 3.3 V 输出。[电源与接口原理图](<../output/schematic/esp32-c6-pico-Power, USB and interfaces.png>)

## 验证与下单

- 45 个器件、170 组引脚网络关系，专项原理图核对 18/18，实线连接专项通过。原生 ERC、DRC、未连接、原理图一致性及补充制造检查均为 0。独立 QA 为 49/60。11 项保留差异涉及天线空脚的自动网名、符号缓存比较、旧版器件安装面、旧排针尺寸、USB 换层数、天线净空、8.5 mm 间距目标、晶振及禁布区的旧坐标。[ERC](../output/erc.json) · [DRC](../output/drc-final.json) · [独立 QA](../output/qa.json)
- 74 个过孔均为 0.15 mm 钻孔 / 0.30 mm 铜盘。U1.33 的九孔需树脂填孔、磨平并双面电镀盖铜，其他 65 孔双面盖油。回读了四层铜盘和全部 104 个孔槽。下单时选择相应孔径档，并确认 2116 叠层与九孔填孔盖铜。图纸、校验值和绝对钻孔坐标随包提供。[制板 ZIP（归档）](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20261124_antenna_left.zip) · [九孔清单](../output/via-in-pad.csv)
- 正反面、内层及两页原理图已从最终工程出图并放大查看。24 个排针标号逐脚居中，背面定位图涵盖 29 个阻容。首板上电后需验证无线发射时的供电、两种 USB 插向、两种供电方式下的 RGB，以及最终外壳环境中的天线匹配和辐射表现。Walsin 的测试板采用不同的 18 × 9 mm 净空，本板性能待样板测量。[焊接定位图](../output/hand-solder-rc-map.png) · [Walsin 天线规格](https://media.digikey.com/pdf/Data%20Sheets/Walsin%20Technology%20PDFs/RFANT5220110A0T.pdf)

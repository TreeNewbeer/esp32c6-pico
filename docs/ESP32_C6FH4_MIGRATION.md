# ESP32-C6FH4 改造记录 · Rev B

日期：2026-09-11。输入为 `793966d`（第一版 PCB）；本轮在现有板框和器件布局上更换主控、删除外置 Flash 并精简射频匹配。

## 电路依据

- [Seeed XIAO ESP32-C6 v1.0 原理图（本地原件）](XIAO-ESP32-C6_v1.0_SCH_PDF_24028.pdf)，[原始下载地址](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32C6/XIAO-ESP32-C6_v1.0_SCH_PDF_24028.pdf)。使用 PDF 第 5 页的 ESP32-C6FH4 和板载陶瓷天线支路；文件原样保留，页内标注 Design: CC BY-SA 4.0。
- [Espressif ESP32-C6 系列数据手册](https://documentation.espressif.com/esp32-c6_datasheet_en.html)：核对 FH4 的 4 MB 封装内 Flash、QFN32 引脚、供电与 GPIO 功能。
- 2026-09-12 按用户要求改为 **`espressif-kicad-addon:ESP32-C6FH4` 官方原始符号**，直接使用已安装的官方插件库。缓存定义与官方库及[库参考文件](../libs/Espressif-ESP32-C6FH4-reference.kicad_sym)逐项一致，图形、引脚位置和属性均未改写；仅保留原理图实例的既有 PCB 封装字段。已删除本地自绘 FH4 定义。
- 本次符号替换按官方引脚位置整理了主页面实线，165 组引脚/网络关系与替换前一致，PCB 和第二页原理图逐字节未变。ERC 0、实线检查通过、PCB 一致性 0，既有 DRC 警告及 QA 失败项未变。见[核对记录](../output/official-fh4-symbol.json)和[当前原理图预览](../output/schematic/esp32-c6-pico.png)。

## 主控与 Flash

U1 从 ESP32-C6 / QFN40 改为 **ESP32-C6FH4 / QFN32，内置 4 MB Flash**。两者本体同为 5 × 5 mm，但引脚数量、间距和分配不同；本轮实际替换焊盘并重接扇出，没有复用旧 QFN40 焊盘编号。

新封装为 `Pico:QFN32_ESP32_C6FH4`，铜焊盘、阻焊和锡膏来自 KiCad 标准 `Package_DFN_QFN:QFN-32-1EP_5x5mm_P0.5mm_EP3.6x3.6mm`。将 1 脚丝印标记移至 F.Fab，避免紧邻焊盘的丝印间距问题；实际焊盘几何未修改。后续补齐 3D 时发现 U1 / D2 原 STEP 引用不存在，已改为[项目内标称尺寸示意模型](../libs/preview_models/README.md)。

| 功能 | FH4 引脚 |
| --- | --- |
| ANT | 1 |
| VDDA3P3，经 L2 供电 | 2、3 |
| CHIP_PU / EN | 4 |
| 3.3 V 电源 | 5、20、29、32 |
| RGB / GPIO8 | 14 |
| BOOT / GPIO9 | 15 |
| USB D− / D+ | 16 / 17 |
| GPIO14 / GPIO15 | 18 / 19 |
| UART TX / RX | 21 / 22 |
| GPIO18–GPIO23 | 23–28 |
| XTAL_N / XTAL_P | 30 / 31 |
| 中心 GND 焊盘 | 33 |

删除 U3、R17、R1–R5、C6、C7，以及 `SPI_*`、`VDD_SPI` 的外部连线。C6/C7 原来只服务于外置 Flash / VDD_SPI；FH4 没有外露的 VDD_SPI 引脚。其余电源去耦、EN/BOOT、40 MHz 晶振和 R18 = 0 Ω 保留。

## 三件射频匹配

按**芯片到天线**的方向：

| 本板 | Seeed 板载天线支路 | 数值与连接 |
| --- | --- | --- |
| C3 | C28 | 2.2 pF，RF_CHIP 对地 |
| L1 | L5 | 3.0 nH，RF_CHIP 串联至 ANT_FEED |
| C2 | C27 | 2.4 pF，ANT_FEED 对地 |

三者均为英制 0201。删除 C16、L3、C17、R6、C18，以及未装配的 D1 天线 ESD 预留位。L2 = 2.0 nH 属于射频**供电滤波**，保留原背面位置，不属于这组三件信号匹配网络。

本板继续使用 RFANT5220110A0T 及原有天线铜形和净空，参考图使用 KH5220-A36，二者布局也不同。因此这些数值是参考初值，不能视作本板匹配已经调好；尚未进行 VNA、S11、效率或收发性能测试。

## 排针

FH4 不引出 GPIO10、GPIO11。保持两列各 12 针、2.00 mm 针距和 15.50 mm 列间距，将 J2.9 改为 GPIO8（与 RGB 共用），J2.10 改为 GPIO14。其余排针网络沿用输入文件。背面功能丝印已逐脚按当前网表校正，包括输入板上此前未同步的文字。

| 针号（板头为 1） | J2 | J3 |
| --- | --- | --- |
| 1 | GPIO1 | GPIO0 |
| 2 | GPIO2 | GPIO23 |
| 3 | GPIO3 | GPIO22 |
| 4 | GPIO4 | GPIO21 |
| 5 | GPIO5 | GPIO20 |
| 6 | GPIO6 | GPIO19 |
| 7 | GPIO7 | GPIO18 |
| 8 | GPIO9_BOOT | U0TXD |
| 9 | GPIO8 / RGB | U0RXD |
| 10 | GPIO14 | GPIO15 |
| 11 | +3V3 | +5V |
| 12 | GND | GND |

## PCB 与验证

- 器件位从 **59 减至 44**，现有 44 个器件均默认装配。外置 Flash 及串阻占位已移除；板框保持 **18 × 29 mm、四层、标称 0.8 mm**，本轮没有缩板。
- 所有保留器件中心位置和安装面不变。USB / 按键继续居中，D2 位号丝印保持隐藏；主控的焊盘和局部扇出按新封装更新，保留外围已完成的路由并补接断点。
- RF 和晶振信号仅在 F.Cu，USB 使用两面且每根数据线仍有两次换层；In1.Cu 保持 GND 参考。信号 0.15 mm、非 GND 电源 0.20 mm，以及既有间距/孔距要求均未放宽。
- 为 C11 地铜补充一颗 0.30 / 0.15 mm 接地过孔，重新检查两面的孔到焊盘开窗距离；普通过孔显式双面盖油。
- **ERC 0，DRC 错误 0，未连接 0，原理图一致性问题 0**。保留输入已有的 1 项 AE1 与板头图形丝印重叠警告。
- **独立 QA 45/54**。九个未通过检查来自既有条件：中心散热孔实有 7 个而目标为 9 个（两项检查）、logo 安装面/板边距（两项）、天线与晶振间距、晶振与时钟焊盘间距、晶振禁布区位置、晶振接地孔距离，以及上述丝印警告。没有新增失败项，也没有将这些条件改成通过。
- USB A/B 两组路径的 D+/D− 长度差约 1.038 / 1.057 mm；按铜线中心线及标称板厚统计，不代表阻抗或 USB 实测。

完整结果及哈希见 [改造检查记录](../output/c6fh4-migration.json)、[QA](../output/qa.json) 和 [DRC](../output/drc-final.json)。[背面对比图](../output/c6fh4-back-comparison.png) 显示外置 Flash 区域的释放。当前二维预览、装配图、贴装坐标、BOM、阻容清单及 [正面 3D](../output/board-3d-top.png) / [背面 3D](../output/board-3d-bottom.png) 均已同步。3D 模型仅表示标称外形与位置；Rev A 检查记录保留为历史资料。

本地输入备份、候选板和命令日志位于已忽略的 `tmp/c6fh4-migration/`。历史 QFN40 的生成/重画入口已加防误用检查，不能用其覆盖当前 Rev B 工程。

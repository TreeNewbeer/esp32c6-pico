# ESP32-C6-PICO Rev B 裸板生产前 review

**2026-09-20 后续变更：用户要求采用默认板厚，当前根目录已改为 1.6 mm＋有铅喷锡。** 最新文件为 [1.6 mm JLC ZIP（归档）](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260920_1p6_HASL.zip)，修改与全部过孔的费用档评估见[新报告](VIA_SIZE_COST_REVIEW_20260920.md)。器件、铜图和钻孔几何与本页审查版本相同；当前仍使用 0.15 mm 最小孔径，未应用未通过 DRC 的免费孔径候选。下面的 0.8 mm 参数、源文件哈希和对应 ZIP 为 2026-09-19 历史版本，不能作为当前下单厚度。

审查日期：2026-09-19。范围：当前两页原理图、根目录 PCB、制造数据；按用户要求仅交付 PCB 裸板文件，保留已完成的布局。

下单成本更新：用户指出沉金额外收费无必要，现提供 **0.8 mm 无铅喷锡备选包**。仅 job 的 `Finish` 由 ENIG 改为 HASL，生产说明明确为无铅；源 CAD 中历史 ENIG 元数据未改，所有 Gerber、钻孔、板厚及填孔图与本次审查版本逐字节一致。沉金是可选的平整度优化，不是九孔填孔盖铜工艺的必需配套；填孔盖铜后可以喷锡，[嘉立创工艺说明](https://www.jlc.com/portal/server_guide_15544.html)。无铅喷锡的实际费用以下单报价为准，细间距器件的实物焊接品质尚未验证。

**结论：可以把本次 ZIP 上传 JLC 做工程审核；投产前须确认九个焊盘内孔的填孔盖铜工艺，以及 USB 两处定位孔附近的制造间距。当前适合作为待实测的样板版本，尚不能判定为射频及电气性能已验证的量产版本。** 没有代替用户上传、下单或付款。

## 交付与下单

- [JLC 无铅喷锡版 ZIP（归档）](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919_LFHASL.zip)；[原沉金版存档（归档）](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919.zip)
- [无铅喷锡版下单参数与板厂备注](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919_LFHASL/FABRICATION_NOTES.txt)
- [九孔填孔盖铜位置图](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919/VIPPO_MAP.png)
- [无铅喷锡版源文件及压缩包 SHA-256 清单](../output/archive/pcb-releases/esp32-c6-pico_RevB_JLC_20260919_LFHASL.manifest.json)
- [Gerber 正面预览](../output/archive/pcb-releases/review-20260919/gerber-top.png)、[背面预览](../output/archive/pcb-releases/review-20260919/gerber-bottom.png)、[钻孔预览](../output/archive/pcb-releases/review-20260919/gerber-drills.png)

| 下单项 | 本版要求 |
| --- | --- |
| 类型 | 仅裸板，单板；不含代贴和钢网订单 |
| 板框 | 18.00 × 28.00 mm；以 Edge.Cuts 中心线切割 |
| 层数 / 板厚 | 4 层 / 标称 0.80 mm |
| 层序 | F.Cu → In1.Cu → In2.Cu → B.Cu；In1.Cu 为 GND 参考 |
| 表面 / 阻焊 / 字符 | 无铅喷锡 / 绿油 / 白字；原沉金版保留为可选项 |
| 铜厚 | 外层名义 1 oz，内层名义 0.5 oz；由板厂确认实际可用叠层 |
| 过孔 | 56 个普通孔双面盖油；U1.33 内 9 孔必须树脂填孔、磨平、电镀盖铜 |
| 最小孔 / 焊盘 | 通孔 0.15 / 0.30 mm；另有 0.20 / 0.45 mm 过孔 |
| 生产稿 | 选择生产稿确认；未确认下列 CAM 项目前不放行 |

参考 `D:\Colin\projects\github\at820_tiga\output\output_v2.zip` 的 Protel 文件名、RS-274X/X2、独立金属化/非金属化 Excellon、`output/` 文件夹结构。增加两层内铜后共 **14 个制造文件**：11 个 Gerber、1 个 job、2 个钻孔；ZIP 另附生产说明 TXT 和填孔图 PNG。包含双面 Paste 文件以保持参考格式，底面 Paste 为空，文件存在不代表订购钢网。具体格式符合 [JLC KiCad 导出说明](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-6)。

Gerber 与钻孔均使用绝对坐标、毫米，钻孔长槽保留 G85 格式。Gerber 原点坐标为 X=101…119、Y=−138…−110 mm。job 的板尺寸从 KiCad 包含 0.05 mm 轮廓笔宽的 18.05 × 28.05 改为实际中心线尺寸 18 × 28；`ImpedanceControlled` 改为 false，避免把源工程中的目标设置当作已完成阻抗控制。仅修正交付 job 元数据，未改变铜图、钻孔或源 PCB 的叠层设置；记录在 manifest 中。

## 本次修改范围

44 个器件的中心、角度、安装面、焊盘几何、网络及参数全部保持；原理图、项目规则、板框、图形、禁布区和铺铜定义保持。42 个器件在 F.Cu，J2/J3 两组排针在 B.Cu。

- 7 个现有过孔移动 0.01–0.03 mm，连同局部短线端点避让；共 24 段线的端点改变，最大移动 0.04 mm。没有新增/删除走线或过孔，仍为 398 段线、65 个过孔。
- 修正背面两处排针标注：**J2.8 为 GPIO8，J2.9 为 GPIO9_BOOT**。28 个板级功能文字增至 1 mm、笔宽 0.15 mm；`14`、`3V3` 两处小幅避让。封装内图案和 logo 保持原样。
- 重新填铜；全局及局部铜间距规则未放宽，四个 GND 区域的局部间距仍为 0.15 mm。既有 DRC 忽略类别未增加，未添加单项排除。

逐对象的修改证据见 [change-audit.json](../output/archive/pcb-releases/review-20260919/change-audit.json)。本版 PCB SHA-256：`49e80da9bb63761bb72459a16cdcd4d7e22c338e6e865a073966d4cdeb440b91`。后续编辑源板后需要重新导出，不能继续沿用本包。

## 验证结果

| 项目 | 结果与证据 |
| --- | --- |
| 新网表 / 原理图 ERC | 44 个器件、165 组引脚/网络关系；ERC 0，[报告](../output/archive/pcb-releases/review-20260919/erc.json) |
| 原理图专项复核 | 16/16：完整 FH4 引脚、电源、EN/BOOT、USB、CC、TVS、UART、晶振、RF、RGB、排针、预期 NC 与外围实线；[报告](../output/archive/pcb-releases/review-20260919/schematic-audit.json) |
| 官方符号 | 33 个引脚和图形内容与本地保存的官方参考一致；按元素而非文件排列顺序比较，未重画符号 |
| 当前工程 DRC | 错误 0、警告 0、未连接 0、原理图一致性 0；启用 `--schematic-parity --all-track-errors`，[报告](../output/archive/pcb-releases/review-20260919/drc-final.json) |
| 补充制造审查 | 临时副本孔到异网铜检查增至 0.20 mm、焊盘到焊盘铜间距增至 0.15 mm；仅余 J1 两处物理接口对应的 4 条孔距记录，[报告](../output/archive/pcb-releases/review-20260919/jlc-supplemental.json) |
| Gerber 独立回读 | 11 个 Gerber 可解析、四层顺序正确、单一闭合 18 × 28 mm 轮廓；[回读记录](../output/archive/pcb-releases/review-20260919/cam-validation.json) |
| 钻孔回读 | 89 个圆形 PTH（65 过孔 + 24 排针孔）、4 个 USB 金属化长槽、2 个 NPTH，共 95 处；全部与源几何匹配，坐标差不超过 0.00051 mm |
| 原始独立 QA | **37/54，未宣称全部通过**；原始报告保留，[逐项数据](../output/archive/pcb-releases/review-20260919/qa.json) |

Gerber 正反面、四层铜、阻焊、钻孔已回读并检查关键图形；普通孔没有新增阻焊开窗，U1 顶部散热焊盘保持可焊开窗，底面无 SMD Paste。预览中的散热孔黑点表示钻孔位置，**成品应填平盖铜**。Gerbonara 1.5.0 不直接接受 KiCad 的行内 G85，使用独立 G85 解析，并在内存中转为等价走刀指令交叉核对；生产文件仍是原始 G85。圆角孔径宏的冗余参数提示及 G90 头部位置提示属于解析器提示，已记录，不当作制造通过证据。

原生 DRC 仍沿用输入工程的 5 个忽略类别：缺庭院、线端未居中过孔、调谐几何、符号封装过滤器及封装类型提示。它们不是本次新增排除；本次零违规结论指启用的错误/警告检查，不等同于所有 KiCad 可选类别均启用。

## 需保留给用户 / 板厂的事项

| 优先级 | 发现与依据 | 处理 |
| --- | --- | --- |
| 投产前 CAM 确认 | U1.33 有 9 个焊盘内通孔，4 × 0.20 mm + 5 × 0.15 mm。仅普通盖油不能防止顶面开窗内的焊锡流失。 | 必须按附图确认树脂填孔并电镀盖铜，不能替换为阻焊塞孔；其余普通孔双面盖油。JLC 对指定填孔要求提供位置图，见[官方工艺说明](https://jlcpcb.com/help/article/pcb-via-covering)。 |
| 投产前 CAM 确认 | USB 标准封装两处 0.65 mm 定位孔到相邻 GND 铜焊盘约 **0.1944 mm**。按 0.20 mm 补充孔距检查产生 4 条报告，因 A1/B12、A12/B1 重叠焊盘而对应 2 处位置。 | 保留标准封装；板厂确认是否可按原图加工及公差。公开能力表的 NPTH-to-track 为 0.20 mm，本次把该值保守用于孔到焊盘审查；不是已收到板厂拒绝。若不接受，交用户决定封装修订，勿擅改孔位。见[JLC 能力表](https://jlcpcb.com/capabilities/pcb-capabilities)。 |
| RF 样板实测 | Walsin RFANT5220110A0T 参考板采用 18 × 9 mm 空区、30 × 18 mm 地区和 0.8 mm 板；当前横放结构及 18 × 28 mm 小板明显不同。禁铺铜矩形为 18 × 3.3 mm，其中板内约 18 × 2.8 mm，地铜从 Y=113.3 起。 | 不能引用天线数据表增益/驻波作为本板结果。C3=2.2 pF、L1=3 nH、C2=2.4 pF 是起始匹配值；需要实际叠层、外壳条件下 VNA/辐射测试和调谐。原始[天线数据表，第 4 页](C127611_CAA3DCCF3A021118096CAD99FC50242A.pdf)。 |
| RF / 阻抗 | PCB 标称介质厚度尚未与 JLC 实际 0.8 mm 叠层匹配，固定 0.15 mm 线宽不能直接证明 RF 50 Ω / USB 90 Ω。 | 下单取得实际叠层；本次没有阻抗报告或测试 coupon，不承诺受控阻抗。保持用户布线，不为理论数值重排。 |
| 装配前电容选值 | V3A 的 C11=1 µF、C19/C20=10 µF 没有本地 100 nF；VDDA1/2 的 C14/C15 都是 100 nF，与官方 QFN32 参考的 1 µF / 10 nF 不同。 | 建议装配前评估 C11 改 100 nF、C14/C15 配比按参考复核。这些值可用现有焊盘调整，本次未改电路参数。见[官方 QFN32 参考图](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/_images/esp32c6-sche-core-qfn32.png)。 |
| RGB 装配及实测 | 当前二极管驱动低电平约为 GPIO VOL + D6 VF；所引用 WS2812B-2020 V1.3 在 5 V 下 VIL 上限 0.7 V，不能保证所有温度/批次均有足够裕量。不同 LED 修订不能混用规格。 | 采购时确认实际 LED 修订，测量 DIN 高低电平和波形后放行。拓扑与选定参考相符，不等于电平裕量已经验证。[V1.3 原厂数据表，第 3 页](https://cdn-shop.adafruit.com/product-files/4684/4684_WS2812B-2020_V1.3_EN.pdf)、[D6 数据表](https://www.diodes.com/assets/Datasheets/1N4148WS_BAV16WS.pdf)。 |
| 供电功能限制 | D2/C25/R19 由 VBUS_USB 供电，D5 阻断 J3.11 的 +5V 回灌 VBUS。 | 仅从排针 +5V 供电时 MCU 可工作、RGB 无电源。这是现有电路行为，未擅自改接。 |
| 供电预算 / 采购 | AP2112 的 600 mA 额定值不代表本板可连续提供 600 mA 余量；大容量 0402 电容及 L2 仍需确定实际料号、偏压容量和电流能力。 | 示例：直接 5 V 输入、总 300 mA 时 LDO 耗散约 0.51 W；按数据表 SOT-25 θJA=184 °C/W 粗估温升约 94 °C，实际取决于板铜与环境，未实测。装配前核对 C23=22 µF/0402/10 V 的可采购性、有效容量和 LDO 稳定性，预留 ESP32 无线峰值电流。见[AP2112 数据表](https://www.diodes.com/assets/Datasheets/AP2112.pdf)。 |
| 晶振实测 | 40 MHz、CL=8 pF；两颗 12 pF 负载等效 6 pF，加约 2 pF 寄生的假设才能达到 8 pF。R18=0 Ω 按已有模块参考保留。 | 测启动、频偏和温度范围；不能把参考值视为本板已调谐。[Espressif 原理图指南](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/schematic-checklist.html)。 |
| 机械兼容 / 外观 | 两排针实际列距 **15.70 mm**，不是历史文档的 15.50 mm；针距 2 mm。侧边铜余量 0.475 mm，标称 2 mm 塑料座到侧边约 0.15 mm。部分 logo 靠边且存在小于 0.15 mm 的图形笔画。 | 保留用户尺寸；若需兼容现有底板，以 15.70 mm 实际几何复核。功能文字已增大；logo 细节可能经 CAM 修剪，不承诺所有装饰细节完整。 |

USB D± 当前均在正面、不换层；从 MCU 焊盘到 USB A 面触点的中心线长度约 15.30 / 19.67 mm，B 面约 16.30 / 17.14 mm，最大差约 4.37 mm。保留现有短线，不为低速 USB Full-Speed 增加蛇形。此数据是连通路径长度，不是眼图、阻抗或 EMC 验证。

## 原始 QA 的 17 项未通过如何解释

| 原始未通过条件 | 当前复核 / 保留项 |
| --- | --- |
| 逐焊盘网名完全相等 | AE1 开路端的额外铜块使用 KiCad 自动 NC 后缀 `_1` / `_2`；它们仍为指定未连接端且不接 GND，原生原理图一致性为 0。未放宽有功能引脚的网络比较。 |
| 官方 FH4 缓存逐字树相等 | KiCad 10 新增元数据、调整字段和引脚排列；独立按子元素比较确认全部 33 引脚及图形相同。 |
| 排针 GPIO8/14 固定旧脚位 | J2.8=GPIO8、J2.9=GPIO9_BOOT，已按当前原理图核对并修正丝印。 |
| RGB 拓扑连带旧排针脚位 | 当前 D6/R9/R19/R15/D2 网络正确；低电平裕量仍列为实测项。 |
| USB TVS 必须背面 | 用户已统一 SMT 到正面，D4 正面保持。 |
| 两排针必须相距 15.5 mm | 实际 15.7 mm；保留机械兼容提示。 |
| 排针铜 / 本体必须留 0.575 / 0.25 mm | 实际 0.475 / 0.15 mm，铜满足当前 0.25 mm 板边规则；本体需按实际排针复核。 |
| 天线匹配器件旧共轴位置 | 用户调整后的 RF 仍连接在 F.Cu、无过孔；射频有效性待实测。 |
| USB 每线必须换层两次 | 当前每线 0 次换层，原生连通正确。 |
| 天线净空必须 18 × 3.8 mm | 当前定义 18 × 3.3 mm、板内 18 × 2.8 mm；是实质 RF 偏离，未标为通过。 |
| 两个 logo 必须分处正反面 | 当前两组实际都在 F.Silkscreen；原始 QA 的层名字段是旧目标标签。 |
| logo 到板边至少 0.25 mm | 左图案最小约 0.12 mm；外观/CAM 提示保留。 |
| 天线到晶振本体至少 8.5 mm | 实际 3.65 mm，8.5 mm 为旧项目目标；RF/EMI 实测项保留。 |
| 时钟焊盘到晶振本体至少 2.4 mm | 实际 2.31 mm，仍未达到旧目标；未通过改阈值获得通过。 |
| 晶振与 MCU 的 Y 中心差 ≤0.5 mm | 当前差 1.6 mm；Y1/C4/C5 确认全在正面，保持用户布局。 |
| 晶振保护区必须位于旧绝对坐标 | 当前保护区覆盖晶振本体投影，In1/In2/B.Cu 禁止走线/焊盘，保留 GND 填铜；晶振参考地覆盖检查通过。 |
| L2 滤波器必须背面 | 当前 L2/C11 在正面，V3A 到各供电点连通；供电去耦选值仍需复核。 |

上述分类用于解释结果，没有删除或改写旧 QA 的失败条件。没有进行实板上电、USB 枚举、晶振频偏、RF 匹配/辐射、热测试或板厂加工能力确认。

## 证据边界与后续

本包由 KiCad 10.0.4 导出。原始报告、钻孔回读数据、语义修改记录、Gerber 预览和哈希均放在 [review-20260919](../output/archive/pcb-releases/review-20260919/)；审查过程备份位于忽略目录 `tmp/preprod-20260919-221828/original/`。旧 3D、历史生产说明和先前布局的 QA 数字不代表本次交付。

可先上传 ZIP，让 JLC 工程确认工艺、USB 孔距及 0.8 mm 叠层。需要几何调整时交用户决定；在现有布局上先做小批样板与上述电气/RF实测，再决定下一轮参数和批量生产。

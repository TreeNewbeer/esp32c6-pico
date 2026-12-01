# PCB 丝印图形

2026-11-24 左置天线版把两组丝印移到板头右侧。从正面看，Codex 在左、奥特曼在右，两图外框水平净距 0.547 mm。359 个组成员均为原图形的平移。同日后续简化丝印时隐藏了奥特曼旁边的 C4 位号。[当前正反面截图](../../output/silkscreen-front-back.png) · [天线调整前后的板头对比](../../output/antenna-left-comparison.png)

2026-11-23 的 45° 主控版将两枚标志并排印在正面。按 PCB 正面观看，左边是奥特曼，右边是 Codex，两组图形外框相距 1.385 mm。下表和 `layout.json` 保留早期版本的源图及摆位参数。[当时的正面截图](../../output/logo-spacing-comparison.png)

2026-09-08：正面以 Codex 图标替换天线旁的 `2.4 GHz` 和 `NO COPPER`；背面加入用户提供的个人 logo。图形以可编辑的 KiCad 图形组保存在 PCB 中，不作为电气器件加入 BOM。

| 图形 | 来源 / 文件 | PCB 图形组 | 丝印层 | SVG 画布尺寸 |
| --- | --- | --- | --- | --- |
| Codex | [单色 SVG](codex-silkscreen.svg) | `LOGO_CODEX` | F.SilkS | 2.8 × 2.8 mm |
| 个人 logo | [原始 JPG](logo.jpg)、[丝印 SVG](personal-silkscreen.svg) | `LOGO_KZL` | B.SilkS | 约 6.43 × 8.20 mm |

Codex 图标采用 [LobeHub 图标仓库的 Codex 单色矢量文件](https://github.com/lobehub/lobe-icons/blob/master/packages/static-svg/icons/codex.svg)，属于社区整理的 OpenAI Codex 标识，并非本项目自创商标。图形来源及 SHA-256、放置坐标、尺寸记录在 [layout.json](layout.json)。

个人图形依据 `logo.jpg` 的中央人物描摹为单色轮廓，省去背景建筑、飞船等细节，保留头部、眼睛、胸前 K 标记与服装形状。主要轮廓约 0.12 mm；K 以实心徽章中的留白呈现。原始 JPG 保留不变，SVG 为便于丝印而整理的版本。

SVG 按正常观看方向保存。背面图形在 PCB 坐标中镜像，从板背面看时方向正确。`REV A` 移到图形旁边；两面的 logo 均只使用丝印层。删除 `NO COPPER` 文字后，天线铜层禁布区仍由 PCB 规则区和工程说明定义。

KiCad 中可按上述名称选中图形组，统一移动或缩放；修改尺寸后需检查丝印细节、焊盘间距与板边余量。当前 PCB、装配资料和 3D 预览以仓库根目录的工程及 `output/` 为准。历史布局生成脚本不包含最终图形组，不能无损重建当前板卡。

2026-09-09：随 28 mm 板框移动并缩放 PCB 内的原生图形。Codex 源 SVG 保持 2.8 × 2.8 mm，PCB 按 75% 缩放至 2.1 × 2.1 mm，中心 (115.3, 110.9)；个人 logo 按 55% 缩放至约 3.54 × 4.51 mm，中心 (109, 111.95)，背面镜像与原丝印线宽保留。当前 PCB 放置比例见 `layout.json`。

随后调整为 29 mm 板长：Codex 图标移至正面左侧，中心改为 (102.60, 110.00) mm；缩放比例、线宽和背面个人图形保持上一版。

随后板宽由 20.5 mm 收窄到 20.0 mm（两侧各 0.25 mm），两个 logo 的坐标、尺寸与图形均保持不动。

提交前保留编辑器中的最新调整：背面 `LOGO_KZL` 整组平移 (+0.012374, −0.858847) mm，画布中心更新为 (109.012374, 111.091153) mm；尺寸、线宽与背面镜像保持不变。正面 logo 位置不变，当前坐标已同步至 `layout.json`。

2026-09-10：板宽由 20 mm 缩至 18 mm，仅左板边向右内收 2 mm；两个 logo 的位置、尺寸、图形和图层保持不变。板框尺寸已同步至 `layout.json`。

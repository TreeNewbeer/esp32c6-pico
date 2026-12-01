# 本地 3D 封装示意

这两个模型替代工程原来指向不存在 STEP 文件的预览引用，用于查看装配位置和大致外形，不作为精确 MCAD、生产封装或光学模型。

- `ESP32-C6FH4-preview.wrl`：5 × 5 × 0.85 mm 标称本体、32 个 0.50 mm 间距端子。3D 底部金属区域按器件标称 3.70 mm 绘制；PCB 中已选的 3.60 mm 地焊盘没有修改。来源：[Espressif 数据手册 v1.5，图 7-2](https://documentation.espressif.com/esp32-c6_datasheet_en.pdf)。
- `WS2812B-2020-preview.wrl`：含端子的 2.20 × 2.00 × 0.84 mm 标称包络。封装内部形状和颜色仅作示意。来源：[Worldsemi 数据手册 v1.3，第 2 页](https://cdn-shop.adafruit.com/product-files/4684/4684_WS2812B-2020_V1.3_EN.pdf)。

VRML 长度单位按 KiCad 的 2.54 mm 换算。模型由 [生成脚本](../../tools/generate_preview_models.py) 产生，脚本只写这两个 VRML 文件。

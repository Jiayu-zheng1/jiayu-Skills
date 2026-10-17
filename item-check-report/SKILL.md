---
name: item-check-report
description: "按 Item_Check_For_Aquila1.numbers 的格式生成/解析测试项检查报告（Numbers 表格）。Use when the user asks to: 生成测试项检查报告、Item Check 报告、Aquila 检查报告、PowerCheck 报告、按 Item_Check 格式做报告、把测试截图整理进 Numbers 报告、批量把截图插入表格、item check report、power check report. 该格式为：3 列表格，A 列测试项名称，B/C 列分别放两个固件版本的测试截图（单元格背景图）。"
---

# 测试项检查报告格式（Item Check Report）

基于 `Item_Check_For_Aquila1.numbers`（Aquila 项目 PowerCheck 测试报告）归纳的固定报告格式。
下次做同类报告时严格按此格式生成 `.numbers` 文件。

## 文件结构

`.numbers` 文件本质是 ZIP 包：`Index/*.iwa`（protobuf+snappy 数据）+ `Data/*.png`（内嵌图片）+ `preview.jpg`。
无需手动解包——直接用 Python 库 `numbers-parser`（已安装，v4.18.3）读写。

## 报告布局（核心规范）

单个工作表「工作表 1」，单张表格「表格 1」，3 列 × 64 行：

| 行 | 列 A | 列 B | 列 C |
|----|------|------|------|
| R0 | （空行，行高 20） | | |
| R1 | （空） | `V3.2.8`（35pt 居中） | `V3.2.10`（35pt 居中） |
| R2–R63 | 测试项名称（宋体 14.67pt，垂直居中） | V3.2.8 版本截图 | V3.2.10 版本截图 |

- **列宽**：A=397，B=647，C=643
- **数据行高**：213（截图单元格高度）
- **表头行高**：20
- **版本号表头**：`Helvetica Neue`，字号 35，水平居中（R1 的 B/C 列）
- **测试项名称**：`Songti SC`（宋体），字号 14.67，垂直居中，自动换行
- **截图**：PNG 图片作为**单元格背景图**（`bg_image`）嵌入 B/C 列单元格，非浮动图片
- 无合并单元格、无隐藏行列

## 测试项命名规律（PowerCheck）

每行一个测试项，名称结构：

```
Power PowerCheck_{通道}_{电压} Tip_{Tip频率}KHz_Ring_{Ring频率}KHz_{电压}V_{测量类型}_{探针通道}
```

- **通道**：`C1`–`C5`（40V/70V 两组）；`C5_off` 表示 0V 关机
- **测量类型**：`Crosstalk`（串扰）、`FFT`、`Freq`（频率）、`Ring`（振铃）、`Tip`（探针）
- **OCP 项**：`Power PowerCheck_OCP_{通道} Tip_…KHz_Ring_…KHz_{电压}V_{Ring|Tip}`
- 版本对照：B 列=旧版本（如 V3.2.8），C 列=新版本（如 V3.2.10）
- 两个版本截图按相同测试项顺序逐行对应

示例（完整 62 项清单见 `scripts/make_report.py` 注释）：
- `Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_Crosstalk_Ring_120KHz`
- `Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_FFT_Ring_230KHz`
- `Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_Freq_Ring_230KHz`
- `Power PowerCheck_OCP_C1 Tip_120KHz_Ring_230KHz_40V_Ring`

## 生成报告（推荐流程）

用 `scripts/make_report.py` 生成。核心 API（已验证）：

```python
from numbers_parser import Document, BackgroundImage

doc = Document()                     # 新建空文档
table = doc.sheets[0].tables[0]      # 默认表「表格 1」

# 1. 扩到需要的行列
table.add_row(num)                   # 默认表 12 行，加到 64
table.add_column(2)                  # 默认 8 列裁剪/加列到 3 列（按需）

# 2. 布局
table.col_width(0, 397); table.col_width(1, 647); table.col_width(2, 643)
table.row_height(1, 20)
for r in range(2, 64): table.row_height(r, 213)

# 3. 表头版本号
table.write(1, 1, "V3.2.8")
table.write(1, 2, "V3.2.10")

# 4. 测试项名称
table.write(r, 0, "Power PowerCheck_...")

# 5. 截图背景图（关键：add_style + 空字符串值）
bg_style = doc.add_style(
    name=f"截图{r}_{c}",
    bg_image=BackgroundImage(png_bytes, "截图.png")
)
table.write(r, c, "", style=bg_style)

doc.save("Item_Check_For_Aquila1.numbers")
```

**要点**：
- 背景图必须通过 `doc.add_style(name=…, bg_image=BackgroundImage(data, filename))` 创建命名样式，
  再 `table.write(r, c, "", style=样式)` 写入；直接 `write(r, c, None, style=…)` 会报
  `ValueError: Can't determine cell type from type NoneType`。
- 每个单元格可用独立样式名，或按版本/行复用样式（文件里原样式名为「表格样式 2」）。
- 截图文件名建议保留 `截屏YYYY-MM-DD HH.MM.SS.png` 或测试项名，便于溯源。

## 解析既有报告

```python
from numbers_parser import Document
doc = Document("Item_Check_For_Aquila1.numbers")
t = doc.sheets[0].tables[0]
name = t.cell(r, 0).value            # 测试项名称
img  = t.cell(r, c).style.bg_image   # BackgroundImage(data=bytes, filename=str)
```

## 验收清单

- [ ] 单表 3 列；A 列测试项名、B/C 列版本截图
- [ ] R1 为版本号表头（B=V3.2.8 旧版，C=V3.2.10 新版，35pt 居中）
- [ ] 列宽 397/647/643，数据行高 213
- [ ] 每个测试项两个版本截图均为单元格背景图（PNG）
- [ ] 生成的 `.numbers` 能用 Numbers.app 直接打开，用 `numbers-parser` 回读验证

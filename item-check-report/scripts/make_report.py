#!/usr/bin/env python3
"""按 Item_Check_For_Aquila1.numbers 格式生成测试项检查报告。

用法:
    python3 make_report.py <输出.numbers> <旧版截图目录> <新版截图目录> [--versions V3.2.8 V3.2.10]

截图目录内文件名需含测试项名或按序号对齐 62 项（与 TEST_ITEMS 顺序一致）。
未提供截图目录时仅生成文本框架（无截图单元格）。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from numbers_parser import BackgroundImage, Document

# 62 个测试项（PowerCheck），与 Item_Check_For_Aquila1.numbers 完全一致
TEST_ITEMS = [
    "Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_Crosstalk_Ring_120KHz",
    "Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_Crosstalk_Tip_230KHz",
    "Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_FFT_Ring_230KHz",
    "Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_FFT_Tip_120KHz",
    "Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_Freq_Ring_230KHz",
    "Power PowerCheck_C1_40 Tip_120KHz_Ring_230KHz_40V_Freq_Tip_120KHz",
    "Power PowerCheck_C1_70 Tip_120KHz_Ring_230KHz_70V_Crosstalk_Ring_120KHz",
    "Power PowerCheck_C1_70 Tip_120KHz_Ring_230KHz_70V_Crosstalk_Tip_230KHz",
    "Power PowerCheck_C1_70 Tip_120KHz_Ring_230KHz_70V_FFT_Ring_230KHz",
    "Power PowerCheck_C1_70 Tip_120KHz_Ring_230KHz_70V_FFT_Tip_120KHz",
    "Power PowerCheck_C1_70 Tip_120KHz_Ring_230KHz_70V_Freq_Ring_230KHz",
    "Power PowerCheck_C1_70 Tip_120KHz_Ring_230KHz_70V_Freq_Tip_120KHz",
    "Power PowerCheck_C2_40 Tip_318KHz_Ring_423KHz_40V_Crosstalk_Ring_318KHz",
    "Power PowerCheck_C2_40 Tip_318KHz_Ring_423KHz_40V_Crosstalk_Tip_423KHz",
    "Power PowerCheck_C2_40 Tip_318KHz_Ring_423KHz_40V_FFT_Ring_423KHz",
    "Power PowerCheck_C2_40 Tip_318KHz_Ring_423KHz_40V_FFT_Tip_318KHz",
    "Power PowerCheck_C2_40 Tip_318KHz_Ring_423KHz_40V_Freq_Ring_423KHz",
    "Power PowerCheck_C2_40 Tip_318KHz_Ring_423KHz_40V_Freq_Tip_318KHz",
    "Power PowerCheck_C2_70 Tip_318KHz_Ring_423KHz_70V_Crosstalk_Ring_318KHz",
    "Power PowerCheck_C2_70 Tip_318KHz_Ring_423KHz_70V_Crosstalk_Tip_423KHz",
    "Power PowerCheck_C2_70 Tip_318KHz_Ring_423KHz_70V_FFT_Ring_423KHz",
    "Power PowerCheck_C2_70 Tip_318KHz_Ring_423KHz_70V_FFT_Tip_318KHz",
    "Power PowerCheck_C2_70 Tip_318KHz_Ring_423KHz_70V_Freq_Ring_423KHz",
    "Power PowerCheck_C2_70 Tip_318KHz_Ring_423KHz_70V_Freq_Tip_318KHz",
    "Power PowerCheck_C3_40 Tip_478KHz_Ring_455KHz_40V_Crosstalk_Ring_478KHz",
    "Power PowerCheck_C3_40 Tip_478KHz_Ring_455KHz_40V_Crosstalk_Tip_455KHz",
    "Power PowerCheck_C3_40 Tip_478KHz_Ring_455KHz_40V_FFT_Ring_455KHz",
    "Power PowerCheck_C3_40 Tip_478KHz_Ring_455KHz_40V_FFT_Tip_478KHz",
    "Power PowerCheck_C3_40 Tip_478KHz_Ring_455KHz_40V_Freq_Ring_455KHz",
    "Power PowerCheck_C3_40 Tip_478KHz_Ring_455KHz_40V_Freq_Tip_478KHz",
    "Power PowerCheck_C3_70 Tip_478KHz_Ring_455KHz_70V_Crosstalk_Ring_478KHz",
    "Power PowerCheck_C3_70 Tip_478KHz_Ring_455KHz_70V_Crosstalk_Tip_455KHz",
    "Power PowerCheck_C3_70 Tip_478KHz_Ring_455KHz_70V_FFT_Ring_455KHz",
    "Power PowerCheck_C3_70 Tip_478KHz_Ring_455KHz_70V_FFT_Tip_478KHz",
    "Power PowerCheck_C3_70 Tip_478KHz_Ring_455KHz_70V_Freq_Ring_455KHz",
    "Power PowerCheck_C3_70 Tip_478KHz_Ring_455KHz_70V_Freq_Tip_478KHz",
    "Power PowerCheck_C4_40 Tip_100KHz_Ring_100KHz_40V_FFT_Ring_100KHz",
    "Power PowerCheck_C4_40 Tip_100KHz_Ring_100KHz_40V_FFT_Tip_100KHz",
    "Power PowerCheck_C4_40 Tip_100KHz_Ring_100KHz_40V_Freq_Ring_100KHz",
    "Power PowerCheck_C4_40 Tip_100KHz_Ring_100KHz_40V_Freq_Tip_100KHz",
    "Power PowerCheck_C4_70 Tip_100KHz_Ring_100KHz_70V_FFT_Ring_100KHz",
    "Power PowerCheck_C4_70 Tip_100KHz_Ring_100KHz_70V_FFT_Tip_100KHz",
    "Power PowerCheck_C4_70 Tip_100KHz_Ring_100KHz_70V_Freq_Ring_100KHz",
    "Power PowerCheck_C4_70 Tip_100KHz_Ring_100KHz_70V_Freq_Tip_100KHz",
    "Power PowerCheck_C5_40 Tip_500KHz_Ring_500KHz_40V_FFT_Ring_500KHz",
    "Power PowerCheck_C5_40 Tip_500KHz_Ring_500KHz_40V_FFT_Tip_500KHz",
    "Power PowerCheck_C5_40 Tip_500KHz_Ring_500KHz_40V_Freq_Ring_500KHz",
    "Power PowerCheck_C5_40 Tip_500KHz_Ring_500KHz_40V_Freq_Tip_500KHz",
    "Power PowerCheck_C5_70 Tip_500KHz_Ring_500KHz_70V_FFT_Ring_500KHz",
    "Power PowerCheck_C5_70 Tip_500KHz_Ring_500KHz_70V_FFT_Tip_500KHz",
    "Power PowerCheck_C5_70 Tip_500KHz_Ring_500KHz_70V_Freq_Ring_500KHz",
    "Power PowerCheck_C5_70 Tip_500KHz_Ring_500KHz_70V_Freq_Tip_500KHz",
    "Power PowerCheck_C5_off Tip_120KHz_Ring_230KHz_0V_FFT_Ring_230KHz",
    "Power PowerCheck_C5_off Tip_120KHz_Ring_230KHz_0V_FFT_Tip_120KHz",
    "Power PowerCheck_OCP_C1 Tip_120KHz_Ring_230KHz_40V_Ring",
    "Power PowerCheck_OCP_C1 Tip_120KHz_Ring_230KHz_40V_Tip",
    "Power PowerCheck_OCP_C2 Tip_230KHz_Ring_120KHz_40V_Ring",
    "Power PowerCheck_OCP_C2 Tip_230KHz_Ring_120KHz_40V_Tip",
    "Power PowerCheck_OCP_C3 Tip_450KHz_Ring_475KHz_60V_Ring",
    "Power PowerCheck_OCP_C3 Tip_450KHz_Ring_475KHz_60V_Tip",
    "Power PowerCheck_OCP_C5 Tip_450KHz_Ring_475KHz_70V_Ring",
    "Power PowerCheck_OCP_C5 Tip_450KHz_Ring_475KHz_70V_Tip",
]

# 报告布局常量
COL_ITEM, COL_VER1, COL_VER2 = 0, 1, 2
COL_WIDTHS = [397, 647, 643]
HEADER_ROW = 1            # 版本号表头行
DATA_START_ROW = 2        # 数据起始行
DATA_ROW_HEIGHT = 213
HEADER_ROW_HEIGHT = 20
VERSION_FONT_SIZE = 35.0
ITEM_FONT_SIZE = 14.666666984558105  # 原文件 Songti SC 14.67


def load_images(directory: str | None) -> list[bytes]:
    """按文件名排序读取目录下所有 PNG 图片，返回字节列表（与 TEST_ITEMS 顺序对齐）。"""
    if not directory:
        return []
    pngs = sorted(Path(directory).glob("*.png"))
    return [p.read_bytes() for p in pngs]


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 Item Check 测试报告 (.numbers)")
    parser.add_argument("output", help="输出 .numbers 文件路径")
    parser.add_argument("ver1_dir", nargs="?", default=None, help="旧版本截图目录（PNG）")
    parser.add_argument("ver2_dir", nargs="?", default=None, help="新版本截图目录（PNG）")
    parser.add_argument("--versions", nargs=2, default=["V3.2.8", "V3.2.10"],
                        help="B/C 列表头版本号")
    args = parser.parse_args()

    items = TEST_ITEMS
    ver1_imgs = load_images(args.ver1_dir)
    ver2_imgs = load_images(args.ver2_dir)
    if (args.ver1_dir or args.ver2_dir) and (
        len(ver1_imgs) < len(items) or len(ver2_imgs) < len(items)
    ):
        print(f"警告: 截图数量不足, 需 {len(items)} 张/版本, "
              f"实际 ver1={len(ver1_imgs)}, ver2={len(ver2_imgs)}", file=sys.stderr)

    doc = Document()
    table = doc.sheets[0].tables[0]

    # 扩行到 1 表头 + N 数据 + 1 空行
    need_rows = len(items) + 2  # R0 空行 + R1 表头 + 数据
    if table.num_rows < need_rows:
        table.add_row(need_rows - table.num_rows)
    # 裁剪到 3 列（默认表 8 列，删掉多余列）
    if table.num_cols > 3:
        table.delete_column(table.num_cols - 3, start_col=3)
    elif table.num_cols < 3:
        table.add_column(3 - table.num_cols)

    # 布局
    for c, w in enumerate(COL_WIDTHS):
        table.col_width(c, w)
    table.row_height(HEADER_ROW, HEADER_ROW_HEIGHT)
    for r in range(DATA_START_ROW, DATA_START_ROW + len(items)):
        table.row_height(r, DATA_ROW_HEIGHT)

    # 表头版本号
    table.write(HEADER_ROW, COL_VER1, args.versions[0])
    table.write(HEADER_ROW, COL_VER2, args.versions[1])

    # 数据行
    for i, item in enumerate(items):
        r = DATA_START_ROW + i
        table.write(r, COL_ITEM, item)
        for col, imgs in ((COL_VER1, ver1_imgs), (COL_VER2, ver2_imgs)):
            if i < len(imgs):
                # 背景图必须经 add_style 命名样式 + 空字符串值写入
                # 文件名需全局唯一: add_style 按文件名去重
                bg = doc.add_style(
                    name=f"截图_{r}_{col}",
                    bg_image=BackgroundImage(imgs[i], f"截图_v{col}_{i:03d}.png"),
                )
                table.write(r, col, "", style=bg)

    doc.save(args.output)
    print(f"已生成: {args.output} ({len(items)} 项)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

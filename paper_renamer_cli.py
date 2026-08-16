#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaperRenamer — 命令行演示版（无界面）
Command-line demo (no GUI) — quickly verify the renaming logic.

用法 / Usage:
    python paper_renamer_cli.py <文件夹路径> [-t 模板] [--apply]

示例 / Examples:
    # 只预览，不真正重命名（默认）· preview only (default)
    python paper_renamer_cli.py ./test

    # 自定义模板预览 · preview with a custom template
    python paper_renamer_cli.py ./test -t "{author}-{year}-{title}"

    # 真正执行重命名 · actually rename
    python paper_renamer_cli.py ./test --apply
"""

import argparse
import os
import sys

from paper_renamer_core import get_complete_metadata, make_filename, unique_path

DEFAULT_TEMPLATE = "{name}-{yyyy}-{journal}-{title}"


def main():
    parser = argparse.ArgumentParser(
        description="PaperRenamer 命令行演示：批量重命名目录下的 PDF（默认仅预览）。"
    )
    parser.add_argument("folder", help="包含 PDF 的文件夹路径 / folder containing PDFs")
    parser.add_argument("-t", "--template", default=DEFAULT_TEMPLATE,
                        help="命名模板，如 {name}-{yyyy}-{journal}-{title}")
    parser.add_argument("--apply", action="store_true",
                        help="真正执行重命名（不加则只预览 / dry-run only)")
    args = parser.parse_args()

    if not os.path.isdir(args.folder):
        print(f"错误：文件夹不存在 / folder not found: {args.folder}")
        sys.exit(1)

    pdfs = sorted(
        os.path.join(args.folder, f)
        for f in os.listdir(args.folder)
        if f.lower().endswith(".pdf")
    )
    if not pdfs:
        print("该文件夹下没有 PDF 文件 / no PDF files found.")
        return

    mode = "执行重命名" if args.apply else "预览（dry-run，未做任何修改）"
    print(f"模板 / template: {args.template}")
    print(f"共 {len(pdfs)} 个 PDF · {mode}\n" + "=" * 72)

    ok = fail = 0
    for pdf_path in pdfs:
        try:
            meta = get_complete_metadata(pdf_path)
            new_name = make_filename(meta, args.template) + ".pdf"
        except Exception as e:
            print(f"[失败] {os.path.basename(pdf_path)}  元数据提取出错: {e}")
            fail += 1
            continue

        new_path = unique_path(os.path.join(os.path.dirname(pdf_path), new_name))
        final_name = os.path.basename(new_path)

        if args.apply:
            try:
                if os.path.abspath(pdf_path) != os.path.abspath(new_path):
                    os.rename(pdf_path, new_path)
                print(f"[成功] {os.path.basename(pdf_path)}\n   →  {final_name}")
                ok += 1
            except Exception as e:
                print(f"[失败] {os.path.basename(pdf_path)}\n   →  {final_name}  错误: {e}")
                fail += 1
        else:
            print(f"[预览] {os.path.basename(pdf_path)}\n   →  {final_name}")
            ok += 1

    print("=" * 72)
    if args.apply:
        print(f"完成：成功 {ok} 个，失败 {fail} 个。")
    else:
        print(f"预览完成：{ok} 个待重命名。确认无误后加 --apply 真正执行。")


if __name__ == "__main__":
    main()

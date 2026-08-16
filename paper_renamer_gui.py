#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PaperRenamer — 学术论文 PDF 智能重命名工具（图形界面）
Smart batch renamer for academic PDFs (GUI).

图形界面入口 / GUI entry point.
运行 / Run:  python paper_renamer_gui.py
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, font as tkfont

from paper_renamer_core import get_complete_metadata, make_filename, unique_path

# ---------------------------------------------------------------------------
# 主题 / Theme（浅色简约）
# ---------------------------------------------------------------------------

BG = "#f4f5f7"          # 窗口背景
CARD = "#ffffff"        # 卡片背景
BORDER = "#e6e8ee"      # 卡片边框
TEXT = "#1f2430"        # 主文字
SUBTLE = "#8a919e"      # 次要文字
ACCENT = "#4c6ef5"      # 强调色
ACCENT_HI = "#3b5bdb"   # 强调色 hover
CHIP_BG = "#eef1f8"     # 字段标签背景
CHIP_FG = "#4c6ef5"     # 字段标签文字
CHIP_HI = "#dde3f5"     # 字段标签 hover
OK = "#2f9e44"          # 成功
FAIL = "#e03131"        # 失败
LOG_BG = "#fbfbfd"      # 日志背景

PRESETS = [
    "{name}-{yyyy}-{journal}-{title}",
    "{author}-{year}-{journal}-{title}",
    "{year}_{author}_{title}",
    "{doi}_{title}",
    "{author}_{year}_{pages}",
    "{journal}_{year}_{title}",
]

CHIP_FIELDS = ["name", "yyyy", "journal", "title", "author", "year", "pages", "doi", "arxiv_id"]


def _font_family(root):
    families = set(tkfont.families(root))
    for name in ("PingFang SC", "Microsoft YaHei UI", "Segoe UI", "Helvetica Neue", "Arial"):
        if name in families:
            return name
    return "TkDefaultFont"


def _mono_family(root):
    families = set(tkfont.families(root))
    for name in ("SF Mono", "Menlo", "Consolas", "Courier New", "Courier"):
        if name in families:
            return name
    return "TkFixedFont"


class HoverButton(tk.Button):
    """扁平化按钮，带 hover 变色。"""

    def __init__(self, master, text, command, bg=ACCENT, fg="#ffffff",
                 hover_bg=ACCENT_HI, font=None, padx=14, pady=8):
        super().__init__(
            master, text=text, command=command, bg=bg, fg=fg,
            activebackground=hover_bg, activeforeground=fg,
            relief="flat", bd=0, cursor="hand2",
            padx=padx, pady=pady, font=font, highlightthickness=0,
        )
        self._bg, self._hover = bg, hover_bg
        self.bind("<Enter>", lambda e: self.configure(bg=hover_bg))
        self.bind("<Leave>", lambda e: self.configure(bg=bg))


class FieldChip(tk.Button):
    """可点击的字段标签，点击后把 {field} 插入到模板末尾。"""

    def __init__(self, master, label, on_click, font=None):
        super().__init__(
            master, text=label, command=on_click, bg=CHIP_BG, fg=CHIP_FG,
            activebackground=CHIP_HI, activeforeground=CHIP_FG,
            relief="flat", bd=0, cursor="hand2", padx=8, pady=3, font=font,
            highlightthickness=0,
        )


class PaperRenamerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PaperRenamer · 学术论文 PDF 智能重命名")
        self.root.configure(bg=BG)
        self.root.minsize(760, 660)
        self.root.geometry("800x720")

        self.family = _font_family(root)
        self.mono = _mono_family(root)

        self.selected_files = []
        self.bibtex_dir = None
        self.template_var = tk.StringVar(value="{name}-{yyyy}-{journal}-{title}")

        self._configure_ttk()
        self.setup_ui()

    # ---- 字体工具 ----
    def f(self, size, weight="normal", mono=False):
        return (self.mono if mono else self.family, size, weight)

    # ---- ttk 样式 ----
    def _configure_ttk(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TCombobox",
                        fieldbackground="#ffffff", background="#ffffff",
                        foreground=TEXT, bordercolor=BORDER,
                        lightcolor=BORDER, darkcolor=BORDER, padding=6)
        style.configure("TProgressbar",
                        background=ACCENT, troughcolor="#eef1f8",
                        bordercolor="#eef1f8", lightcolor=ACCENT,
                        darkcolor=ACCENT, thickness=8)
        style.configure("Vertical.TScrollbar",
                        background="#dfe3ea", troughcolor="#f0f2f6",
                        bordercolor="#f0f2f6", arrowcolor=SUBTLE)

    # ---- 布局助手 ----
    def _card(self):
        card = tk.Frame(self.root, bg=CARD, highlightbackground=BORDER, highlightthickness=1, bd=0)
        card.pack(fill="x", padx=24, pady=(0, 14))
        inner = tk.Frame(card, bg=CARD)
        inner.pack(fill="x", padx=18, pady=14)
        return inner

    def _section_label(self, parent, text):
        tk.Label(parent, text=text, bg=CARD, fg=TEXT,
                 font=self.f(11, "bold")).pack(anchor="w")

    def setup_ui(self):
        # 头部 / Header
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=24, pady=(22, 6))
        tk.Label(header, text="PaperRenamer", bg=BG, fg=TEXT,
                 font=self.f(22, "bold")).pack(anchor="w")
        tk.Label(header, text="学术论文 PDF 智能重命名 · Smart batch renamer for academic papers",
                 bg=BG, fg=SUBTLE, font=self.f(10)).pack(anchor="w", pady=(2, 0))

        # 卡片：文件来源 / Source
        c1 = self._card()
        self._section_label(c1, "文件来源 · Source")
        row = tk.Frame(c1, bg=CARD)
        row.pack(fill="x", pady=(10, 0))
        self.file_label = tk.Label(row, text="尚未选择任何文件或文件夹",
                                   bg=CARD, fg=SUBTLE, font=self.f(10), anchor="w")
        self.file_label.pack(side="left", fill="x", expand=True)
        btns = tk.Frame(c1, bg=CARD)
        btns.pack(fill="x", pady=(12, 0))
        HoverButton(btns, "选择 PDF 文件", self.select_file,
                    bg=CHIP_BG, fg=TEXT, hover_bg=CHIP_HI, font=self.f(10)
                    ).pack(side="left", padx=(0, 8))
        HoverButton(btns, "选择文件夹", self.select_folder,
                    bg=CHIP_BG, fg=TEXT, hover_bg=CHIP_HI, font=self.f(10)
                    ).pack(side="left", padx=(0, 8))
        HoverButton(btns, "选择 BibTeX 文件夹", self.select_bibtex_folder,
                    bg=CHIP_BG, fg=TEXT, hover_bg=CHIP_HI, font=self.f(10)
                    ).pack(side="left")

        # 卡片：命名模板 / Template
        c2 = self._card()
        self._section_label(c2, "命名模板 · Template")
        trow = tk.Frame(c2, bg=CARD)
        trow.pack(fill="x", pady=(10, 0))
        self.template_combo = ttk.Combobox(trow, textvariable=self.template_var,
                                           values=PRESETS, state="normal",
                                           font=self.f(10))
        self.template_combo.pack(side="left", fill="x", expand=True)
        chips = tk.Frame(c2, bg=CARD)
        chips.pack(fill="x", pady=(12, 0))
        tk.Label(chips, text="插入字段：", bg=CARD, fg=SUBTLE,
                 font=self.f(9)).pack(side="left", padx=(0, 6))
        for field in CHIP_FIELDS:
            FieldChip(chips, "{" + field + "}",
                      lambda f=field: self._insert_field(f),
                      self.f(9)).pack(side="left", padx=(0, 5))

        # 卡片：执行 / Run
        c3 = self._card()
        row = tk.Frame(c3, bg=CARD)
        row.pack(fill="x")
        HoverButton(row, "开始重命名", self.start_rename,
                    font=self.f(11, "bold"), padx=24, pady=9).pack(side="left")
        self.progress = ttk.Progressbar(c3, orient="horizontal", mode="determinate")
        self.progress.pack(fill="x", pady=(12, 0))

        # 卡片：日志 / Log（可伸缩）
        c4 = tk.Frame(self.root, bg=CARD, highlightbackground=BORDER, highlightthickness=1, bd=0)
        c4.pack(fill="both", expand=True, padx=24, pady=(0, 14))
        inner = tk.Frame(c4, bg=CARD)
        inner.pack(fill="both", expand=True, padx=18, pady=14)
        self._section_label(inner, "处理日志 · Log")
        wrap = tk.Frame(inner, bg=CARD)
        wrap.pack(fill="both", expand=True, pady=(8, 0))
        self.log = tk.Text(wrap, height=10, bg=LOG_BG, fg=TEXT, relief="flat", bd=0,
                           font=self.f(9, mono=True), wrap="word", state="disabled",
                           padx=10, pady=8)
        sb = ttk.Scrollbar(wrap, command=self.log.yview)
        self.log.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.log.pack(side="left", fill="both", expand=True)
        self.log.tag_configure("head", foreground=ACCENT, font=self.f(9, "bold", mono=True))
        self.log.tag_configure("info", foreground=SUBTLE)
        self.log.tag_configure("ok", foreground=OK)
        self.log.tag_configure("fail", foreground=FAIL)

        # 状态栏 / Status bar
        status = tk.Frame(self.root, bg=BG)
        status.pack(side="bottom", fill="x", padx=24, pady=(0, 12))
        self.status = tk.Label(status, text="就绪 · Ready", bg=BG, fg=SUBTLE,
                               font=self.f(9), anchor="w")
        self.status.pack(fill="x")

    # ---- 交互 ----
    def _insert_field(self, field):
        self.template_var.set(self.template_var.get() + "{" + field + "}")

    def _set_status(self, text):
        self.status.config(text=text)

    def _log(self, text, tag=None):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n", tag or ())
        self.log.configure(state="disabled")
        self.log.see("end")

    def _clear_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def select_file(self):
        f = filedialog.askopenfilename(filetypes=[("PDF 文件", "*.pdf")])
        if f:
            self.selected_files = [f]
            self.file_label.config(text=os.path.basename(f))
            self._set_status("已选择 1 个文件 · 模板：%s" % self.template_var.get())

    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            pdfs = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith('.pdf')]
            self.selected_files = pdfs
            self.file_label.config(text=f"{folder}（{len(pdfs)} 个 PDF）")
            self._set_status(f"已选择 {len(pdfs)} 个文件 · 模板：{self.template_var.get()}")

    def select_bibtex_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.bibtex_dir = folder
            self._set_status(f"已设置 BibTeX 文件夹：{folder}")

    def start_rename(self):
        if not self.selected_files:
            messagebox.showwarning("未选择文件", "请先选择文件或文件夹！")
            return
        rule = self.template_var.get().strip()
        if not rule:
            messagebox.showwarning("模板错误", "请设置有效的重命名模板！")
            return

        self._clear_log()
        self.progress["value"] = 0
        self.progress["maximum"] = len(self.selected_files)
        self._set_status(f"正在处理 {len(self.selected_files)} 个文件…")

        def batch():
            ok = fail = 0
            for idx, pdf_path in enumerate(self.selected_files):
                bibtex_path = None
                if self.bibtex_dir:
                    base = os.path.splitext(os.path.basename(pdf_path))[0]
                    cand = os.path.join(self.bibtex_dir, base + ".bib")
                    if os.path.exists(cand):
                        bibtex_path = cand
                try:
                    meta = get_complete_metadata(pdf_path, bibtex_path)
                    new_name = make_filename(meta, rule) + ".pdf"
                except Exception as e:
                    meta, new_name = {}, ""
                    self._log(f"✗ {os.path.basename(pdf_path)}：元数据提取失败（{e}）", "fail")
                if new_name:
                    new_path = unique_path(os.path.join(os.path.dirname(pdf_path), new_name))
                    final_name = os.path.basename(new_path)
                    try:
                        if os.path.abspath(pdf_path) != os.path.abspath(new_path):
                            os.rename(pdf_path, new_path)
                        self._log(f"✓ {os.path.basename(pdf_path)}  →  {final_name}", "ok")
                        ok += 1
                    except Exception as e:
                        self._log(f"✗ {os.path.basename(pdf_path)}  →  {final_name}  失败：{e}", "fail")
                        fail += 1
                self.progress["value"] = idx + 1
                self.root.update_idletasks()
            self._set_status(f"完成 · 成功 {ok} 个，失败 {fail} 个")
            messagebox.showinfo("处理完成", f"处理完成，共 {len(self.selected_files)} 个文件。\n成功 {ok} 个，失败 {fail} 个。")

        threading.Thread(target=batch, daemon=True).start()


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    PaperRenamerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

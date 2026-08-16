# PaperRenamer · 学术论文 PDF 智能重命名工具

*Smart batch renamer for academic papers — extract metadata from PDFs and rename them with a clean, consistent convention.*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)](#)

---

## 简介 · Introduction

PaperRenamer 是一个图形化的小工具，可以批量处理指定文件夹里的 PDF 论文：自动提取元数据、联网查询 DOI / arXiv 补全信息，再按照你自定义的命名模板把杂乱无章的文件重命名成统一、规范的文件名。

*PaperRenamer is a small GUI tool that batch-processes PDF papers in a folder. It extracts metadata automatically, enriches it via DOI / arXiv lookups, and renames your messy files into a clean, consistent convention using a customizable template.*

无论你是用 Zotero、还是从各种渠道手动下载论文，只要把 PDF 扔进一个文件夹，一键即可整理。

*Whether you use Zotero or download papers from all kinds of sources, just drop the PDFs into one folder and rename them in one click.*

## ✨ 功能特性 · Features

- **智能元数据提取** —— 从 PDF 内嵌信息与首页文本中提取作者、年份、期刊、标题等关键信息。
  *Smart metadata extraction — pulls author, year, journal, title, and more from embedded info and first-page text.*
- **权威数据增强** —— 识别 DOI 后联网查询 Crossref，获取最准确的元数据。
  *Authoritative enrichment — detects the DOI and queries Crossref for the most accurate metadata.*
- **arXiv 支持** —— 识别 arXiv 预印本编号并拉取元数据。
  *arXiv support — detects arXiv IDs and fetches their metadata.*
- **多源数据融合** —— 按优先级整合 Crossref、arXiv、BibTeX、PDF 内嵌元数据与文本启发式结果。
  *Multi-source fusion — merges Crossref, arXiv, BibTeX, embedded PDF metadata, and text heuristics by priority.*
- **灵活命名模板** —— 内置多套预设模板，也支持完全自定义。
  *Flexible naming templates — several presets plus fully custom rules.*
- **现代简约界面** —— 浅色卡片式布局，操作直观，无需命令行知识。
  *Modern, minimal UI — a clean light card layout, no command-line knowledge required.*

## 📷 界面预览 · Screenshot

> 待补充：发布后请替换为实际截图。
> *To be added: replace with a real screenshot after publishing.*

```markdown
![PaperRenamer 界面](./docs/screenshot.png)
```

## 🚀 快速开始 · Quick Start

### 环境要求 · Requirements

- Python 3.7 及以上版本（*Python 3.7+*）
- 可访问网络（用于查询 Crossref / arXiv，离线时仍可本地重命名）
  *Network access (for Crossref / arXiv lookups; local renaming still works offline)*

### 1. 获取代码 · Get the code

```bash
git clone https://github.com/<your-username>/PaperRenamer.git
cd PaperRenamer
```

> 或直接下载 ZIP 并解压。*Or download the ZIP and extract it.*

### 2. 安装依赖 · Install dependencies

```bash
# （推荐）创建并激活虚拟环境 · (recommended) create & activate a virtualenv
python -m venv venv

# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 安装依赖 · install dependencies
pip install -r requirements.txt
```

### 3. 运行 · Run

```bash
python paper_renamer_gui.py
```

### 命令行演示 · Command-line demo

无需图形界面也能快速验证重命名逻辑（默认只预览、不真改，加 `--apply` 才会执行）：
*Verify the renaming logic without the GUI (preview by default; add `--apply` to actually rename):*

```bash
python paper_renamer_cli.py ./test                                        # 预览 · preview
python paper_renamer_cli.py ./test -t "{author}-{year}-{title}"           # 自定义模板预览
python paper_renamer_cli.py ./test --apply                                # 真正重命名
```

### 平台说明 · Platform notes

- **Windows**：安装官方 Python 时勾选 “Add Python to PATH” 即可，tkinter 已内置。
  *Windows: check “Add Python to PATH” when installing from python.org — tkinter is bundled.*
- **macOS**：使用 python.org 安装包或 Homebrew 安装的 Python 均自带 tkinter；若用 Homebrew 可先 `brew install python-tk`。
  *macOS: python.org or Homebrew Python ships with tkinter; with Homebrew you may run `brew install python-tk` first.*
- **Linux（Debian / Ubuntu）**：tkinter 需单独安装：`sudo apt install python3-tk`。
  *Linux (Debian/Ubuntu): install tkinter separately with `sudo apt install python3-tk`.*
- **macOS 一键启动**：直接双击 `run_mac.command` 即可自动创建虚拟环境、安装依赖并运行（首次若无法双击，先在终端执行 `chmod +x run_mac.command`）。
  *macOS one-click launch: double-click `run_mac.command` to auto-create a virtualenv, install dependencies, and run (run `chmod +x run_mac.command` once if double-clicking is blocked).*

> 界面文字为中文，若在 macOS / Linux 上出现方块乱码，请安装中文字体（CJK 字体）。
> *The UI is in Chinese; if you see tofu/boxes on macOS or Linux, install CJK fonts.*

## 🧩 命名模板 · Naming Templates

默认模板为 `{name}-{yyyy}-{journal}-{title}`，生成结果形如：

*Default template: `{name}-{yyyy}-{journal}-{title}`, producing names like:*

```
Li-2026-Nature Communications-Deep learning for medical imaging.pdf
```

内置预设模板 · *Built-in presets*：

| 模板 Template | 示例风格 Style |
| --- | --- |
| `{name}-{yyyy}-{journal}-{title}` | 第一作者姓-年份-期刊-标题 |
| `{author}-{year}-{journal}-{title}` | 全部作者-年份-期刊-标题 |
| `{year}_{author}_{title}` | 年份_作者_标题 |
| `{doi}_{title}` | DOI_标题 |
| `{author}_{year}_{pages}` | 作者_年份_页码 |
| `{journal}_{year}_{title}` | 期刊_年份_标题 |

### 可用字段 · Available fields

| 字段 Field | 含义 Meaning |
| --- | --- |
| `name` | 第一作者姓氏 · first author’s surname |
| `yyyy` / `year` | 出版年份 · publication year |
| `journal` | 期刊名（预印本为 “arXiv”）· journal name (or “arXiv”) |
| `title` | 论文标题 · paper title |
| `author` | 全部作者 · all authors |
| `volume` | 卷 · volume |
| `issue` | 期 · issue |
| `pages` | 页码 · pages |
| `doi` | DOI 号 · DOI |
| `issn` | ISSN |
| `publisher` | 出版社 · publisher |
| `arxiv_id` | arXiv 编号 · arXiv ID |

> 文件名会自动过滤 `\ / : * ? " < > |` 等非法字符，并截断到 160 字符以内。
> *Invalid filename characters (e.g. `\ / : * ? " < > |`) are sanitized automatically, and names are truncated to 160 characters.*

## 🔍 工作原理 · How It Works

1. 读取 PDF 内嵌元数据（PyPDF2 + PyMuPDF）。*Reads embedded PDF metadata.*
2. 提取首页文本，用正则识别 DOI 与 arXiv 编号。*Extracts first-page text and detects DOI / arXiv IDs.*
3. 若有 DOI → 查询 Crossref API；若有 arXiv ID → 查询 arXiv API。*Queries Crossref / arXiv when available.*
4. 可选：若 PDF 旁存在同名 `.bib` 文件，一并读取。*Optionally reads a sibling `.bib` file.*
5. 按优先级融合数据：Crossref → arXiv → BibTeX → PDF 内嵌元数据 → 文本启发式。
   *Merges sources by priority: Crossref → arXiv → BibTeX → embedded metadata → text heuristics.*
6. 套用命名模板生成新文件名并重命名。*Applies the template and renames.*

## 📁 项目结构 · Project Structure

```
PaperRenamer/
├── paper_renamer_gui.py   # 图形界面入口 · GUI entry
├── paper_renamer_cli.py   # 命令行演示版 · command-line demo
├── paper_renamer_core.py  # 核心逻辑（无界面依赖）· core logic
├── run_mac.command        # macOS 双击启动脚本 · double-click launcher
├── requirements.txt       # Python 依赖 · dependencies
├── test/                  # 测试用 PDF 样例 · sample PDFs
├── .gitignore
├── README.md
└── LICENSE
```

## ❓ 常见问题 · FAQ

**问：可以不联网使用吗？**
能。离线时仍会通过 PDF 内嵌信息与文本启发式提取并重命名，只是元数据可能不如联网时准确。
*Q: Does it work offline? — Yes. Without network it still renames using embedded info and text heuristics, just with potentially lower accuracy.*

**问：重命名可以撤销吗？**
当前版本直接调用系统重命名，请先备份或在小样本上试跑。
*Q: Is renaming reversible? — The current version renames in place; back up first or try on a small sample.*

**问：为什么某篇论文识别不准？**
常见原因是 PDF 首页没有 DOI、或该论文不在 Crossref 中。可尝试提供同名 `.bib` 文件辅助识别。
*Q: Why is a paper misidentified? — Usually the DOI is missing from page one or the paper isn’t in Crossref. Try providing a sibling `.bib` file.*

## 🗺️ 路线图 · Roadmap

- 独立的 `.app` / `.exe` 打包（免装 Python）· *Standalone `.app` / `.exe` packaging (no Python required)*
- 批量撤销 / 预览确认 · *Batch undo / preview-before-rename*
- 界面语言切换（中 / EN）· *UI language toggle (zh / en)*

## 🤝 贡献 · Contributing

欢迎提交 Issue 报告问题或提出建议，也欢迎 Pull Request。
*Issues and pull requests are welcome.*

## 📄 许可证 · License

本项目采用 [MIT 许可证](LICENSE)。
*Licensed under the [MIT License](LICENSE).*

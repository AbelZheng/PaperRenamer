#!/bin/bash
# =============================================================
# PaperRenamer — macOS 双击启动脚本
# Double-click to launch on macOS.
#
# 首次运行会自动：
#   1. 检查 Python3
#   2. 创建虚拟环境 venv
#   3. 安装依赖 requirements.txt
#   4. 启动程序
# 以后每次双击即可直接运行。
#
# 若双击无法执行，请在终端运行一次：chmod +x run_mac.command
# =============================================================

cd "$(dirname "$0")" || exit 1

# 1. 检查 Python3
if ! command -v python3 >/dev/null 2>&1; then
  echo "未检测到 Python3。"
  echo "请先安装：https://www.python.org/downloads/ 或 brew install python"
  read -r -p "按回车键退出…" _
  exit 1
fi

# 2. 创建虚拟环境（仅首次）
if [ ! -d "venv" ]; then
  echo "首次运行，正在创建虚拟环境…"
  python3 -m venv venv || { echo "创建虚拟环境失败"; read -r -p "按回车键退出…" _; exit 1; }
fi
source venv/bin/activate

# 3. 检查 tkinter（Homebrew Python 需单独安装）
if ! python -c "import tkinter" >/dev/null 2>&1; then
  echo "缺少 tkinter。若使用 Homebrew Python，请先运行："
  echo "    brew install python-tk"
  read -r -p "按回车键退出…" _
  exit 1
fi

# 4. 安装 / 更新依赖
echo "正在检查依赖…"
pip install -q -r requirements.txt

# 5. 启动
echo "启动 PaperRenamer…"
python paper_renamer_gui.py

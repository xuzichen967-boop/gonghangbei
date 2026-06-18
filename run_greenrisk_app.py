from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

from greenrisk_gnn import run_demo


def app_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def main() -> None:
    base_dir = app_base_dir()
    out_dir = base_dir / "output"
    print("=" * 64)
    print("GreenRisk-GNN 杨梅绿色供应链图谱风控模型")
    print("=" * 64)
    print("正在生成 500 个模拟主体、供应链图谱和风控评分报告...")
    print()

    run_demo(entity_count=500, out_dir=out_dir)

    report_path = out_dir / "report.html"
    if report_path.exists():
        print()
        print("正在打开 HTML 演示报告...")
        webbrowser.open(report_path.resolve().as_uri())

    print()
    print("运行完成。")
    print(f"输出目录：{out_dir}")
    print(f"报告文件：{report_path}")
    print()
    input("按 Enter 键退出窗口...")


if __name__ == "__main__":
    main()

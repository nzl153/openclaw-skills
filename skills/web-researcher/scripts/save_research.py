#!/usr/bin/env python3
"""Save research report to ~/research/ directory."""
import sys
import os
from datetime import date

RESEARCH_DIR = os.path.expanduser("~/research")


def save(title: str, content: str) -> str:
    os.makedirs(RESEARCH_DIR, exist_ok=True)
    safe_title = title.replace("/", "-").replace(" ", "-")[:40]
    filename = f"{date.today().isoformat()}-{safe_title}.md"
    path = os.path.join(RESEARCH_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path


def list_reports():
    if not os.path.exists(RESEARCH_DIR):
        print("(暂无调研报告)")
        return
    files = sorted(os.listdir(RESEARCH_DIR), reverse=True)
    if not files:
        print("(暂无调研报告)")
        return
    for f in files[:20]:
        print(f"  {f}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: save_research.py list | save_research.py save <标题> <内容文件路径>")
        sys.exit(1)

    cmd = sys.argv[1]
    if cmd == "list":
        list_reports()
    elif cmd == "save" and len(sys.argv) == 4:
        title = sys.argv[2]
        content_file = sys.argv[3]
        with open(content_file, "r", encoding="utf-8") as f:
            content = f.read()
        path = save(title, content)
        print(f"✅ 已保存到 {path}")
    else:
        print("用法: save_research.py list | save_research.py save <标题> <内容文件路径>")
        sys.exit(1)

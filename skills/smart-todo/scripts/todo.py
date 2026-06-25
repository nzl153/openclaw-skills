#!/usr/bin/env python3
"""Smart Todo - persistent task manager for OpenClaw."""
import json
import sys
import os
from datetime import datetime, date

TODO_FILE = os.path.expanduser("~/.claw/todos.json")

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}
PRIORITY_LABEL = {"high": "🔴", "medium": "🟡", "low": "⚪"}


def load():
    os.makedirs(os.path.dirname(TODO_FILE), exist_ok=True)
    if not os.path.exists(TODO_FILE):
        return {"todos": [], "next_id": 1}
    with open(TODO_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save(data):
    with open(TODO_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def cmd_add(args):
    if not args:
        print("用法: todo.py add <内容> [--priority high|medium|low] [--tag 标签] [--due YYYY-MM-DD]")
        sys.exit(1)

    content = args[0]
    priority = "low"
    tags = []
    due = None

    i = 1
    while i < len(args):
        if args[i] == "--priority" and i + 1 < len(args):
            priority = args[i + 1]
            i += 2
        elif args[i] == "--tag" and i + 1 < len(args):
            tags.append(args[i + 1])
            i += 2
        elif args[i] == "--due" and i + 1 < len(args):
            due = args[i + 1]
            i += 2
        else:
            i += 1

    data = load()
    todo = {
        "id": data["next_id"],
        "content": content,
        "priority": priority,
        "tags": tags,
        "due": due,
        "done": False,
        "created": datetime.now().isoformat(timespec="seconds"),
        "done_at": None,
    }
    data["todos"].append(todo)
    data["next_id"] += 1
    save(data)
    print(f"✅ 已记录 (ID:{todo['id']}): {content}")
    if due:
        print(f"   截止: {due}")


def _is_overdue(todo):
    if todo["done"] or not todo["due"]:
        return False
    return todo["due"] < date.today().isoformat()


def _is_due_today(todo):
    if todo["done"] or not todo["due"]:
        return False
    return todo["due"] == date.today().isoformat()


def cmd_list(args):
    priority_filter = None
    tag_filter = None
    only_overdue = False

    i = 0
    while i < len(args):
        if args[i] == "--priority" and i + 1 < len(args):
            priority_filter = args[i + 1]
            i += 2
        elif args[i] == "--tag" and i + 1 < len(args):
            tag_filter = args[i + 1]
            i += 2
        elif args[i] == "--overdue":
            only_overdue = True
            i += 1
        else:
            i += 1

    data = load()
    todos = [t for t in data["todos"] if not t["done"]]

    if priority_filter:
        todos = [t for t in todos if t["priority"] == priority_filter]
    if tag_filter:
        todos = [t for t in todos if tag_filter in t["tags"]]
    if only_overdue:
        todos = [t for t in todos if _is_overdue(t)]

    if not todos:
        print("🎉 没有待办任务！")
        return

    overdue = [t for t in todos if _is_overdue(t)]
    today = [t for t in todos if _is_due_today(t)]
    rest = [t for t in todos if not _is_overdue(t) and not _is_due_today(t)]

    def sort_key(t):
        return PRIORITY_ORDER.get(t["priority"], 2)

    if overdue:
        print(f"\n⚠️  逾期 ({len(overdue)})")
        for t in sorted(overdue, key=sort_key):
            _print_todo(t, overdue=True)

    if today:
        print(f"\n📅 今日到期 ({len(today)})")
        for t in sorted(today, key=sort_key):
            _print_todo(t)

    if rest:
        print(f"\n📋 其他待办 ({len(rest)})")
        for t in sorted(rest, key=sort_key):
            _print_todo(t)

    done_count = sum(1 for t in data["todos"] if t["done"])
    print(f"\n共 {len(todos)} 项待办，已完成 {done_count} 项")


def _print_todo(t, overdue=False):
    icon = PRIORITY_LABEL.get(t["priority"], "⚪")
    tags = f" [{', '.join(t['tags'])}]" if t["tags"] else ""
    due = f" 截止:{t['due']}" if t["due"] else ""
    flag = " ⚠️逾期" if overdue else ""
    print(f"  {icon} [{t['id']}] {t['content']}{tags}{due}{flag}")


def cmd_done(args):
    if not args:
        print("用法: todo.py done <id>")
        sys.exit(1)
    todo_id = int(args[0])
    data = load()
    for t in data["todos"]:
        if t["id"] == todo_id:
            if t["done"]:
                print(f"任务 {todo_id} 已经是完成状态")
                return
            t["done"] = True
            t["done_at"] = datetime.now().isoformat(timespec="seconds")
            save(data)
            remaining = sum(1 for x in data["todos"] if not x["done"])
            print(f"🎉 完成：{t['content']}")
            print(f"   还剩 {remaining} 项待办")
            return
    print(f"❌ 未找到 ID 为 {todo_id} 的任务")
    sys.exit(1)


def cmd_done_all(args):
    data = load()
    count = 0
    for t in data["todos"]:
        if t["done"]:
            count += 1
    data["todos"] = [t for t in data["todos"] if not t["done"]]
    save(data)
    print(f"🧹 已清除 {count} 条已完成任务")


def cmd_delete(args):
    if not args:
        print("用法: todo.py delete <id>")
        sys.exit(1)
    todo_id = int(args[0])
    data = load()
    before = len(data["todos"])
    data["todos"] = [t for t in data["todos"] if t["id"] != todo_id]
    if len(data["todos"]) == before:
        print(f"❌ 未找到 ID 为 {todo_id} 的任务")
        sys.exit(1)
    save(data)
    print(f"🗑️  已删除任务 {todo_id}")


def cmd_overdue(args):
    cmd_list(["--overdue"])


def cmd_stats(args):
    data = load()
    todos = data["todos"]
    total = len(todos)
    done = sum(1 for t in todos if t["done"])
    pending = total - done
    overdue = sum(1 for t in todos if _is_overdue(t))
    high = sum(1 for t in todos if not t["done"] and t["priority"] == "high")

    print(f"📊 待办统计")
    print(f"  总计: {total}  |  待完成: {pending}  |  已完成: {done}")
    print(f"  逾期: {overdue}  |  高优先级: {high}")


COMMANDS = {
    "add": cmd_add,
    "list": cmd_list,
    "done": cmd_done,
    "done-all": cmd_done_all,
    "delete": cmd_delete,
    "overdue": cmd_overdue,
    "stats": cmd_stats,
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("用法: todo.py <add|list|done|done-all|delete|overdue|stats> [参数]")
        sys.exit(1)
    COMMANDS[sys.argv[1]](sys.argv[2:])

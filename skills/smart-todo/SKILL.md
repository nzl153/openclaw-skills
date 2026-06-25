---
name: smart-todo
description: 持久化待办任务管理。当用户说"记一下"、"加个待办"、"帮我记住"、"todo"、"任务清单"、"还有什么要做"、"完成了"、"标记一下"、"看看我的任务"时触发。把要做的事存入文件，不会因会话结束而丢失。
allowed-tools:
  - Read
  - Write
  - Bash
---

# 智能待办系统

## 存储位置

```
~/.claw/todos.json
```

## 命令参考

### 查看待办
```bash
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py list
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py list --priority high
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py list --tag 学习
```

### 添加任务
```bash
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py add "任务内容"
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py add "任务内容" --priority high --tag 工作
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py add "明天交报告" --due 2026-06-26
```

### 完成/删除
```bash
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py done <id>
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py delete <id>
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py done-all  # 清空所有已完成
```

### 其他
```bash
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py stats   # 统计数据
python3 ~/.openclaw/workspace/skills/smart-todo/scripts/todo.py overdue # 只看逾期
```

## 工作流程

### 用户说"记一下 / 加个待办"

1. 解析用户语言，提取：任务内容、优先级（高/中/低）、标签、截止日期
2. 调用 `todo.py add`
3. 回复："✅ 已记录：[任务内容]（ID: X）"

### 用户说"看看我的任务 / 还有什么要做"

1. 调用 `todo.py list`
2. 先展示逾期任务（红色警告），再展示今日任务，再展示其余未完成
3. 如果待办超过 10 条，问用户是否要整理一下

### 用户说"完成了 / 搞定了"

1. 如果用户指定了任务名或 ID，直接标记完成
2. 如果没有指定，展示最近 5 条未完成任务，让用户选
3. 标记完成后："🎉 完成！还剩 X 项待办。"

### 用户说"今天要做什么"

1. 调用 `todo.py list`
2. 筛选出：今日到期 + 高优先级 + 逾期
3. 按优先级排序展示，给出今日执行建议

## 优先级规则

| 关键词 | 优先级 |
|--------|--------|
| 紧急、马上、今天、立刻 | high |
| 明天、这周、尽快 | medium |
| 有空、以后、闲了 | low（默认）|

## 数据格式（~/.claw/todos.json）

```json
{
  "todos": [
    {
      "id": 1,
      "content": "任务内容",
      "priority": "high",
      "tags": ["工作"],
      "due": "2026-06-26",
      "done": false,
      "created": "2026-06-25T10:00:00",
      "done_at": null
    }
  ],
  "next_id": 2
}
```

## 铁律

1. **永远不口头承诺** — 用户说要记一件事，必须真的调脚本写入文件，不是说"好的，我记住了"
2. **每次展示都按优先级排序** — 逾期 > 高 > 中 > 低
3. **不自作主张删除** — 用户说"完成了"只标记 done，不删除原始记录（方便统计）
4. **任务内容原样保留** — 不替用户改写任务描述

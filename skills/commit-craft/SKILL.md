---
name: commit-craft
description: Git 提交助手。当用户想提交代码、问"怎么写 commit message"、说"帮我写个提交信息"、"commit 一下"、"提交代码"时使用。分析 git diff，自动生成规范、清晰的 commit message，并走完整提交流程。
allowed-tools:
  - Bash
  - Read
---

# Commit Craft · Git 提交助手 🪄

## 铁律

**commit message 是写给三个月后的自己看的。含糊的提交信息是技术债。**

禁止输出：
- ❌ `fix bug`
- ❌ `update`
- ❌ `修改`
- ❌ `wip`
- ❌ `test`（除非真的是测试提交）

---

## 工作流程

### Step 1：读懂改动

```bash
# 查看有哪些文件改了
git status

# 查看具体改了什么
git diff HEAD

# 如果已经 staged
git diff --staged
```

**读 diff 时要搞清楚：**
- 这次改动的**目的**是什么？（修复？新功能？重构？配置变更？）
- 影响了哪些模块/文件？
- 有没有破坏性变更（breaking change）？

---

### Step 2：生成 commit message

#### 格式（Conventional Commits）

```
<type>(<scope>): <简短描述>

[可选：详细说明，解释 WHY 而不是 WHAT]

[可选：BREAKING CHANGE: 描述破坏性变更]
```

#### Type 速查

| Type | 用途 |
|------|------|
| `feat` | 新功能 |
| `fix` | 修复 bug |
| `refactor` | 重构（不改功能，不修bug） |
| `docs` | 文档变更 |
| `style` | 格式调整（空格、分号等，不影响逻辑） |
| `test` | 增加或修改测试 |
| `chore` | 构建、依赖、配置等杂务 |
| `perf` | 性能优化 |
| `revert` | 回滚某次提交 |

#### 写描述的原则

1. **用祈使句，现在时** — `add`, `fix`, `remove`（不是 `added`, `fixes`）
2. **不超过 50 字符**（标题行）
3. **说 WHAT + WHY，不说 HOW** — 代码本身说明 how
4. **scope 填受影响的模块/文件** — 可以省略，但有助于过滤

---

### Step 3：确认并提交

给用户展示生成的 commit message，确认后执行：

```bash
git add <具体文件>    # 优先指定文件，不用 git add .
git commit -m "<message>"
```

如果有多个独立的改动，建议**拆分成多个 commit**，每个 commit 只做一件事。

---

## 示例

### 例1：修复 bug

```
fix(auth): 修复登录时 token 过期未刷新的问题

refresh_token 逻辑判断条件写反，导致 token 有效时反而触发刷新。
```

### 例2：新功能

```
feat(novel-writer): 新增章节摘要自动生成

写完章节后，自动从原文提取关键事件生成 100 字摘要，
存入 3-章节摘要.md，减少手动整理负担。
```

### 例3：重构

```
refactor(search): 将线性搜索替换为哈希索引

原来的逐行扫描在大文件时耗时 >5s，改用预建索引后降至 <200ms。
```

### 例4：配置变更

```
chore: 更新 .gitignore，忽略 .DS_Store 和 node_modules
```

---

## 特殊情况

**改动太多，不知道怎么拆：**
1. 先列出所有改动涉及的"目的"
2. 每个独立目的 = 一个 commit
3. 用 `git add -p` 分批 stage

**hotfix 紧急提交：**
- 用 `fix: ` 前缀
- 标题写清楚什么问题
- 正文可以事后补充

**WIP 临时保存（不推送主分支）：**
```
chore: wip - <简短说明当前进度>
```

---

## 本质

一个好的 commit message = 一个未来的自己能看懂的备忘录。

**分析改动 → 找目的 → 套格式 → 简洁表达**

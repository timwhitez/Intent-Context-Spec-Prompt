---
description: 归档已完成的 ICSP 任务，生成情景记忆并更新程序记忆。同时清理意图存储为下一任务准备。使用关键词：归档、完成、结束。
argument-hint: [task-id]
allowed-tools: Read, Write, Bash
---

# ICSP 任务归档

## 归档任务: $ARGUMENTS

## 步骤 1: 验证任务完成

首先检查任务是否真正完成:

### 检查意图满足
@memory/working/intent-store.md

确认成功标准是否全部满足。

### 检查任务书
!`cat "manifests/active/$ARGUMENTS.md" 2>/dev/null || ls -t manifests/active/*.md 2>/dev/null | head -1 | xargs cat 2>/dev/null || echo "未找到任务"`

确认 SOP 检查清单是否全部勾选。

## 步骤 2: 生成情景记忆

使用 summarizer agent 创建情景记忆，保存到 `memory/episodic/{date}-{summary}.md`:

情景记忆模板:
```markdown
---
date: (当前日期 YYYY-MM-DD)
task_id: $ARGUMENTS
outcome: success/partial/failed
original_intent: (从 intent-store.md 提取)
tags: [从任务中提取的标签]
---

# 任务回顾: (任务标题)

## 原始意图
(用户原话和核心目标)

## 任务摘要
(一段话总结完成了什么)

## 关键决策
(列表，包括为什么做出这些决策)

## 学习到的模式
(可以复用的方法论)

## 可复用代码片段
(代码块)

## 遇到的问题与解决方案
(问题 → 解决方案)

## 经验教训
(下次可以做得更好的地方)
```

## 步骤 3: 更新程序记忆

如果学习到新模式，追加到 `memory/procedural/patterns.md`:

格式:
```markdown
### Pattern: {模式名称}
- **触发条件**: {什么情况下使用}
- **标准流程**: {步骤列表}
- **常见陷阱**: {需要避免的问题}
- **来源任务**: $ARGUMENTS
```

## 步骤 4: 移动任务书

!`mv "manifests/active/$ARGUMENTS.md" "manifests/completed/" 2>/dev/null || echo "移动失败，请检查 task-id"`

## 步骤 5: 清理当前状态

### 清理黑板
重置 `blackboard/current.md` 为初始状态。

### 清理意图存储
重置 `memory/working/intent-store.md` 为初始模板，准备接收下一个任务。

**注意**: 意图存储的清理是必要的，避免旧意图干扰新任务。

## 步骤 6: 确认归档完成

!`echo "=== 归档完成确认 ===" && echo "已完成任务:" && ls -la manifests/completed/ | tail -5 && echo "情景记忆:" && ls -la memory/episodic/ | tail -5`

## 归档摘要

- **任务 ID**: $ARGUMENTS
- **原始意图**: (从 intent-store.md 提取)
- **完成状态**: (success/partial/failed)
- **情景记忆位置**: memory/episodic/{date}-{summary}.md
- **程序记忆更新**: (是/否)

下一步: 使用 `/icsp-run` 开始新任务

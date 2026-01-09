---
description: 查看当前 ICSP 任务的执行状态、SOP 进度、意图状态和黑板数据。使用关键词：状态、进度、查看。
argument-hint: [task-id (可选)]
allowed-tools: Read, Glob, Bash
---

# ICSP 任务状态

## 意图状态 (防遗忘)

**当前意图**:
@memory/working/intent-store.md

## 活跃任务列表
!`ls -la manifests/active/ 2>/dev/null || echo "无活跃任务"`

## 当前任务详情

读取最新的活跃任务书（如指定 task-id 则读取指定任务）:

任务 ID: $ARGUMENTS (如为空则读取最新任务)

!`if [ -n "$ARGUMENTS" ]; then cat "manifests/active/$ARGUMENTS.md" 2>/dev/null; else ls -t manifests/active/*.md 2>/dev/null | head -1 | xargs cat 2>/dev/null; fi || echo "未找到任务"`

## 黑板状态
@blackboard/current.md

## SOP 进度摘要

分析任务书中的检查清单，汇报:
- 已完成步骤数
- 当前执行步骤
- 待完成步骤
- 阻塞问题 (如有)

## 意图对齐检查

**请确认当前工作是否仍服务于原始意图：**

1. 原始意图: (从 intent-store.md 提取)
2. 当前阶段: (从任务书提取)
3. 对齐状态: (评估是否偏离)

如果检测到偏离，建议使用 `/icsp-run` 重新聚焦或使用 `/icsp-audit` 进行审核。

## 最近执行日志

提取任务书中的执行日志最后 5 条记录

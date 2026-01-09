---
description: 检索 ICSP 框架的记忆系统，包括意图历史、情景记忆和程序记忆。使用关键词：记忆、历史、搜索、回忆。
argument-hint: [搜索关键词]
allowed-tools: Read, Grep, Glob, Bash
---

# ICSP 记忆检索

## 搜索: $ARGUMENTS

## 当前意图 (防遗忘)

首先回顾当前的核心意图：
@memory/working/intent-store.md

**请确保搜索结果服务于以上意图。**

## L1 工作记忆 (当前会话)

### 意图历史
检索意图演化记录:
!`grep -A5 "Update" memory/working/intent-store.md 2>/dev/null || echo "无意图更新历史"`

## L2 情景记忆 (历史任务)

在 memory/episodic/ 中搜索相关任务记录:
!`grep -r -i "$ARGUMENTS" memory/episodic/ 2>/dev/null | head -20 || echo "未找到相关情景记忆"`

相关任务文件:
!`ls -la memory/episodic/*$ARGUMENTS* 2>/dev/null || ls -la memory/episodic/ 2>/dev/null | head -10 || echo "无情景记忆"`

## L3 程序记忆 (可复用模式)

在 patterns.md 中搜索相关模式:
!`grep -i -A10 "$ARGUMENTS" memory/procedural/patterns.md 2>/dev/null || echo "未找到相关模式"`

完整程序记忆:
@memory/procedural/patterns.md

## 相关代码文件

根据关键词在代码库中搜索相关文件:
!`find . -name "*.py" -o -name "*.js" -o -name "*.ts" -o -name "*.md" 2>/dev/null | xargs grep -l -i "$ARGUMENTS" 2>/dev/null | head -10 || echo "未找到相关代码文件"`

## 记忆摘要

基于以上检索结果，生成与 "$ARGUMENTS" 相关的:

### 历史决策
(从情景记忆中提取关键决策)

### 学习到的模式
(从程序记忆中提取可复用模式)

### 可复用代码片段
(如有)

### 常见陷阱
(从历史中提取需要避免的问题)

## 与当前意图的关联

**这些记忆如何帮助完成当前意图？**
(分析检索结果与 intent-store.md 中目标的关联)

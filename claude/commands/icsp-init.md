---
description: 初始化 ICSP Agent 框架环境。检查目录结构、清理工作内存、显示系统状态。运行后等待用户使用 /icsp-run 启动任务。
argument-hint: ""
allowed-tools: Read, Write, Bash, Grep, Glob
---

# ICSP 框架初始化

## 🚀 初始化步骤

### 1. 框架目录检查与创建

执行初始化脚本：
!`python3 .claude/hooks/initialize.py 2>&1`

### 2. 工作内存清理

清空意图存储，准备接收新任务：
!`echo "# ICSP 意图存储\n\n当前无活跃意图。等待用户输入任务。\n\n---\n上次更新: $(date)" > memory/working/intent-store.md && echo "✅ 意图存储已清空"`

清理黑板：
!`echo "# ICSP 黑板\n\n当前状态: 待机\n最后更新: $(date)" > blackboard/current.md && echo "✅ 黑板已清理"`

### 3. 系统状态检查

**目录结构：**
!`ls -la memory/ manifests/ blackboard/ 2>/dev/null | head -20`

**活跃任务：**
!`ls -la manifests/active/ 2>/dev/null || echo "📭 无活跃任务"`

**已完成任务：**
!`ls -la manifests/completed/ 2>/dev/null | tail -5 || echo "📋 无已完成任务"`

**情景记忆：**
!`ls -la memory/episodic/ 2>/dev/null | tail -5 || echo "🧠 无情景记忆"`

## ✨ 初始化完成

ICSP Agent 框架已准备就绪！

**下一步操作：**
1. 使用 `/icsp-run <任务描述>` 启动任务执行
2. 使用 `/icsp-status` 查看当前状态
3. 使用 `/icsp-memory` 检索历史记忆

**可执行任务示例：**
- `/icsp-run 实现一个用户认证模块`
- `/icsp-run 分析性能瓶颈并优化代码`
- `/icsp-run 重构 auth.ts 文件使用更清晰的架构`

---
**系统说明：** ICSP (Intent-Context-Spec-Prompt) 框架是一个多阶段 Agent 工作流，包含意图识别、上下文构建、规范定义、任务执行和质量审核。

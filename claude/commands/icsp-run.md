---
description: 启动 ICSP Agent 工作流执行复杂任务。支持多步骤任务、自动意图识别、上下文构建和质量审核。使用关键词：任务、执行、实现、创建、修复。
argument-hint: [任务描述]
allowed-tools: Read, Write, Edit, Bash, Grep, Glob, Task
---

# ICSP Agent 工作流

## 任务: $ARGUMENTS

**⚠️ 前置要求：** 如果这是首次使用，请先运行 `/icsp-init` 初始化框架。

## 第一步：意图持久化

**【重要】在开始任何工作前，必须先将用户意图持久化存储。**

读取并更新意图存储文件:
@memory/working/intent-store.md

将以下信息写入 intent-store.md:
1. **用户原话**: "$ARGUMENTS"
2. **核心目标**: (分析后填充)
3. **成功标准**: (从任务中提取)

## 当前状态检查

- 活跃任务: !`ls -la manifests/active/ 2>/dev/null | tail -5 || echo "无活跃任务"`
- 意图存储: !`head -20 memory/working/intent-store.md 2>/dev/null || echo "意图存储为空"`
- 黑板状态: !`head -10 blackboard/current.md 2>/dev/null || echo "黑板为空"`

## 执行流程

### Phase 1: 意图识别与持久化
使用 intent-router agent:
1. 分析用户请求 "$ARGUMENTS"
2. 识别任务类型 (code_generation/modification/analysis/query)
3. 计算置信度
4. **将解析结果写入 memory/working/intent-store.md**
5. 输出意图元数据到黑板

### Phase 2: 上下文构建
使用 context-builder agent:
1. **首先读取 intent-store.md 确认核心意图**
2. 检索相关的 L2 情景记忆: @memory/episodic/
3. 加载 L3 程序记忆: @memory/procedural/patterns.md
4. 扫描代码库定位相关文件

### Phase 3: 任务书创建
1. 基于意图类型选择模板 (simple/multi-step/long-running)
2. 生成唯一 task-id: task-{date}-{seq}
3. 定义 SOP 检查清单
4. **在任务书中嵌入意图锚点**
5. 创建到 manifests/active/

### Phase 4: 任务执行
使用 task-executor agent:
1. **每 3 步检查意图是否偏离**
2. 严格按 SOP 顺序执行
3. 每步完成后更新任务书
4. 遇到阻塞立即报告

### Phase 5: 质量审核
使用 auditor agent:
1. **检查输出是否满足原始意图的成功标准**
2. 检查输出完整性
3. 验证事实锚定
4. 如不通过则返回 Phase 4

### Phase 6: 归档
1. 将任务书移至 manifests/completed/
2. 生成情景记忆到 memory/episodic/
3. 更新程序记忆中的模式
4. **清理 intent-store.md 为下一任务准备**

## 意图防遗忘机制

在执行过程中，每当：
- 完成一个 SOP 步骤
- 调用 3 次以上工具
- 子任务返回时

都必须回顾：
```
【意图锚点检查】
原始目标: (从 intent-store.md 读取)
当前动作: (正在执行的步骤)
是否对齐: (yes/no)
```

## 约束
- 代码必须完整可运行
- 所有声明必须有依据
- 不得使用省略号或建议用户自行完成
- **始终牢记用户的原始意图**

---
description: 手动触发 ICSP 审核流程，使用 auditor agent 检查当前任务输出是否满足原始意图。使用关键词：审核、检查、验证。
argument-hint: [task-id (可选)]
allowed-tools: Read, Grep, Bash, Task
---

# ICSP 审核

## 审核目标
Task ID: $ARGUMENTS (如为空则审核最新任务)

## 第一步：回顾原始意图

**【重要】审核必须基于原始意图进行**

@memory/working/intent-store.md

从意图存储中提取:
- 核心目标
- 成功标准
- 用户原话

## 加载任务书

!`if [ -n "$ARGUMENTS" ]; then cat "manifests/active/$ARGUMENTS.md" 2>/dev/null; else ls -t manifests/active/*.md 2>/dev/null | head -1 | xargs cat 2>/dev/null; fi || echo "未找到任务"`

## 审核检查清单

### 1. 意图对齐检查 (最重要)
- [ ] 输出是否满足用户的原始意图？
- [ ] 是否完成了 intent-store.md 中定义的成功标准？
- [ ] 是否有偏离原始目标的迹象？

### 2. 输出完整性
- [ ] 代码是否完整可运行
- [ ] 是否使用了省略号 "..."
- [ ] 是否建议用户自行完成
- [ ] 是否有截断的内容

### 3. 事实锚定
- [ ] 所有声明是否有 Reference
- [ ] API 调用是否真实存在
- [ ] 数据是否经过验证

### 4. SOP 符合性
- [ ] 是否按顺序执行
- [ ] 每步是否有执行日志
- [ ] 是否有跳过的步骤

### 5. 代码质量
- [ ] 语法是否正确
- [ ] 是否有明显 bug
- [ ] 是否符合项目规范

## 执行审核

使用 auditor agent 进行独立审核:

### 审核流程:
1. 读取 intent-store.md 中的成功标准
2. 逐项检查是否满足
3. 输出审核结果

### 输出格式:
```json
{
  "verdict": "pass|fail|needs_revision",
  "intent_alignment": {
    "original_intent": "用户原始意图",
    "achieved": true/false,
    "gaps": ["差距1", "差距2"]
  },
  "issues": ["问题1", "问题2"],
  "suggestions": ["建议1"],
  "reference_check": {
    "total_claims": 0,
    "referenced": 0,
    "unreferenced": []
  }
}
```

## 审核结果处理

### 如果审核通过 (pass):
- 更新任务书状态为 completed
- 建议使用 `/icsp-archive` 归档

### 如果需要修订 (needs_revision):
- 列出需要修改的具体内容
- **重点强调与原始意图的差距**
- 返回任务执行阶段进行修复

### 如果审核失败 (fail):
- 分析失败原因
- **检查是否需要重新理解用户意图**
- 可能需要使用 `/icsp-run` 重新开始

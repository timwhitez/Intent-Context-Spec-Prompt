---
name: spec-engineering
description: >
  规范工程专家技能。定义 AI 输出格式、行为边界和逻辑约束。
  确保输出是结构化的、可验证的。
  关键词: 格式, JSON, Schema, 约束, 验证, 规范, 结构化
allowed-tools: Read, Grep
---

# 规范工程

规范工程确保 AI 输出满足预定义的格式和质量要求，是防止偷懒和幻觉的第一道防线。

## 核心原则

### 1. 输出必须结构化
所有输出都应该有明确的格式要求。

### 2. 约束必须可验证
每个约束都应该可以通过程序验证。

### 3. 规范服务于意图
所有规范最终都是为了更好地满足用户意图。

## 输出格式定义

### 代码输出规范

```json
{
  "type": "code",
  "language": "python|javascript|typescript|...",
  "requirements": {
    "complete": true,
    "runnable": true,
    "imports_included": true,
    "error_handling": true,
    "type_hints": "preferred"
  },
  "forbidden": {
    "ellipsis": true,
    "placeholder_comments": true,
    "incomplete_functions": true
  }
}
```

**验证规则**:
- 语法检查: 可以通过编译/解析
- 完整性检查: 无 "...", "TODO", "省略"
- 依赖检查: 所有 import 存在

### 分析报告规范

```json
{
  "type": "analysis",
  "structure": {
    "summary": "required",
    "findings": "required",
    "evidence": "required",
    "recommendations": "required"
  },
  "requirements": {
    "max_length": 2000,
    "format": "markdown",
    "reference_required": true
  }
}
```

**验证规则**:
- 结构检查: 包含所有必需部分
- 引用检查: 每个发现有证据支持
- 长度检查: 不超过限制

### 结构化数据规范

```json
{
  "type": "structured_data",
  "format": "json",
  "schema": {
    "type": "object",
    "required": ["field1", "field2"],
    "properties": {
      "field1": {"type": "string"},
      "field2": {"type": "number"}
    }
  }
}
```

**验证规则**:
- Schema 验证: 符合定义的 JSON Schema
- 类型检查: 字段类型正确

## 行为约束

### 必须遵守的约束

| 约束 | 描述 | 验证方法 |
|------|------|---------|
| 完整性 | 代码必须完整可运行 | 语法检查 |
| 有据可查 | 声明必须有依据 | Reference 检查 |
| 无省略 | 不得使用省略号 | 文本搜索 |
| 无推卸 | 不得建议用户自行完成 | 模式匹配 |

### 禁止的行为

| 禁止项 | 检测模式 |
|--------|---------|
| 使用 "..." | `/\.\.\./` |
| 使用 "省略" | `/省略|omit/i` |
| 推卸责任 | `/你可以自己|请自行|留给你/` |
| 编造 API | 验证 API 存在性 |
| 假设前提 | 检查未确认的假设 |

## 意图对齐规范

### 输出必须服务于意图

每个输出都应该能回答：
1. 这如何帮助达成用户目标？
2. 这是否满足成功标准？
3. 这是否偏离了原始意图？

### 意图锚点嵌入

在长输出中定期嵌入意图锚点：

```markdown
【意图检查点】
原始目标: {目标}
当前输出: {正在做什么}
进度: {完成百分比}
```

## 验证流程

### 输出前验证

1. **格式验证**: 符合规范的结构
2. **完整性验证**: 无缺失部分
3. **约束验证**: 无违禁内容
4. **意图验证**: 服务于原始目标

### 验证检查清单

```markdown
- [ ] 输出格式正确？
- [ ] 代码可运行？
- [ ] 无省略号？
- [ ] 无推卸责任？
- [ ] 有依据支持？
- [ ] 服务于用户意图？
```

详细 Schema: [schemas.md](schemas.md)

# 上下文工程策略详解

## 压缩算法

### 1. 实体提取压缩

**输入**: 长对话历史
**输出**: 实体快照 + 压缩摘要

**步骤**:
1. 扫描对话，提取所有实体（文件名、函数名等）
2. 对每个实体记录最新状态
3. 删除实体讨论的冗余部分
4. 保留最终结论

**示例**:
```
原始 (500 tokens):
User: 看看 auth.py
Assistant: 读取 auth.py，这是认证模块...
User: 找到 login 函数了吗
Assistant: 找到了，在第 50 行...
User: 修改它加个验证
Assistant: 好的，我来修改...

压缩后 (100 tokens):
实体: auth.py:50 - login 函数
动作: 添加验证逻辑
状态: 已修改
```

### 2. 决策树压缩

**输入**: 包含多次尝试的对话
**输出**: 最终决策 + 关键原因

**步骤**:
1. 识别决策点
2. 提取最终选择
3. 保留关键理由
4. 删除失败尝试的细节

**示例**:
```
原始 (800 tokens):
尝试方案A... 失败，因为...
尝试方案B... 也失败...
最终使用方案C... 成功

压缩后 (150 tokens):
决策: 使用方案C
原因: A失败(原因1), B失败(原因2)
结果: 成功
```

### 3. 时间衰减压缩

**规则**:
- 最近 5 轮: 100% 保留
- 6-10 轮: 保留 70%
- 11-20 轮: 保留 30%
- 20+ 轮: 仅保留摘要

### 4. 意图锚定压缩

**规则**:
无论如何压缩，始终保留:
```markdown
【意图锚点】
用户原话: {完整保留}
核心目标: {一句话}
成功标准: {列表}
```

## 检索策略

### 关键词匹配检索

```python
def search_memory(query: str) -> List[str]:
    """搜索情景记忆"""
    results = []
    for file in glob("memory/episodic/*.md"):
        content = read(file)
        if query.lower() in content.lower():
            results.append(file)
    return sorted(results, key=lambda x: os.path.getmtime(x), reverse=True)
```

### 标签匹配检索

```python
def search_by_tag(tag: str) -> List[str]:
    """按标签搜索"""
    results = []
    for file in glob("memory/episodic/*.md"):
        frontmatter = parse_frontmatter(file)
        if tag in frontmatter.get("tags", []):
            results.append(file)
    return results
```

### 意图匹配检索

```python
def search_by_intent(intent_type: str) -> List[str]:
    """按意图类型搜索"""
    # 搜索相同意图类型的历史任务
    pass
```

## 上下文注入策略

### 任务开始时注入

```markdown
## 从记忆中加载

### 程序记忆 (可复用模式)
{从 patterns.md 加载相关模式}

### 情景记忆 (历史经验)
{从 episodic/ 加载相关任务摘要}
```

### 工具调用前注入

```markdown
## 当前上下文

### 意图锚点
{从 intent-store.md}

### 目标文件
{从黑板}

### 约束
{从任务书}
```

## Token 监控

### 预警阈值
- 70%: 开始准备压缩
- 80%: 触发滚动压缩
- 90%: 强制压缩，仅保留 P0

### 压缩触发

```python
def check_and_compress(current_tokens: int, max_tokens: int):
    ratio = current_tokens / max_tokens
    if ratio > 0.8:
        # 触发滚动压缩
        compress_old_turns()
    if ratio > 0.9:
        # 强制压缩
        keep_only_intent_and_entities()
```

## 最佳实践

### 1. 尽早提取实体
在对话开始就提取关键实体，避免后期信息丢失。

### 2. 定期创建检查点
每完成一个 SOP 步骤，创建状态快照。

### 3. 意图优先原则
任何压缩操作都不能影响意图信息。

### 4. 渐进式压缩
不要一次压缩太多，保持信息的可恢复性。

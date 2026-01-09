#!/usr/bin/env python3
"""
ICSP 框架初始化脚本 - 延迟创建目录和文件

在首次运行 /icsp-run 时自动调用，创建必需的目录和模板文件。
"""
import json
import sys
from pathlib import Path
from datetime import datetime


def ensure_directory(path: Path) -> bool:
    """确保目录存在，不存在则创建"""
    try:
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            return True  # 新创建
        return False  # 已存在
    except (IOError, OSError, PermissionError):
        return False


def create_intent_store(file_path: Path) -> bool:
    """创建意图存储模板"""
    content = """# 意图持久化存储

> 记录当前会话的核心意图，防止在长对话中目的被遗忘。

## 当前意图

### 用户原话
```
(待填充)
```

### 核心目标
(一句话总结)

### 成功标准
- [ ] 标准 1
- [ ] 标准 2
- [ ] 标准 3

## 意图元数据
- **类型**: (待填充)
- **置信度**: (待填充)
- **创建时间**: (待填充)
- **任务 ID**: (待填充)

## 意图锚点

```
【核心意图锚点】
目标: (一句话)
当前阶段: (Phase N)
下一步: (待执行动作)
```
"""
    try:
        file_path.write_text(content, encoding='utf-8')
        return True
    except (IOError, OSError, PermissionError):
        return False


def create_patterns_file(file_path: Path) -> bool:
    """创建程序记忆模板"""
    content = """# 程序记忆 - 可复用模式库

> L3 长期记忆：记录在任务执行过程中学习到的可复用模式和最佳实践。

## 模式列表

### Pattern 1: (模式名称)
- **场景**: (何时使用)
- **方法**: (如何实现)
- **效果**: (预期结果)
- **学习来源**: (从哪个任务学到)
- **添加时间**: (日期)

---

## 使用说明

每当完成一个任务时，如果学习到新的可复用模式，使用 `/icsp-archive` 命令会自动追加到此文件。
"""
    try:
        file_path.write_text(content, encoding='utf-8')
        return True
    except (IOError, OSError, PermissionError):
        return False


def create_blackboard(file_path: Path) -> bool:
    """创建黑板模板"""
    content = """---
task_id: null
updated: null
contributors: []
---

# 共享黑板

当前无活跃任务。使用 `/icsp-run` 开始新任务。

## 任务目标
(待填充)

## 已确认信息

### 意图层输出 (intent-router)
```json
{}
```

### 上下文层输出 (context-builder)
```json
{}
```

### 规范层输出 (spec-validator)
```json
{}
```

## 待处理队列
(空)

## Agent 间消息
(空)

## 执行日志
(空)
"""
    try:
        file_path.write_text(content, encoding='utf-8')
        return True
    except (IOError, OSError, PermissionError):
        return False


def create_task_templates(templates_dir: Path) -> bool:
    """创建任务书模板"""
    try:
        # Simple task template
        simple = templates_dir / 'simple-task.md'
        simple.write_text("""---
id: {task_id}
type: simple
status: pending
created: {timestamp}
updated: {timestamp}
---

# 任务: {title}

## 原始需求
{user_request}

## SOP 检查清单
- [ ] 步骤 1
- [ ] 步骤 2
- [ ] 步骤 3

## 执行日志
(待填充)
""", encoding='utf-8')

        # Multi-step task template
        multi = templates_dir / 'multi-step-task.md'
        multi.write_text("""---
id: {task_id}
type: multi_step
status: pending
created: {timestamp}
updated: {timestamp}
current_phase: 1
total_phases: 3
---

# 任务: {title}

## 原始需求
{user_request}

## Phase 1: 分析阶段
- [ ] 子任务 1.1
- [ ] 子任务 1.2

## Phase 2: 实现阶段
- [ ] 子任务 2.1
- [ ] 子任务 2.2

## Phase 3: 验证阶段
- [ ] 子任务 3.1
- [ ] 子任务 3.2

## 执行日志
(待填充)
""", encoding='utf-8')

        # Long-running task template
        long = templates_dir / 'long-running-task.md'
        long.write_text("""---
id: {task_id}
type: long_running
status: pending
created: {timestamp}
updated: {timestamp}
checkpoints: []
---

# 任务: {title}

## 原始需求
{user_request}

## 检查点
- [ ] Checkpoint 1: (描述)
- [ ] Checkpoint 2: (描述)
- [ ] Checkpoint 3: (描述)

## 状态快照
(每个 checkpoint 完成时记录)

## 执行日志
(待填充)
""", encoding='utf-8')
        return True
    except (IOError, OSError, PermissionError):
        return False


def initialize() -> dict:
    """初始化 ICSP 框架目录结构"""
    cwd = Path.cwd()
    created = []

    # 1. 创建 memory/ 目录
    memory_working = cwd / 'memory' / 'working'
    memory_episodic = cwd / 'memory' / 'episodic'
    memory_procedural = cwd / 'memory' / 'procedural'

    if ensure_directory(memory_working):
        created.append('memory/working/')
    if ensure_directory(memory_episodic):
        created.append('memory/episodic/')
    if ensure_directory(memory_procedural):
        created.append('memory/procedural/')

    # 创建意图存储文件
    intent_store = memory_working / 'intent-store.md'
    if not intent_store.exists():
        create_intent_store(intent_store)
        created.append('memory/working/intent-store.md')

    # 创建程序记忆文件
    patterns = memory_procedural / 'patterns.md'
    if not patterns.exists():
        create_patterns_file(patterns)
        created.append('memory/procedural/patterns.md')

    # 2. 创建 manifests/ 目录
    manifests_active = cwd / 'manifests' / 'active'
    manifests_completed = cwd / 'manifests' / 'completed'
    manifests_templates = cwd / 'manifests' / 'templates'

    if ensure_directory(manifests_active):
        created.append('manifests/active/')
    if ensure_directory(manifests_completed):
        created.append('manifests/completed/')
    if ensure_directory(manifests_templates):
        created.append('manifests/templates/')
        create_task_templates(manifests_templates)
        created.extend([
            'manifests/templates/simple-task.md',
            'manifests/templates/multi-step-task.md',
            'manifests/templates/long-running-task.md'
        ])

    # 3. 创建 blackboard/ 目录
    blackboard_dir = cwd / 'blackboard'
    if ensure_directory(blackboard_dir):
        created.append('blackboard/')

    # 创建黑板文件
    blackboard = blackboard_dir / 'current.md'
    if not blackboard.exists():
        create_blackboard(blackboard)
        created.append('blackboard/current.md')

    return {
        'initialized': len(created) > 0,
        'created': created,
        'timestamp': datetime.now().isoformat()
    }


def main():
    """主函数"""
    try:
        result = initialize()

        if result['initialized']:
            print(f"✅ ICSP 框架初始化完成", file=sys.stderr)
            print(f"📁 创建了 {len(result['created'])} 个文件/目录", file=sys.stderr)
            for item in result['created']:
                print(f"   - {item}", file=sys.stderr)
        else:
            print("ℹ️  框架已初始化，跳过", file=sys.stderr)

        # 输出 JSON 结果供调用者使用
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(0)

    except Exception as e:
        print(f"❌ 初始化失败: {e}", file=sys.stderr)
        print(json.dumps({'initialized': False, 'error': str(e)}, ensure_ascii=False))
        sys.exit(1)


if __name__ == '__main__':
    main()

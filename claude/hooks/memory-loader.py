#!/usr/bin/env python3
"""
SessionStart Hook: 会话开始时加载记忆到上下文

触发时机: 每次会话开始时
输入: session_id, cwd
输出: additionalContext (注入到系统提示)

功能:
1. 加载意图存储 (防止目的被遗忘)
2. 加载程序记忆中的可复用模式
3. 加载当前黑板状态
4. 加载活跃任务书摘要
"""
import json
import sys
from pathlib import Path
from datetime import datetime


def load_file_content(file_path: Path, max_chars: int = 2000) -> str:
    """安全加载文件内容，限制长度"""
    if not file_path.exists():
        return ""
    try:
        content = file_path.read_text(encoding='utf-8')
        if len(content) > max_chars:
            content = content[:max_chars] + "\n\n(内容已截断)"
        return content
    except Exception as e:
        return f"[加载失败: {e}]"


def get_active_tasks_summary(manifests_dir: Path) -> str:
    """获取活跃任务摘要"""
    active_dir = manifests_dir / 'active'
    if not active_dir.exists():
        return "无活跃任务"

    tasks = list(active_dir.glob('*.md'))
    if not tasks:
        return "无活跃任务"

    summaries = []
    for task_file in tasks[:3]:  # 最多显示3个
        try:
            content = task_file.read_text(encoding='utf-8')
            # 提取任务ID和状态
            task_id = task_file.stem
            status = "unknown"
            if "status: in_progress" in content:
                status = "进行中"
            elif "status: pending" in content:
                status = "待处理"
            summaries.append(f"- {task_id}: {status}")
        except Exception:
            continue

    return "\n".join(summaries) if summaries else "无活跃任务"


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        data = {}

    cwd = Path(data.get('cwd', '.')).resolve()

    context_parts = []

    # 1. 加载意图存储 (最高优先级 - 防止目的被遗忘)
    intent_store = cwd / 'memory' / 'working' / 'intent-store.md'
    if intent_store.exists():
        intent_content = load_file_content(intent_store, max_chars=1500)
        if intent_content.strip():
            context_parts.append(f"## 📌 意图锚点 (务必遵守)\n{intent_content}")

    # 2. 加载程序记忆中的模式
    patterns_file = cwd / 'memory' / 'procedural' / 'patterns.md'
    if patterns_file.exists():
        patterns_content = load_file_content(patterns_file, max_chars=1500)
        if patterns_content.strip():
            context_parts.append(f"## 可复用模式库\n{patterns_content}")

    # 3. 加载当前黑板状态
    blackboard = cwd / 'blackboard' / 'current.md'
    if blackboard.exists():
        blackboard_content = load_file_content(blackboard, max_chars=1000)
        if blackboard_content.strip() and "当前无活跃任务" not in blackboard_content:
            context_parts.append(f"## 当前黑板状态\n{blackboard_content}")

    # 4. 活跃任务摘要
    manifests_dir = cwd / 'manifests'
    if manifests_dir.exists():
        tasks_summary = get_active_tasks_summary(manifests_dir)
        if tasks_summary != "无活跃任务":
            context_parts.append(f"## 活跃任务\n{tasks_summary}")

    # 构建输出
    additional_context = ""
    if context_parts:
        additional_context = "# ICSP 框架上下文\n\n" + "\n\n".join(context_parts)
        additional_context += f"\n\n---\n_上下文加载时间: {datetime.now().isoformat()}_"

    # 构建输出 - SessionStart 使用顶层 systemMessage 字段
    output = {
        "systemMessage": additional_context
    }

    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()

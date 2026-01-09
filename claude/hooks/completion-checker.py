#!/usr/bin/env python3
"""
Stop Hook: 检查任务是否真正完成

触发时机: Claude 准备停止响应时
输入: stop_reason, cwd
输出: decision (block 继续执行 / allow 停止)

功能:
1. 检查活跃任务的 SOP 完成度
2. 验证意图是否被满足
3. 如有未完成项则阻止停止
4. 生成完成度报告
5. 建议是否需要压缩上下文
"""
import json
import sys
import re
from pathlib import Path
from datetime import datetime

# 导入上下文管理工具
hooks_dir = Path(__file__).parent
sys.path.insert(0, str(hooks_dir))

try:
    import context_manager
    estimate_token_usage = context_manager.estimate_token_usage
    generate_compact_suggestion = context_manager.generate_compact_suggestion
    CONTEXT_MANAGER_AVAILABLE = True
except ImportError:
    CONTEXT_MANAGER_AVAILABLE = False
    estimate_token_usage = None
    generate_compact_suggestion = None


def parse_sop_progress(content: str) -> dict:
    """解析 SOP 检查清单进度"""
    # 统计完成和未完成的步骤
    completed = re.findall(r'- \[x\] (.+)', content)
    uncompleted = re.findall(r'- \[ \] (.+)', content)

    return {
        'completed': completed,
        'uncompleted': uncompleted,
        'total': len(completed) + len(uncompleted),
        'progress': len(completed) / (len(completed) + len(uncompleted)) * 100 if (completed or uncompleted) else 100
    }


def check_intent_alignment(cwd: Path) -> dict:
    """检查意图对齐情况"""
    intent_store = cwd / 'memory' / 'working' / 'intent-store.md'
    if not intent_store.exists():
        return {'aligned': True, 'message': '无意图存储'}

    try:
        content = intent_store.read_text(encoding='utf-8')

        # 提取成功标准
        criteria_section = re.search(r'## 成功标准\n([\s\S]*?)(?=\n## |$)', content)
        if not criteria_section:
            return {'aligned': True, 'message': '无成功标准定义'}

        criteria_text = criteria_section.group(1)

        # 统计已满足和未满足的标准
        satisfied = re.findall(r'- \[x\] (.+)', criteria_text)
        unsatisfied = re.findall(r'- \[ \] (.+)', criteria_text)

        if unsatisfied:
            return {
                'aligned': False,
                'message': f'有 {len(unsatisfied)} 个成功标准未满足',
                'unsatisfied': unsatisfied[:3]  # 最多显示3个
            }

        return {'aligned': True, 'message': '所有成功标准已满足'}

    except Exception as e:
        return {'aligned': True, 'message': f'检查失败: {e}'}


def get_active_task_status(cwd: Path) -> dict:
    """获取活跃任务状态"""
    active_dir = cwd / 'manifests' / 'active'
    if not active_dir.exists():
        return {'has_task': False}

    tasks = list(active_dir.glob('*.md'))
    if not tasks:
        return {'has_task': False}

    # 获取最新任务
    latest_task = max(tasks, key=lambda x: x.stat().st_mtime)

    try:
        content = latest_task.read_text(encoding='utf-8')
        progress = parse_sop_progress(content)

        return {
            'has_task': True,
            'task_id': latest_task.stem,
            'progress': progress
        }
    except Exception:
        return {'has_task': False}


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        data = {}

    # 支持两种字段名: stop_reason (Claude Code 实际使用) 和 stopReason (旧格式)
    stop_reason = data.get('stop_reason', data.get('stopReason', ''))
    cwd = Path(data.get('cwd', '.')).resolve()

    issues = []

    # 1. 检查活跃任务的 SOP 完成度
    task_status = get_active_task_status(cwd)

    if task_status.get('has_task'):
        progress = task_status.get('progress', {})
        uncompleted = progress.get('uncompleted', [])

        if uncompleted:
            issues.append({
                'type': 'sop_incomplete',
                'message': f"任务 {task_status['task_id']} 有 {len(uncompleted)} 个步骤未完成",
                'details': uncompleted[:3]  # 最多显示3个
            })

    # 2. 检查意图对齐
    intent_check = check_intent_alignment(cwd)

    if not intent_check.get('aligned'):
        issues.append({
            'type': 'intent_misaligned',
            'message': intent_check['message'],
            'details': intent_check.get('unsatisfied', [])
        })

    # 决定是否允许停止 - 使用官方 Stop hook Schema
    # Stop hook 使用顶层字段: decision, reason, stopReason
    if issues:
        # 构建阻止理由
        reason_parts = []
        for issue in issues:
            reason_parts.append(f"- {issue['message']}")
            if issue.get('details'):
                for detail in issue['details']:
                    reason_parts.append(f"  - {detail[:50]}...")

        reason_text = "任务未完成:\n" + "\n".join(reason_parts)

        output = {
            "decision": "block",
            "reason": reason_text
        }
    else:
        # 允许停止 - 检查是否需要压缩建议
        output = {
            "decision": "approve"
        }

        # 如果任务完成，建议压缩
        if CONTEXT_MANAGER_AVAILABLE:
            try:
                usage_info = estimate_token_usage(cwd)
                if usage_info['should_compact']:
                    suggestion = generate_compact_suggestion(usage_info)
                    if suggestion:
                        # 在允许停止的情况下，通过 stopReason 提供建议
                        output["stopReason"] = f"任务已完成。\n\n{suggestion}\n\n提示: 可以在下次对话开始前执行 /compact 压缩。"
            except Exception:
                pass  # 忽略压缩检查错误

    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()

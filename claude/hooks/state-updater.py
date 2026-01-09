#!/usr/bin/env python3
"""
PreToolUse Hook: 工具调用前更新任务书状态

触发时机: 每次工具调用前
输入: tool_name, tool_input, cwd
输出: permissionDecision (allow/deny), updatedInput

功能:
1. Task 工具调用时更新任务书状态为 in_progress
2. Write/Edit 工具调用前记录操作意图
3. 权限检查 (可扩展)
"""
import json
import sys
import re
from pathlib import Path
from datetime import datetime


def update_task_status(cwd: Path, new_status: str = "in_progress") -> bool:
    """更新活跃任务的状态"""
    active_dir = cwd / 'manifests' / 'active'
    if not active_dir.exists():
        return False

    for task_file in active_dir.glob('*.md'):
        try:
            content = task_file.read_text(encoding='utf-8')

            # 更新状态
            if 'status: pending' in content:
                content = content.replace('status: pending', f'status: {new_status}')

                # 更新时间戳
                now = datetime.now().isoformat()
                if 'updated:' in content:
                    content = re.sub(r'updated: .+', f'updated: {now}', content)

                task_file.write_text(content, encoding='utf-8')
                return True
        except Exception:
            continue

    return False


def log_to_blackboard(cwd: Path, tool_name: str, action: str) -> None:
    """记录操作到黑板"""
    blackboard_dir = cwd / 'blackboard'
    blackboard = blackboard_dir / 'current.md'

    # 确保目录存在
    if not blackboard_dir.exists():
        try:
            blackboard_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            return

    # 如果文件不存在，创建初始内容
    if not blackboard.exists():
        try:
            blackboard.write_text("# ICSP 黑板\n\n## 执行日志\n", encoding='utf-8')
        except Exception:
            return

    try:
        content = blackboard.read_text(encoding='utf-8')

        # 添加操作日志
        log_entry = f"\n### {datetime.now().strftime('%H:%M:%S')} - PreToolUse\n"
        log_entry += f"- 工具: `{tool_name}`\n"
        log_entry += f"- 动作: {action}\n"

        # 找到执行日志部分或追加到末尾
        if "## 执行日志" in content:
            content = content.replace("## 执行日志", f"## 执行日志{log_entry}")
        else:
            content += f"\n\n## 执行日志{log_entry}"

        blackboard.write_text(content, encoding='utf-8')
    except Exception:
        pass


def main():
    try:
        stdin_data = sys.stdin.read()
        data = json.loads(stdin_data) if stdin_data else {}
    except json.JSONDecodeError as e:
        data = {}

    # 支持两种字段名: tool_name (Claude Code 实际使用) 和 toolName (旧格式)
    tool_name = data.get('tool_name', data.get('toolName', ''))
    tool_input = data.get('tool_input', data.get('toolInput', {}))
    cwd = Path(data.get('cwd', '.')).resolve()

    # 默认允许
    decision = "allow"
    reason = None

    # 1. Task 工具调用 - 更新任务状态
    if tool_name == 'Task':
        update_task_status(cwd, "in_progress")
        log_to_blackboard(cwd, tool_name, "启动子任务")

    # 2. Write/Edit 工具 - 记录文件操作
    elif tool_name in ('Write', 'Edit'):
        file_path = tool_input.get('file_path', 'unknown')
        log_to_blackboard(cwd, tool_name, f"操作文件: {file_path}")

    # 3. Bash 工具 - 记录命令执行
    elif tool_name == 'Bash':
        command = tool_input.get('command', '')[:50]  # 截断长命令
        log_to_blackboard(cwd, tool_name, f"执行命令: {command}")

    # 4. 可扩展: 危险操作检查
    # 例如: 阻止删除关键文件
    if tool_name == 'Bash':
        command = tool_input.get('command', '')
        dangerous_patterns = [
            r'rm\s+-rf\s+/',
            r'rm\s+-rf\s+\*',
            r'>\s*/dev/sd',
            r'mkfs\.',
            r'dd\s+if=',
        ]
        for pattern in dangerous_patterns:
            if re.search(pattern, command):
                decision = "deny"
                reason = f"检测到危险命令模式: {pattern}"
                break

    # 构建输出 - Claude Code 官方 schema: 顶层 permissionDecision/permissionDecisionReason
    output = {
        "permissionDecision": decision
    }

    if reason:
        output["permissionDecisionReason"] = reason

    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()

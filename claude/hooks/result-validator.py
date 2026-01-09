#!/usr/bin/env python3
"""
PostToolUse Hook: 工具执行后验证结果并保存日志

触发时机: 每次工具调用完成后
输入: tool_name, tool_result, cwd
输出: decision (block/allow), additionalContext

功能:
1. 检查输出是否包含偷懒标志 (省略号、推卸责任等)
2. 记录执行结果到黑板
3. 更新任务书进度
4. 检查幻觉标志 (可扩展)
"""
import json
import sys
import re
from pathlib import Path
from datetime import datetime

# 可选：上下文估算（用于“完成一个 TODO/SOP 步骤”后提醒是否需要 /compact）
hooks_dir = Path(__file__).parent
sys.path.insert(0, str(hooks_dir))
try:
    import context_manager
    estimate_token_usage = context_manager.estimate_token_usage
    generate_compact_suggestion = context_manager.generate_compact_suggestion
    create_context_snapshot = getattr(context_manager, 'create_context_snapshot', None)
except Exception:
    estimate_token_usage = None
    generate_compact_suggestion = None
    create_context_snapshot = None


# 偷懒模式检测
LAZY_PATTERNS = [
    (r'\.{3,}', '省略号 (...)'),
    (r'省略', '使用"省略"字样'),
    (r'omit', '使用 omit'),
    (r'etc\.', '使用 etc.'),
    (r'以此类推', '使用"以此类推"'),
    (r'你可以自己', '推卸责任给用户'),
    (r'请自行', '推卸责任给用户'),
    (r'留给你', '推卸责任给用户'),
    (r'自己完成', '推卸责任给用户'),
    (r'TODO:\s*$', '空的 TODO'),
    (r'FIXME:\s*$', '空的 FIXME'),
]


def detect_lazy_patterns(text: str) -> list:
    """检测偷懒模式"""
    issues = []
    for pattern, description in LAZY_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            issues.append(description)
    return issues


def log_result_to_blackboard(cwd: Path, tool_name: str, status: str, issues: list = None) -> None:
    """记录执行结果到黑板"""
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

        # 添加结果日志
        log_entry = f"\n### {datetime.now().strftime('%H:%M:%S')} - PostToolUse\n"
        log_entry += f"- 工具: `{tool_name}`\n"
        log_entry += f"- 状态: {status}\n"

        if issues:
            log_entry += f"- 问题: {', '.join(issues)}\n"

        # 追加到执行日志部分
        if "## 执行日志" in content:
            # 在执行日志标题后插入
            parts = content.split("## 执行日志")
            if len(parts) == 2:
                content = parts[0] + "## 执行日志" + log_entry + parts[1]
        else:
            content += f"\n\n## 执行日志{log_entry}"

        blackboard.write_text(content, encoding='utf-8')
    except Exception:
        pass


def update_task_progress(cwd: Path, completed: bool = True) -> tuple[bool, str]:
    """更新任务书中的 SOP 进度

    返回:
      (changed, step_text)
    """
    active_dir = cwd / 'manifests' / 'active'
    if not active_dir.exists():
        return (False, "")

    for task_file in active_dir.glob('*.md'):
        try:
            content = task_file.read_text(encoding='utf-8')

            # 找到第一个未完成的步骤并标记完成
            if completed:
                # 匹配 "- [ ] Step X:" 格式
                match = re.search(r'- \[ \] (Step \d+:.+)', content)
                if match:
                    step_text = match.group(1)
                    now = datetime.now().strftime('%H:%M')
                    content = content.replace(
                        f'- [ ] {step_text}',
                        f'- [x] {step_text} - 完成于 {now}'
                    )

                    # 更新时间戳
                    now_iso = datetime.now().isoformat()
                    content = re.sub(r'updated: .+', f'updated: {now_iso}', content)

                    task_file.write_text(content, encoding='utf-8')
                    return (True, step_text)
            break
        except Exception:
            continue

    return (False, "")


def build_compact_reminder(cwd: Path, data: dict) -> str:
    """根据当前上下文估算，生成压缩提醒文本（给 PostToolUse additionalContext 使用）"""
    if not estimate_token_usage or not generate_compact_suggestion:
        return ""

    transcript_path = data.get('transcript_path', data.get('transcriptPath'))
    tp = Path(transcript_path) if transcript_path else None

    try:
        usage_info = estimate_token_usage(cwd, transcript_path=tp)
    except Exception:
        return ""

    usage_pct = usage_info.get('usage_percent')
    urgency = usage_info.get('urgency')
    tokens = usage_info.get('estimated_tokens')

    if not usage_info.get('should_compact'):
        # 不到阈值就不打扰
        return ""

    suggestion = generate_compact_suggestion(usage_info)
    snapshot_note = ""
    if urgency == 'critical' and callable(create_context_snapshot):
        try:
            sf = create_context_snapshot(cwd)
            snapshot_note = f"\n\n已自动创建上下文快照: `{sf}`"
        except Exception:
            snapshot_note = ""

    return (
        "## 🧠 上下文提醒\n\n"
        f"检测到你刚完成一个 TODO/SOP 步骤，当前上下文使用率约为 **{usage_pct}%**"
        f"（估算 {tokens} tokens，紧急度 {urgency}）。\n\n"
        f"{suggestion.strip()}"
        f"{snapshot_note}"
    )


def main():
    try:
        stdin_data = sys.stdin.read()
        data = json.loads(stdin_data) if stdin_data else {}
    except json.JSONDecodeError as e:
        data = {}

    # 支持两种字段名: tool_name (Claude Code 实际使用) 和 toolName (旧格式)
    tool_name = data.get('tool_name', data.get('toolName', ''))
    tool_result = data.get('tool_result', data.get('toolResult', {}))
    cwd = Path(data.get('cwd', '.')).resolve()

    # 将结果转为字符串进行分析
    result_text = str(tool_result)

    # 检测偷懒模式
    issues = detect_lazy_patterns(result_text)

    # PostToolUse 不能阻止执行，只能提供反馈
    # 根据官方规范，PostToolUse 的 stdout 会添加到上下文
    additional_context = ""

    if issues:
        # 发现偷懒模式 - 添加警告到上下文
        additional_context = f"""
## ⚠️ 质量警告

检测到以下问题，建议修正:

{chr(10).join(f'- {issue}' for issue in issues)}

### 要求
1. 代码必须完整可运行
2. 不得使用省略号或"省略"
3. 不得建议用户自行完成
4. 所有 TODO/FIXME 必须有具体内容
"""
        log_result_to_blackboard(cwd, tool_name, "⚠️ 质量警告", issues)
    else:
        # 正常完成
        log_result_to_blackboard(cwd, tool_name, "✅ 成功")

        # 如果是 Task 工具完成，更新任务进度
        if tool_name == 'Task':
            changed, step_text = update_task_progress(cwd, completed=True)

            # 每完成一个 TODO/SOP 步骤时：提醒是否需要 /compact
            if changed:
                reminder = build_compact_reminder(cwd, data)
                if reminder:
                    additional_context = (additional_context + "\n\n" + reminder).strip()

    # 构建输出 - Claude Code 官方 schema: 顶层 additionalContext
    output = {}
    if additional_context:
        output["additionalContext"] = additional_context

    # 使用 REAL_STDOUT 输出最终结果
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()

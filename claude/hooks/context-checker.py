#!/usr/bin/env python3
"""
PreToolUse Hook: 上下文检查与压缩建议

触发时机: 在每次工具调用前
输入: cwd, tool_name, tool_input
输出: permissionDecision

说明: Claude Code 的 PreToolUse 输出 schema 不支持 additionalContext。
本脚本会把压缩建议写入 blackboard/current.md 的“上下文建议”区域。

功能:
1. 估算当前上下文使用率
2. 在关键节点（任务完成、阶段切换）建议主动压缩
3. 提供快照保存和恢复功能
"""
import json
import sys
from pathlib import Path
from datetime import datetime

# 动态导入工具库
hooks_dir = Path(__file__).parent


try:
    import context_manager
    estimate_token_usage = context_manager.estimate_token_usage
    generate_compact_suggestion = context_manager.generate_compact_suggestion
    create_context_snapshot = context_manager.create_context_snapshot
except ImportError:
    # 如果导入失败，提供降级功能
    def estimate_token_usage(cwd):
        return {'should_compact': False, 'urgency': 'low'}
    def generate_compact_suggestion(info):
        return ""
    def create_context_snapshot(cwd):
        return None


# 触发压缩检查的关键工具
CHECKPOINT_TOOLS = {
    'Edit',   # 编辑文件后可能完成一个步骤
    'Write',  # 写入文件后可能完成一个步骤
    'Task',   # Agent 完成后是好的压缩点
}

# 每 N 次工具调用检查一次（更灵敏）
CHECK_EVERY_N = 3

# 保存计数/上次估算值（避免频繁计算/让触发更智能）
STATE_DIR = hooks_dir / '.state'
STATE_FILE = STATE_DIR / 'context-checker.json'


def _load_state() -> dict:
    try:
        if STATE_FILE.exists():
            return json.loads(STATE_FILE.read_text(encoding='utf-8'))
    except Exception:
        pass
    return {'count': 0, 'last_estimated_tokens': 0, 'last_ts': None}


def _save_state(state: dict) -> None:
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps(state, ensure_ascii=False), encoding='utf-8')
    except Exception:
        pass


def _append_context_advice(cwd: Path, advice: str) -> None:
    """把压缩建议写入黑板，方便用户看到（不影响 hook stdout schema）"""
    blackboard_dir = cwd / 'blackboard'
    blackboard = blackboard_dir / 'current.md'

    try:
        blackboard_dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        return

    if not blackboard.exists():
        try:
            blackboard.write_text("# ICSP 黑板\n\n## 执行日志\n", encoding='utf-8')
        except Exception:
            return

    try:
        content = blackboard.read_text(encoding='utf-8', errors='ignore')
    except Exception:
        return

    header = "## 上下文建议"
    entry = (
        f"\n\n### {datetime.now().strftime('%H:%M:%S')}\n"
        f"{advice.strip()}\n"
    )

    if header in content:
        content = content + entry
    else:
        content = content + f"\n\n{header}" + entry

    try:
        blackboard.write_text(content, encoding='utf-8')
    except Exception:
        return


def should_check_context(tool_name: str, tool_input: dict) -> bool:
    """
    判断是否应该检查上下文

    策略:
    1. 每 5 次工具调用检查一次
    2. 关键工具调用时检查（Edit, Write, Task）
    3. 大型操作后检查（读取大文件、长时间 Bash）
    """
    # 关键工具调用
    if tool_name in CHECKPOINT_TOOLS:
        return True

    return False


def main():
    try:
        stdin_data = sys.stdin.read()
        data = json.loads(stdin_data) if stdin_data else {}
    except json.JSONDecodeError as e:
        data = {}

    cwd = Path(data.get('cwd', '.')).resolve()
    # 支持两种字段名: toolName (旧格式) 和 tool_name (Claude Code 实际使用)
    tool_name = data.get('tool_name', data.get('toolName', ''))
    tool_input = data.get('tool_input', data.get('toolInput', {}))

    # Claude Code 通常会提供 transcript_path，用它提升估算灵敏度
    transcript_path = data.get('transcript_path', data.get('transcriptPath'))
    transcript_path = Path(transcript_path) if transcript_path else None

    # 默认允许（Claude Code 官方 schema: 顶层 permissionDecision）
    output = {
        "permissionDecision": "allow"
    }

    state = _load_state()
    state['count'] = int(state.get('count', 0)) + 1

    # 默认策略：关键工具 + 每 N 次 + 大型 Bash 命令
    periodic_hit = (state['count'] % CHECK_EVERY_N == 0)
    bash_large = False
    if tool_name == 'Bash':
        try:
            cmd = str(tool_input.get('command', ''))
            bash_large = len(cmd) >= 120
        except Exception:
            bash_large = False

    need_check = should_check_context(tool_name, tool_input) or periodic_hit or bash_large

    # 检查是否需要上下文检查
    if need_check:
        usage_info = estimate_token_usage(cwd, transcript_path=transcript_path)

        # 记录 token 增长速度（可用于更灵敏触发）
        last_tokens = int(state.get('last_estimated_tokens') or 0)
        now_tokens = int(usage_info.get('estimated_tokens') or 0)
        delta_tokens = now_tokens - last_tokens
        state['last_estimated_tokens'] = now_tokens
        state['last_ts'] = usage_info.get('timestamp')
        _save_state(state)

        # 注: PreToolUse 的官方输出 schema 不包含 additionalContext。
        # 所以建议写入黑板/日志，避免 stdout schema 不匹配导致 hook error。
        if usage_info.get('should_compact'):
            suggestion = generate_compact_suggestion(usage_info)
            if suggestion:
                advice = (
                    f"- 触发工具: `{tool_name}`\n"
                    f"- 估算 tokens: {usage_info.get('estimated_tokens')}"
                    f"（+{delta_tokens}）\n"
                    f"- 使用率: {usage_info.get('usage_percent')}%"
                    f"，紧急度: {usage_info.get('urgency')}\n"
                    f"\n{suggestion.strip()}"
                )
                _append_context_advice(cwd, advice)

                # critical 时自动创建快照（用于压缩后恢复）
                if usage_info.get('urgency') == 'critical':
                    try:
                        snapshot_file = create_context_snapshot(cwd)
                        _append_context_advice(cwd, f"- 已自动创建上下文快照: `{snapshot_file}`")
                    except Exception as e:
                        pass
    else:
        # 不检查时也更新计数
        _save_state(state)

    print(json.dumps(output, ensure_ascii=False))


if __name__ == '__main__':
    main()

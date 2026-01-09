#!/usr/bin/env python3
"""
上下文管理工具库

提供主动压缩相关的工具函数：
1. 上下文使用率估算
2. 关键信息快照
3. 压缩建议生成
"""
import json
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional


# Token 估算常数
CHARS_PER_TOKEN = 4  # 平均 4 个字符约等于 1 token
MAX_CONTEXT = 200000  # Claude Sonnet 4.5 的上下文窗口


def estimate_token_usage(cwd: Path, transcript_path: Optional[Path] = None) -> Dict[str, Any]:
    """估算当前上下文使用情况"""
    total_chars = 0
    breakdown = {
        'working_md_chars': 0,
        'blackboard_chars': 0,
        'active_tasks_chars': 0,
        'transcript_chars': 0,
    }

    # 1. 估算工作记忆
    working_dir = cwd / 'memory' / 'working'
    if working_dir.exists():
        for file in working_dir.glob('*.md'):
            try:
                n = len(file.read_text(encoding='utf-8', errors='ignore'))
                total_chars += n
                breakdown['working_md_chars'] += n
            except (IOError, OSError):
                pass

    # 2. 估算黑板
    blackboard = cwd / 'blackboard' / 'current.md'
    if blackboard.exists():
        try:
            n = len(blackboard.read_text(encoding='utf-8', errors='ignore'))
            total_chars += n
            breakdown['blackboard_chars'] += n
        except (IOError, OSError):
            pass

    # 3. 估算活跃任务书
    active_dir = cwd / 'manifests' / 'active'
    if active_dir.exists():
        for task in active_dir.glob('*.md'):
            try:
                n = len(task.read_text(encoding='utf-8', errors='ignore'))
                total_chars += n
                breakdown['active_tasks_chars'] += n
            except (IOError, OSError):
                pass

    # 4. 估算本次会话 transcript（Claude Code 会传 transcript_path）
    if transcript_path:
        try:
            tp = Path(transcript_path)
            if tp.exists():
                n = int(tp.stat().st_size)
                total_chars += n
                breakdown['transcript_chars'] += n
        except Exception:
            pass

    estimated_tokens = total_chars // CHARS_PER_TOKEN
    usage_percent = (estimated_tokens / MAX_CONTEXT) * 100
    remaining = MAX_CONTEXT - estimated_tokens

    # 判断是否需要压缩（更灵敏）
    should_compact = usage_percent > 50

    if usage_percent >= 85:
        urgency = 'critical'
    elif usage_percent >= 70:
        urgency = 'high'
    elif usage_percent >= 50:
        urgency = 'medium'
    else:
        urgency = 'low'

    return {
        'estimated_tokens': estimated_tokens,
        'usage_percent': round(usage_percent, 2),
        'remaining_tokens': remaining,
        'should_compact': should_compact,
        'urgency': urgency,
        'timestamp': datetime.now().isoformat(),
        'breakdown': breakdown,
    }


def create_context_snapshot(cwd: Path) -> Path:
    """创建上下文快照"""
    snapshot_dir = cwd / 'memory' / 'working' / '.snapshots'
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    snapshot_file = snapshot_dir / f'snapshot_{timestamp}.json'

    snapshot_data = {
        'timestamp': datetime.now().isoformat(),
        'intent': None,
        'blackboard': None,
        'active_tasks': []
    }

    intent_store = cwd / 'memory' / 'working' / 'intent-store.md'
    if intent_store.exists():
        snapshot_data['intent'] = intent_store.read_text(encoding='utf-8')

    blackboard = cwd / 'blackboard' / 'current.md'
    if blackboard.exists():
        snapshot_data['blackboard'] = blackboard.read_text(encoding='utf-8')

    active_dir = cwd / 'manifests' / 'active'
    if active_dir.exists():
        for task in active_dir.glob('*.md'):
            snapshot_data['active_tasks'].append({
                'filename': task.name,
                'content': task.read_text(encoding='utf-8')
            })

    snapshot_file.write_text(json.dumps(snapshot_data, ensure_ascii=False, indent=2), encoding='utf-8')
    return snapshot_file


def restore_from_snapshot(cwd: Path, snapshot_file: Path) -> bool:
    """从快照恢复上下文（供压缩后手动调用）"""
    try:
        sf = Path(snapshot_file)
        if not sf.exists():
            return False

        snapshot_data = json.loads(sf.read_text(encoding='utf-8', errors='ignore'))

        if snapshot_data.get('intent'):
            intent_store = cwd / 'memory' / 'working' / 'intent-store.md'
            intent_store.write_text(snapshot_data['intent'], encoding='utf-8')

        if snapshot_data.get('blackboard'):
            blackboard = cwd / 'blackboard' / 'current.md'
            blackboard.write_text(snapshot_data['blackboard'], encoding='utf-8')

        active_tasks = snapshot_data.get('active_tasks') or []
        if active_tasks:
            active_dir = cwd / 'manifests' / 'active'
            active_dir.mkdir(parents=True, exist_ok=True)
            for task in active_tasks:
                try:
                    task_file = active_dir / task['filename']
                    task_file.write_text(task['content'], encoding='utf-8')
                except Exception:
                    continue

        return True
    except Exception as e:
        print(f"恢复快照失败: {e}", file=sys.stderr)
        return False


def cleanup_old_snapshots(cwd: Path, keep_latest: int = 3):
    """清理旧快照，只保留最新的 N 个"""
    snapshot_dir = cwd / 'memory' / 'working' / '.snapshots'
    if not snapshot_dir.exists():
        return

    snapshots = sorted(snapshot_dir.glob('snapshot_*.json'), key=lambda x: x.stat().st_mtime, reverse=True)
    for old_snapshot in snapshots[keep_latest:]:
        old_snapshot.unlink()


def generate_compact_suggestion(usage_info: Dict[str, Any]) -> str:
    """生成压缩建议消息"""
    urgency = usage_info['urgency']
    usage_pct = usage_info['usage_percent']
    remaining = usage_info['remaining_tokens']

    if urgency == 'critical':
        return f"""
⚠️ 上下文使用率: {usage_pct}% (剩余 {remaining:,} tokens)
建议立即执行 /compact 压缩，避免上下文溢出。

压缩前会自动保存关键信息快照，压缩后恢复。
"""
    elif urgency == 'high':
        return f"""
⚠️ 上下文使用率: {usage_pct}% (剩余 {remaining:,} tokens)
建议在下一个阶段完成后执行 /compact 压缩。
"""
    elif urgency == 'medium':
        return f"""
ℹ️ 上下文使用率: {usage_pct}% (剩余 {remaining:,} tokens)
可考虑在当前任务完成后压缩，为后续工作腾出空间。
"""
    return ""


if __name__ == '__main__':
    cwd = Path.cwd()
    usage = estimate_token_usage(cwd)
    print(json.dumps(usage, ensure_ascii=False, indent=2))

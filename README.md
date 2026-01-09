<p align="center">
  <h1 align="center">ICSP</h1>
  <p align="center">
    <strong>Intent-Context-Spec-Prompt Agent Framework for Claude Code</strong>
  </p>
  <p align="center">
    <a href="README_en.md">English</a> | <a href="README_zh.md">中文</a>
  </p>
</p>

---

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20Code-Compatible-blue" alt="Claude Code Compatible">
  <img src="https://img.shields.io/badge/Python-3.8+-green" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="MIT License">
</p>

## What is ICSP?

A framework that prevents AI from forgetting goals, skipping steps, and producing lazy outputs during complex coding tasks.

| Problem | Solution |
|---------|----------|
| **Intent Drift** | Persistent storage keeps goals in focus |
| **Lazy Output** | Detects `...`, "TODO", delegation patterns and warns/flags them |
| **Context Overflow** | Smart compression suggestions with snapshots for recovery |
| **Step Skipping** | SOP checklists ensure completion |

## Quick Start

```bash
# 1. Clone
git clone https://github.com/timwhitez/ICSP.git

# 2. Copy to your project
cp -r ICSP/.claude your-project/

# 3. Set permissions (Linux/macOS)
chmod +x your-project/.claude/hooks/*.py

# 4. Start Claude Code
cd your-project && claude

# 5. Initialize ICSP framework (first time only)
/icsp-init

# 6. Run your first task
/icsp-run implement user login feature
```

## Commands

| Command | Purpose |
|---------|---------|
| `/icsp-init` | Initialize ICSP framework (first time setup) |
| `/icsp-run <task>` | Start ICSP workflow |
| `/icsp-status` | View task status |
| `/icsp-memory <keyword>` | Search memory |
| `/icsp-audit` | Trigger quality audit |
| `/icsp-archive` | Archive completed task |

## Documentation

- [English Documentation](README_en.md)
- [中文文档](README_zh.md)

## License

[MIT License](LICENSE) - timwhitez

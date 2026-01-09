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

# 2. Copy `claude` into your project and rename it to `.claude`
# If using from ICSP repo, use `ICSP/claude`; if using this repo, use `./claude`
cp -r ICSP/claude your-project/.claude

# 3. Set permissions (Linux/macOS)
chmod +x your-project/.claude/hooks/*.py

# 4. Start Claude Code
cd your-project && claude

# 5. Initialize ICSP framework (first time only)
/icsp-init

# 6. Run your first task
/icsp-run implement user login feature
```

### Directory Naming
- The directory name in this repository is `claude` to avoid hidden dot-prefixed folders being ignored in some tooling.
- When using it in your own project, copy and rename it to `.claude` (i.e., `your-project/.claude`) to align with Claude Code conventions.
- Do not rename the directory to `.claude` inside this repository; only use the dot prefix in your target project.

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

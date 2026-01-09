# ICSP Agent Execution Framework

[English](README_en.md) | [中文](README_zh.md)

A universal Agent execution framework for Claude Code based on the **ICSP (Intent-Context-Spec-Prompt)** model.

## Core Features

- **Intent Persistence**: Prevents goals from being forgotten during long conversations
- **Multi-Agent Collaboration**: Shares context through blackboard pattern
- **Three-tier Memory System**: Working memory / Episodic memory / Procedural memory
- **Maker-Checker Pattern**: Dual verification ensures output quality
- **Anti-Lazy Detection**: Automatically detects ellipsis, delegation patterns, etc.
- **SOP Tracking**: Ensures complete execution of multi-step tasks

---

## Project Background & Motivation

### Why Do We Need This Framework?

When using AI coding assistants like Claude Code for complex tasks, you may have encountered these problems:

| Problem | Symptom | Impact |
|---------|---------|--------|
| **Intent Drift** | AI forgets initial goals after long conversations, starts doing unrelated things | Task deviation, requires repeated reminders |
| **Lazy Output** | Uses `...` to omit code, says "you can complete the rest yourself" | Incomplete solutions |
| **Context Overflow** | AI performance degrades after long conversations, loses key information | Progress lost, need to restart |
| **Step Skipping** | Multi-step tasks stop halfway or skip critical steps | Incomplete tasks, hidden bugs |
| **Quality Variance** | Same task produces different quality outputs at different times | Hard to trust, requires manual review |

**The ICSP Agent Framework is designed to solve these problems.**

### Core Design Philosophy

```
┌─────────────────────────────────────────────────────────────┐
│                 Traditional AI Conversation Mode             │
│  User → AI → Output → User → AI → Output → ... → Overflow   │
│                    ↓                                         │
│              Intent gradually blurs, quality degrades        │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    ICSP Framework Mode                       │
│  User → [Intent Persist] → [Context Mgmt] → [Spec] → Output │
│              ↓                ↓              ↓               │
│         Always remember   Smart compress   Dual verify       │
└─────────────────────────────────────────────────────────────┘
```

---

## Core Problems Solved

### 1. Intent Drift Problem

**Root Cause**: LLM attention mechanisms dilute as conversation length increases; early user intents may be "forgotten" later.

**Solutions**:
- Immediately write user intent to `intent-store.md` for persistent storage at task start
- Automatically check intent alignment every 3 tool calls
- Embed "intent anchors" in task manifests and blackboard
- Intent information has highest priority during context compression

### 2. Lazy Output Problem

**Root Cause**: Models tend to output incomplete content to save tokens or avoid complexity.

**Solutions**:
- `result-validator.py` detects lazy patterns in real-time
- Detects lazy patterns (`...`, "omit", delegation wording, etc.) and adds warnings (PostToolUse can only provide feedback; it does not hard-block execution)
- Enforces complete, runnable code

### 3. Context Overflow Problem

**Root Cause**: Claude's context window is limited (~200K tokens); performance degrades sharply when exceeded.

**Solutions**:
- `context-checker.py` estimates context usage in real-time
- Tiered warning mechanism (50%/70%/85%)
- Automatic snapshot creation at critical nodes
- Smart compression suggestions + snapshot files to help you restore key context after `/compact`

### 4. Step Skipping Problem

**Root Cause**: Multiple steps in complex tasks are easily skipped or forgotten.

**Solutions**:
- SOP (Standard Operating Procedure) checklists
- Task manifest tracks completion status of each step
- `completion-checker.py` verifies all steps before task ends

### 5. Quality Variance Problem

**Root Cause**: Lack of systematic quality assurance mechanisms.

**Solutions**:
- Maker-Checker dual verification pattern
- `auditor` agent independently reviews output
- Returns for correction if not passed, until standards are met

---

## Theoretical Foundations

### ICSP Model Explained

ICSP stands for **Intent-Context-Spec-Prompt**, representing four key phases for handling complex AI tasks:

```
┌────────────────────────────────────────────────────────────────────┐
│                          ICSP Model                                 │
├────────────┬────────────┬────────────┬────────────────────────────┤
│   Intent   │  Context   │    Spec    │          Prompt            │
│   Layer    │   Layer    │   Layer    │          Layer             │
├────────────┼────────────┼────────────┼────────────────────────────┤
│ • Capture  │ • Retrieve │ • Output   │ • Assemble final prompt    │
│ • Persist  │ • Scan     │ • Quality  │ • Execute with tools       │
│ • Prevent  │ • Build    │ • Behavior │ • Dual verify              │
│   forget   │   context  │ constraints│                            │
└────────────┴────────────┴────────────┴────────────────────────────┘
```

### Why These Four Layers?

| Layer | Problem Solved | Analogy |
|-------|----------------|---------|
| **Intent** | Goal drift, intent forgetting | Project PRD (Requirements Doc) |
| **Context** | Insufficient info, repeated work | Project docs + History |
| **Spec** | Non-standard output, lazy behavior | Acceptance criteria + Code standards |
| **Prompt** | Incomplete execution, step skipping | Development + Code review |

### Key Theoretical Concepts

#### 1. Context Engineering

Traditional prompt engineering focuses on "how to ask", while context engineering focuses on "what information to give AI":

```
Prompt Engineering: Optimize the wording of questions
Context Engineering: Optimize the selection, organization, and timing of information
```

Context engineering practices in this framework:
- **Information Filtering**: Only load task-relevant memories and code
- **Tiered Storage**: L1/L2/L3 three-tier memory, retrieved on demand
- **Active Management**: Monitor context usage, compress when appropriate

#### 2. Agentic Loop

The framework is based on the Observe-Orient-Decide-Act (OODA) loop:

```
        ┌──────────────────────────────────────┐
        │            OODA Loop                  │
        │                                       │
        │   ┌────────┐     ┌────────┐          │
        │   │Observe │────→│ Orient │          │
        │   └────────┘     └────────┘          │
        │        ↑              ↓               │
        │   ┌────────┐     ┌────────┐          │
        │   │  Act   │←────│ Decide │          │
        │   └────────┘     └────────┘          │
        │                                       │
        └──────────────────────────────────────┘
```

- **Observe**: Hook system monitors all tool calls
- **Orient**: Analyze current state, retrieve memories
- **Decide**: Decide next steps based on SOP and specs
- **Act**: Execute tasks, update state

#### 3. Maker-Checker Pattern

Borrowed from the dual review mechanism in the financial industry:

```
Maker (Executor)          Checker (Auditor)
     │                        │
     │   ①Generate output     │
     │──────────────────────→│
     │                        │   ②Independent review
     │   ③Return fix/pass     │
     │←──────────────────────│
     │                        │
```

- **task-executor** agent acts as Maker
- **auditor** agent acts as Checker
- Returns for correction if not passed, until standards are met

#### 4. Blackboard Pattern

Shared state mechanism for multi-agent collaboration:

```
┌────────────────────────────────────────┐
│           Blackboard                    │
│                                        │
│  current_phase: "executing"            │
│  sop_progress: [✓,✓,◯,◯,◯]            │
│  entities: {user, database, ...}       │
│  decisions: ["Use JWT auth", ...]      │
│                                        │
└────────────────────────────────────────┘
       ↑         ↑           ↑
       │         │           │
   ┌───────┐ ┌───────┐ ┌───────┐
   │Intent │ │Context│ │Executor│
   │Router │ │Builder│ │       │
   └───────┘ └───────┘ └───────┘
```

All agents can read/write to the blackboard for state sharing.

---

## System Architecture Deep Dive

### Component Interaction Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              User Layer                                  │
│                                                                         │
│   /icsp-init → /icsp-run → /icsp-status → /icsp-audit → /icsp-archive  │
│                                                                         │
└────────────────────────────────┬────────────────────────────────────────┘
                                 ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                            Command Layer                                 │
│                                                                         │
│   icsp-run.md  ────────→  Dispatch to corresponding Agent              │
│                                                                         │
└────────────────────────────────┬────────────────────────────────────────┘
                                 ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                             Agent Layer                                  │
│                                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │
│  │intent-router │→│context-builder│→│task-executor │→│   auditor   │ │
│  └──────────────┘  └──────────────┘  └──────────────┘  └─────────────┘ │
│                                                                         │
└─────────────────────┬───────────────────────────┬───────────────────────┘
                      ↓                           ↓
┌─────────────────────────────────┐ ┌─────────────────────────────────────┐
│          Memory System          │ │            Hook System              │
│                                 │ │                                     │
│  L1: working/                   │ │  SessionStart → memory-loader.py    │
│      └─ intent-store.md         │ │  PreToolUse  → context-checker.py   │
│      └─ .snapshots/             │ │  PreToolUse  → state-updater.py     │
│  L2: episodic/                  │ │  PostToolUse → result-validator.py  │
│  L3: procedural/                │ │  Stop        → completion-checker.py│
│                                 │ │                                     │
└─────────────────────────────────┘ └─────────────────────────────────────┘
                      ↑                           ↑
                      └───────────────────────────┘
                          Shared: blackboard/current.md
```

### Hook System Details

Hooks are the automation core of the framework, executing automatically at key events in Claude Code:

| Hook | Trigger | Script | Core Function |
|------|---------|--------|---------------|
| **SessionStart** | Session starts | `memory-loader.py` | Load intent store and historical memories |
| **PreToolUse** | Before tool call | `context-checker.py` | Estimate context, suggest compression |
| **PreToolUse** | Before tool call | `state-updater.py` | Update SOP progress, record operations |
| **PostToolUse** | After tool call | `result-validator.py` | Detect lazy patterns, validate output |
| **Stop** | Before stopping | `completion-checker.py` | Check task completion |

### Memory System Details

Three-tier memory corresponds to different information lifecycles:

```
┌────────────────────────────────────────────────────────────────────┐
│                     Memory System Architecture                      │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ L1 Working Memory                          Lifecycle: Session │ │
│  │                                                              │ │
│  │  • intent-store.md    Current task intent, acceptance criteria│ │
│  │  • .snapshots/        Context snapshots before compression   │ │
│  │                                                              │ │
│  │  Purpose: Maintain current task focus, prevent intent drift  │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                              ↓ Archive after task completion       │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ L2 Episodic Memory                        Lifecycle: Permanent│ │
│  │                                                              │ │
│  │  • task-2026-01-01-001.md   Summary + Context + Key decisions│ │
│  │  • task-2026-01-02-001.md   ...                              │ │
│  │                                                              │ │
│  │  Purpose: Provide historical reference, avoid repeating errors│ │
│  └──────────────────────────────────────────────────────────────┘ │
│                              ↓ Extract reusable patterns           │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ L3 Procedural Memory                      Lifecycle: Permanent│ │
│  │                                                              │ │
│  │  • patterns.md        Verified solution patterns             │ │
│  │  • anti-patterns.md   Failure cases to avoid                 │ │
│  │                                                              │ │
│  │  Purpose: Accumulate project knowledge, improve efficiency   │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/timwhitez/ICSP.git

# 2. Copy `claude` into your project and rename it to `.claude`
cp -r ICSP/claude your-project/.claude

# 3. Set permissions (Linux/macOS)
chmod +x your-project/.claude/hooks/*.py

# 4. Start Claude Code
cd your-project && claude

# 5. Initialize ICSP framework (first time use required)
/icsp-init

# 6. Run your first ICSP task
/icsp-run your task description
```

### Directory Naming
- This repository keeps the folder name as `claude` to avoid issues with dot-prefixed hidden directories on platforms like GitHub.
- When using it in your own project, copy and rename it to `.claude` (i.e., `your-project/.claude`) to align with Claude Code conventions.
- Do not rename it to `.claude` inside this repository; only use the dot prefix in your target project.

## System Requirements

- **Claude Code CLI**: Latest version
- **Python 3.8+**: For Hook scripts
- **Operating System**: Linux / macOS / Windows (WSL)

## Directory Structure

```
your-project/
└── .claude/
    ├── commands/           # Custom commands (user entry points)
    │   ├── icsp-init.md    # /icsp-init - Initialize framework
    │   ├── icsp-run.md     # /icsp-run - Start workflow
    │   ├── icsp-status.md  # /icsp-status - View status
    │   ├── icsp-memory.md  # /icsp-memory - Search memory
    │   ├── icsp-audit.md   # /icsp-audit - Trigger audit
    │   └── icsp-archive.md # /icsp-archive - Archive task
    │
    ├── agents/             # Sub Agent definitions
    │   ├── intent-router.md    # Intent recognition
    │   ├── context-builder.md  # Context building
    │   ├── task-executor.md    # Task execution
    │   ├── auditor.md          # Quality audit
    │   └── summarizer.md       # Summary generation
    │
    ├── skills/             # Knowledge skills
    │   ├── context-engineering/
    │   └── spec-engineering/
    │
    ├── hooks/              # Automation scripts
    │   ├── initialize.py
    │   ├── context_manager.py
    │   ├── context-checker.py
    │   ├── memory-loader.py
    │   ├── state-updater.py
    │   ├── result-validator.py
    │   └── completion-checker.py
    │
    └── settings.json       # Hook configuration
```

The following directories are created automatically on first `/icsp-run`:
- `manifests/` - Task manifest storage
- `memory/` - Three-tier memory system
- `blackboard/` - Multi-agent shared state

---

## Complete Workflow Walkthrough

What happens internally when you execute `/icsp-run implement user login feature`?

### Phase 1: Initialization & Intent Capture

```
User: /icsp-run implement user login feature
         │
         ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. SessionStart Hook triggers                                │
│    └→ memory-loader.py executes                             │
│       ├─ Check if memory/working/intent-store.md exists     │
│       ├─ Load historical intent (if unfinished tasks exist) │
│       └─ Read related historical tasks from memory/episodic/ │
└─────────────────────────────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. intent-router Agent starts                                │
│    ├─ Parse user input: "implement user login feature"      │
│    ├─ Identify task type: Feature development               │
│    ├─ Generate initial SOP checklist:                       │
│    │   [◯] Requirements analysis                            │
│    │   [◯] Technical selection                              │
│    │   [◯] Code implementation                              │
│    │   [◯] Test verification                                │
│    │   [◯] Documentation update                             │
│    └─ Write to memory/working/intent-store.md               │
└─────────────────────────────────────────────────────────────┘
```

### Phase 2: Context Building

```
┌─────────────────────────────────────────────────────────────┐
│ 3. context-builder Agent starts                              │
│    ├─ Search related historical tasks in memory/episodic/   │
│    │   └─ Found: task-2025-12-01-auth-feature.md           │
│    ├─ Search memory/procedural/patterns.md                  │
│    │   └─ Found: JWT authentication pattern                 │
│    ├─ Scan project code structure                           │
│    │   └─ Identified: src/auth/, src/middleware/            │
│    └─ Build context summary, write to blackboard/current.md │
└─────────────────────────────────────────────────────────────┘
```

### Phase 3: Task Execution

```
┌─────────────────────────────────────────────────────────────┐
│ 4. task-executor Agent starts                                │
│    │                                                        │
│    │  ┌─────────────────────────────────────────────────┐  │
│    │  │ On each tool call:                               │  │
│    │  │                                                  │  │
│    │  │ PreToolUse Hooks:                                │  │
│    │  │   ├─ context-checker.py                          │  │
│    │  │   │   └─ Estimate context: 45% (normal)          │  │
│    │  │   └─ state-updater.py                            │  │
│    │  │       └─ Update SOP: [✓,◯,◯,◯,◯]                 │  │
│    │  │                                                  │  │
│    │  │ PostToolUse Hooks:                               │  │
│    │  │   └─ result-validator.py                         │  │
│    │  │       └─ Check output for lazy patterns          │  │
│    │  │       └─ If "..." detected → Block and require   │  │
│    │  │          rewrite                                 │  │
│    │  └─────────────────────────────────────────────────┘  │
│    │                                                        │
│    ├─ Create src/auth/login.ts                             │
│    ├─ Create src/middleware/auth.ts                        │
│    ├─ Update src/routes/index.ts                           │
│    └─ Continuously update blackboard/current.md            │
└─────────────────────────────────────────────────────────────┘
```

### Phase 4: Quality Audit

```
┌─────────────────────────────────────────────────────────────┐
│ 5. auditor Agent starts (Checker role)                       │
│    │                                                        │
│    ├─ Read original intent: "implement user login feature"  │
│    ├─ Check acceptance criteria:                            │
│    │   [✓] Has login endpoint                               │
│    │   [✓] Has password verification                        │
│    │   [✓] Has token generation                             │
│    │   [?] Has error handling                               │
│    │                                                        │
│    ├─ If not passed:                                        │
│    │   └─ Return to task-executor for correction           │
│    │                                                        │
│    └─ If passed:                                            │
│        └─ Mark task complete, proceed to archive phase     │
└─────────────────────────────────────────────────────────────┘
```

### Phase 5: Archive & Memory Update

```
┌─────────────────────────────────────────────────────────────┐
│ 6. Stop Hook triggers                                        │
│    └→ completion-checker.py executes                        │
│       ├─ Check SOP completion: [✓,✓,✓,✓,✓] (100%)          │
│       ├─ Check if intent is satisfied                       │
│       └─ Suggest archiving                                  │
└─────────────────────────────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────────────────────┐
│ 7. summarizer Agent starts                                   │
│    ├─ Generate task summary → memory/episodic/task-xxx.md   │
│    ├─ Extract reusable patterns → memory/procedural/patterns│
│    └─ Clean up memory/working/intent-store.md               │
└─────────────────────────────────────────────────────────────┘
```

---

## Getting Started from Zero

This section helps you get started from knowing nothing about this framework.

### Prerequisites

Before starting, make sure you have:

1. **Install Claude Code CLI**
   ```bash
   # Install Claude Code (requires Node.js 18+)
   npm install -g @anthropic-ai/claude-code

   # Verify installation
   claude --version
   ```

2. **Configure Anthropic API Key**
   ```bash
   # Set environment variable
   export ANTHROPIC_API_KEY="your-api-key-here"

   # Or add to ~/.bashrc or ~/.zshrc
   echo 'export ANTHROPIC_API_KEY="your-api-key-here"' >> ~/.bashrc
   ```

3. **Install Python 3.8+** (for Hook scripts)
   ```bash
   python3 --version  # Confirm version >= 3.8
   ```

### Step 1: Get the Framework

```bash
# Method 1: Clone repository
git clone https://github.com/timwhitez/ICSP.git
cd ICSP

# Method 2: Download ZIP (if not using Git)
# Download from GitHub page and extract
```

### Step 2: Deploy to Your Project

**Scenario A: Using in a New Project**

```bash
# 1. Create new project directory
mkdir my-new-project
cd my-new-project

# 2. Run deploy script
chmod +x ../ICSP/.claude/deploy.sh
../ICSP/.claude/deploy.sh .

# 3. Verify deployment
ls -la .claude/  # Should see commands/, agents/, hooks/, settings.json
```

**Scenario B: Integrate into Existing Project**

```bash
# 1. Enter your project directory
cd /path/to/your-existing-project

# 2. Copy necessary files (won't affect existing files)
cp -r /path/to/ICSP/.claude .
cp /path/to/ICSP/CLAUDE.md .

# 3. Set Hook script permissions
chmod +x .claude/hooks/*.py

# 4. Verify
python3 -m py_compile .claude/hooks/*.py  # Check syntax
```

### Step 3: Start Claude Code

```bash
# Enter project directory
cd your-project

# Start Claude Code
claude

# You should see Claude Code interactive interface
```

### Step 4: Initialize Framework (First Time Use)

```bash
# In Claude Code, enter:
/icsp-init

# The framework will:
# - Check and create necessary directories
# - Clear working memory
# - Display framework status
```

### Step 5: Execute Your First Task

```bash
# In Claude Code, enter:
/icsp-run create a simple Hello World API endpoint

# The framework will automatically:
# 1. Capture your intent and persist it
# 2. Analyze project structure
# 3. Execute task step by step
# 4. Perform quality audit
```

### Step 6: Understanding Framework Output

During execution, you'll see output like this:

```
[ICSP] Intent captured: "create a simple Hello World API endpoint"
[ICSP] Building context...
[ICSP] Detected project type: Node.js/Express
[ICSP] SOP progress: [✓,◯,◯,◯]
[ICSP] Creating src/routes/hello.ts...
[ICSP] Context usage: 65%, suggest compression after task completion
[ICSP] SOP progress: [✓,✓,✓,◯]
[ICSP] Quality audit passed
[ICSP] Task complete! Suggest running /compact to compress context
```

### Quick Command Reference

| Command | Purpose | Example |
|---------|---------|---------|
| `/icsp-init` | Initialize ICSP framework | `/icsp-init` |
| `/icsp-run <task>` | Start ICSP workflow | `/icsp-run add user registration` |
| `/icsp-status` | View current task status | `/icsp-status` |
| `/icsp-memory <keyword>` | Search historical memory | `/icsp-memory authentication` |
| `/icsp-audit` | Manually trigger quality audit | `/icsp-audit` |
| `/icsp-archive <taskID>` | Archive completed task | `/icsp-archive task-001` |
| `/compact` | Compress context (built-in) | `/compact` |

### When to Use ICSP?

| Scenario | Use ICSP? | Reason |
|----------|-----------|--------|
| Simple code changes (rename a variable) | No | Direct conversation is enough |
| Complex feature development (user auth) | Yes | Needs multi-step, prevents forgetting |
| Bug fix (clear single issue) | No | Direct conversation is enough |
| Refactoring (multiple files) | Yes | Needs progress tracking |
| Q&A consultation (explain code) | No | Direct conversation is enough |
| Architecture design (needs research) | Yes | Needs to record decisions |

**Rule of thumb**: If the task takes more than 15 minutes or involves 3+ files, use ICSP.

---

## Advanced Tips & Best Practices

### 1. Writing High-Quality Task Descriptions

**Bad description:**
```
/icsp-run fix bug
```

**Good description:**
```
/icsp-run fix login page not submitting on mobile, specifically:
- Click login button has no response on iPhone Safari
- Console shows "TouchEvent undefined" error
- Need to keep desktop behavior unchanged
```

### 2. Leveraging the Memory System

```bash
# Before starting a new task, search related history
/icsp-memory login

# Example output:
# Found 2 related memories:
# 1. task-2025-12-01: JWT auth implementation (relevance: high)
# 2. task-2025-11-15: OAuth integration (relevance: medium)
```

### 3. Actively Managing Context

```bash
# When you see context warning:
# [ICSP] Context usage: 78%

# Execute compression after current phase completes:
/compact

# After compression, you can restore key info from the latest snapshot (intent, SOP progress, etc.)
```

### 4. Task Splitting Strategy

**Not recommended**: Describe all requirements at once
```
/icsp-run create complete e-commerce system including user management, product catalog, shopping cart, orders, payments...
```

**Recommended**: Execute in phases
```
# Phase 1
/icsp-run create user management module including registration, login, profile

# After archiving, Phase 2
/icsp-run create product catalog module with categories, search, detail pages

# And so on...
```

### 5. Custom SOP Templates

Create custom templates in `manifests/templates/`:

```markdown
<!-- manifests/templates/api-development.md -->
---
name: API Development Template
type: api
---

## SOP Checklist
- [ ] Define API spec (OpenAPI/Swagger)
- [ ] Implement business logic
- [ ] Add input validation
- [ ] Write unit tests
- [ ] Add API documentation
- [ ] Performance testing

## Acceptance Criteria
- All tests pass
- Documentation complete
- No security vulnerabilities
```

### 6. Debugging Hook Issues

```bash
# 1. Check if Hooks are configured correctly
cat .claude/settings.json | python3 -m json.tool

# 2. Manually test a single Hook
echo '{"cwd": ".", "tool_name": "Write"}' | python3 .claude/hooks/result-validator.py

# 3. View Hook logs (if enabled)
tail -f /tmp/icsp-hooks.log
```

---

## Usage Guide

### Basic Commands

```bash
# Initialize ICSP framework (required for first time use)
/icsp-init

# Start ICSP workflow for complex tasks
/icsp-run implement user login feature

# View current task status and progress
/icsp-status

# Search related memories and historical experiences
/icsp-memory authentication

# Manually trigger quality audit
/icsp-audit

# Archive completed tasks
/icsp-archive task-2026-01-08-001
```

### Execution Flow

```
User Input
    ↓
┌─────────────┐
│ Phase 1     │ Intent recognition & persistence
│ Intent      │ → intent-store.md
└─────────────┘
    ↓
┌─────────────┐
│ Phase 2     │ Context building
│ Context     │ → Search memory, scan code
└─────────────┘
    ↓
┌─────────────┐
│ Phase 3     │ Spec definition
│ Spec        │ → Set output format and constraints
└─────────────┘
    ↓
┌─────────────┐
│ Phase 4     │ Task execution
│ Prompt      │ → Execute step by step per SOP
└─────────────┘
    ↓
┌─────────────┐
│ Phase 5     │ Quality audit
│ Verify      │ → Maker-Checker verification
└─────────────┘
    ↓
┌─────────────┐
│ Phase 6     │ Archive
│ Archive     │ → Generate memory, update patterns
└─────────────┘
```

## Architecture Overview

### Four-Layer Component Model

| Layer | Component | Responsibility | Trigger Method |
|-------|-----------|----------------|----------------|
| **Command Layer** | icsp-*.md | User interaction entry | `/command` manual trigger |
| **Skill Layer** | SKILL.md | Knowledge injection | Keyword auto-trigger |
| **Agent Layer** | *.md | Task execution | Task tool invocation |
| **Hook Layer** | *.py | Automation control | Event auto-trigger |

### Memory System

| Level | Location | Lifecycle | Purpose |
|-------|----------|-----------|---------|
| **L1 Working** | memory/working/ | Current session | Intent storage, entity snapshots |
| **L2 Episodic** | memory/episodic/ | Permanent | Historical task summaries |
| **L3 Procedural** | memory/procedural/ | Permanent | Reusable patterns |

### Hook Events

| Event | Script | Function |
|-------|--------|----------|
| SessionStart | memory-loader.py | Load intent and memory to context |
| PreToolUse | context-checker.py | **Active compression check**: Estimate context usage, suggest compression timing |
| PreToolUse | state-updater.py | Update task status, record operations |
| PostToolUse | result-validator.py | Detect lazy patterns, validate output |
| Stop | completion-checker.py | Check SOP and intent completion, **suggest compression on task completion** |

## Configuration

### settings.json

```json
{
  "hooks": {
    "SessionStart": [...],
    "PreToolUse": [...],
    "PostToolUse": [...],
    "Stop": [...]
  }
}
```

### Custom Configuration

1. **Modify Hook behavior**: Edit `.claude/hooks/*.py`
2. **Add new commands**: Create `.md` file in `.claude/commands/`
3. **Add new Agents**: Create `.md` file in `.claude/agents/`
4. **Add new Skills**: Create directory and `SKILL.md` in `.claude/skills/`

## Anti-Lazy Mechanism

The framework automatically detects and blocks these patterns:

| Pattern | Detection Rule |
|---------|----------------|
| Ellipsis | `...` |
| Omission markers | "omit", "省略", "etc." |
| Delegation | "you can do it yourself", "left for you" |
| Empty placeholders | "TODO:", "FIXME:" |

When detected, tool execution is blocked and correction is required.

## Active Context Management

The framework implements smart active compression mechanism to avoid context overflow:

### Compression Trigger Strategy

| Usage | Urgency | Trigger Time | Behavior |
|-------|---------|--------------|----------|
| < 50% | low | None | No prompt |
| 50-70% | medium | After task completion | Suggest compression |
| 70-85% | high | Before next phase | Strongly suggest compression |
| >= 85% | critical | Immediately | **Auto-create snapshot**, require immediate compression |

### Compression Workflow

```
Critical node check (Edit/Write/Task)
    ↓
Estimate context usage
    ↓
[Usage > 50%] → Generate compression suggestion
    ↓
[Urgency critical] → Auto-create snapshot
    ↓
Prompt user to execute /compact
    ↓
User executes compression
    ↓
Restore key context from snapshot
    ↓
Delete snapshot file
```

### Snapshot Mechanism

Auto-save before compression:
- **Intent store** (intent-store.md) - Highest priority
- **Blackboard state** (blackboard/current.md)
- **Active task manifests** (manifests/active/*.md)

Snapshot location: `memory/working/.snapshots/snapshot_YYYYMMDD_HHMMSS.json`

## Intent Anti-Forgetting

1. **Persistent storage**: User intent is written to `intent-store.md` immediately
2. **Periodic checks**: Check intent alignment every 3 tool calls
3. **Compression priority**: Intent info has highest priority during compression
4. **Anchor embedding**: Intent anchors embedded in task manifests and blackboard

## FAQ

### Q: Hook scripts not executing?

```bash
# Check permissions
chmod +x .claude/hooks/*.py

# Check Python path
which python3

# Manually test script
echo '{"cwd": "."}' | python3 .claude/hooks/memory-loader.py
```

### Q: Command not found?

Ensure files are in correct locations:
- Project commands: `.claude/commands/`
- Personal commands: `~/.claude/commands/`

### Q: Skill not triggering?

Check SKILL.md frontmatter:
- Must have `name` and `description`
- `description` should contain trigger keywords

### Q: Agent error?

Ensure Agent file format is correct:
```yaml
---
name: agent-name
description: Agent description
tools: Read, Write, Bash
model: sonnet
---
```

## Extension Development

### Adding New Commands

```markdown
---
description: Your command description
argument-hint: [parameter hint]
allowed-tools: Read, Write, Bash
---

# Command Title

Use $ARGUMENTS to get user parameters.

Execution steps...
```

### Adding New Agents

```markdown
---
name: your-agent
description: Agent function description and trigger conditions
tools: Read, Write, Edit, Bash
model: sonnet
---

# Agent Name

You are an xxx expert.

## Input
...

## Output
...

## Execution Steps
1. ...
2. ...
```

### Adding New Skills

```markdown
---
name: your-skill
description: >
  Skill function description.
  Trigger keywords: keyword1, keyword2
allowed-tools: Read, Write
---

# Skill Name

## Usage
...
```

## License

MIT License

## Contributing

Issues and Pull Requests are welcome.

## Acknowledgments

- Anthropic Claude Code Team
- ICSP Model Design Philosophy

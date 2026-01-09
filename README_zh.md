# ICSP Agent 执行框架

[English](README_en.md) | [中文](README_zh.md)

基于 **ICSP (Intent-Context-Spec-Prompt)** 模型的 Claude Code 通用 Agent 执行框架。

## 核心特性

- **意图持久化**: 防止长对话中目的被遗忘
- **多 Agent 协作**: 通过黑板模式共享上下文
- **三级记忆系统**: 工作记忆 / 情景记忆 / 程序记忆
- **Maker-Checker 模式**: 双重验证确保输出质量
- **防偷懒检测**: 自动检测省略号、推卸责任等模式
- **SOP 追踪**: 多步骤任务完整执行保障

---

## 项目背景与动机

### 为什么需要这个框架？

在使用 Claude Code 等 AI 编程助手处理复杂任务时，你可能遇到过这些问题：

| 问题 | 表现 | 影响 |
|------|------|------|
| **意图遗忘** | 长对话后 AI 忘记最初目标，开始做无关的事 | 任务偏离，需要反复提醒 |
| **偷懒输出** | 用 `...` 省略代码，说"你可以自己完成剩余部分" | 得到不完整的解决方案 |
| **上下文溢出** | 对话过长后 AI 表现变差，丢失关键信息 | 前功尽弃，需要重新开始 |
| **步骤遗漏** | 多步骤任务执行到一半就停止或跳过关键步骤 | 任务不完整，隐藏 bug |
| **质量不稳定** | 同样的任务，不同时候输出质量差异大 | 难以信任，需要人工复查 |

**ICSP Agent 框架正是为解决这些问题而设计的。**

### 核心设计理念

```
┌─────────────────────────────────────────────────────────────┐
│                    传统 AI 对话模式                          │
│  用户 → AI → 输出 → 用户 → AI → 输出 → ... → 上下文溢出     │
│                    ↓                                        │
│              意图逐渐模糊，质量下降                           │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    ICSP 框架模式                             │
│  用户 → [意图持久化] → [上下文管理] → [规范约束] → 输出      │
│              ↓              ↓              ↓                │
│         始终记住目标    智能压缩恢复    质量双重验证          │
└─────────────────────────────────────────────────────────────┘
```

---

## 解决的核心问题

### 1. 意图遗忘问题 (Intent Drift)

**问题本质**: LLM 的注意力机制会随着对话长度增加而稀释，早期的用户意图在后期可能被"遗忘"。

**解决方案**:
- 任务开始时立即将用户意图写入 `intent-store.md` 持久化存储
- 每 3 次工具调用自动检查意图对齐
- 在任务书和黑板中嵌入"意图锚点"
- 上下文压缩时意图信息优先级最高

### 2. 偷懒输出问题 (Lazy Output)

**问题本质**: 模型为了节省 token 或避免复杂性，倾向于输出不完整的内容。

**解决方案**:
- `result-validator.py` 实时检测偷懒模式
- 检测到 `...`、"省略"、"你可以自己" 等模式时给出警告与反馈（PostToolUse 只能反馈，不能强制阻断执行）
- 强制要求完整可运行的代码

### 3. 上下文溢出问题 (Context Overflow)

**问题本质**: Claude 的上下文窗口有限（约 200K tokens），超出后性能急剧下降。

**解决方案**:
- `context-checker.py` 实时估算上下文使用率
- 分级预警机制（50%/70%/85%）
- 关键节点自动创建快照
- 智能压缩建议 + 快照文件，便于在执行 `/compact` 后恢复关键上下文

### 4. 步骤遗漏问题 (Step Skipping)

**问题本质**: 复杂任务的多个步骤容易被跳过或遗忘。

**解决方案**:
- SOP（标准操作程序）检查清单
- 任务书追踪每个步骤的完成状态
- `completion-checker.py` 在任务结束前验证所有步骤

### 5. 质量不稳定问题 (Quality Variance)

**问题本质**: 缺乏系统性的质量保证机制。

**解决方案**:
- Maker-Checker 双重验证模式
- `auditor` agent 独立审核输出
- 不通过则返回修正，直到满足标准

---

## 理论基础

### ICSP 模型解析

ICSP 是 **Intent-Context-Spec-Prompt** 的缩写，代表处理复杂 AI 任务的四个关键阶段：

```
┌────────────────────────────────────────────────────────────────────┐
│                         ICSP 模型                                   │
├────────────┬────────────┬────────────┬────────────────────────────┤
│   Intent   │  Context   │    Spec    │          Prompt            │
│   意图层    │  上下文层   │   规范层   │          提示层             │
├────────────┼────────────┼────────────┼────────────────────────────┤
│ • 捕获目标  │ • 检索记忆  │ • 输出格式  │ • 组装最终提示              │
│ • 持久化    │ • 扫描代码  │ • 质量标准  │ • 调用工具执行              │
│ • 防遗忘    │ • 构建背景  │ • 行为约束  │ • 双重验证                  │
└────────────┴────────────┴────────────┴────────────────────────────┘
```

### 为什么是这四层？

| 层 | 解决的问题 | 类比 |
|---|-----------|------|
| **Intent** | 目标漂移、意图遗忘 | 项目 PRD（需求文档） |
| **Context** | 信息不足、重复劳动 | 项目文档 + 历史记录 |
| **Spec** | 输出不规范、偷懒行为 | 验收标准 + 代码规范 |
| **Prompt** | 执行不完整、步骤遗漏 | 开发 + 代码审查 |

### 关键理论概念

#### 1. Context Engineering（上下文工程）

传统提示工程关注"怎么问"，而上下文工程关注"给 AI 什么信息"：

```
Prompt Engineering: 优化问题的措辞
Context Engineering: 优化信息的选择、组织和时机
```

本框架的上下文工程实践：
- **信息筛选**: 只加载任务相关的记忆和代码
- **分级存储**: L1/L2/L3 三级记忆，按需检索
- **主动管理**: 监控上下文使用率，适时压缩

#### 2. Agentic Loop（智能体循环）

框架基于 Observe-Orient-Decide-Act (OODA) 循环：

```
        ┌──────────────────────────────────────┐
        │          OODA 循环                    │
        │                                      │
        │   ┌────────┐     ┌────────┐         │
        │   │Observe │────→│ Orient │         │
        │   │ 观察   │     │ 判断   │         │
        │   └────────┘     └────────┘         │
        │        ↑              ↓              │
        │   ┌────────┐     ┌────────┐         │
        │   │  Act   │←────│ Decide │         │
        │   │ 行动   │     │ 决策   │         │
        │   └────────┘     └────────┘         │
        │                                      │
        └──────────────────────────────────────┘
```

- **Observe**: Hook 系统监控所有工具调用
- **Orient**: 分析当前状态、检索记忆
- **Decide**: 根据 SOP 和规范决定下一步
- **Act**: 执行任务、更新状态

#### 3. Maker-Checker 模式

借鉴金融行业的双重审核机制：

```
Maker (执行者)          Checker (审核者)
     │                        │
     │   ①生成输出            │
     │──────────────────────→│
     │                        │   ②独立审核
     │   ③返回修正/通过       │
     │←──────────────────────│
     │                        │
```

- **task-executor** agent 作为 Maker
- **auditor** agent 作为 Checker
- 不通过则返回修正，直到满足标准

#### 4. 黑板模式（Blackboard Pattern）

多 Agent 协作的共享状态机制：

```
┌────────────────────────────────────────┐
│           Blackboard（黑板）            │
│                                        │
│  current_phase: "执行中"               │
│  sop_progress: [✓,✓,◯,◯,◯]            │
│  entities: {user, database, ...}       │
│  decisions: ["使用JWT认证", ...]        │
│                                        │
└────────────────────────────────────────┘
       ↑         ↑           ↑
       │         │           │
   ┌───────┐ ┌───────┐ ┌───────┐
   │Intent │ │Context│ │Executor│
   │Router │ │Builder│ │       │
   └───────┘ └───────┘ └───────┘
```

所有 Agent 可读写黑板，实现状态共享。

---

## 系统架构深度解析

### 组件交互全景图

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              用户层                                      │
│                                                                         │
│   /icsp-init → /icsp-run → /icsp-status → /icsp-audit → /icsp-archive  │
│                                                                         │
└────────────────────────────────┬────────────────────────────────────────┘
                                 ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                            Command 层                                    │
│                                                                         │
│   icsp-run.md  ────────→  分发到对应的 Agent                            │
│                                                                         │
└────────────────────────────────┬────────────────────────────────────────┘
                                 ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                             Agent 层                                     │
│                                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │
│  │intent-router │→│context-builder│→│task-executor │→│   auditor   │ │
│  │   意图路由    │  │  上下文构建   │  │   任务执行    │  │   质量审核   │ │
│  └──────────────┘  └──────────────┘  └──────────────┘  └─────────────┘ │
│                                                                         │
└─────────────────────┬───────────────────────────┬───────────────────────┘
                      ↓                           ↓
┌─────────────────────────────────┐ ┌─────────────────────────────────────┐
│          Memory 系统             │ │            Hook 系统                │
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
                          共享: blackboard/current.md
```

### Hook 系统详解

Hook 是框架的自动化核心，在 Claude Code 的关键事件点自动执行：

| Hook | 触发时机 | 脚本 | 核心功能 |
|------|---------|------|---------|
| **SessionStart** | 会话开始时 | `memory-loader.py` | 加载意图存储和历史记忆 |
| **PreToolUse** | 工具调用前 | `context-checker.py` | 估算上下文，建议压缩 |
| **PreToolUse** | 工具调用前 | `state-updater.py` | 更新 SOP 进度，记录操作 |
| **PostToolUse** | 工具调用后 | `result-validator.py` | 检测偷懒模式，验证输出 |
| **Stop** | 停止前 | `completion-checker.py` | 检查任务完成度 |

### 记忆系统详解

三级记忆对应不同的信息生命周期：

```
┌────────────────────────────────────────────────────────────────────┐
│                        记忆系统架构                                 │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ L1 工作记忆 (Working Memory)                    生命周期: 会话 │ │
│  │                                                              │ │
│  │  • intent-store.md    当前任务意图、验收标准                  │ │
│  │  • .snapshots/        压缩前的上下文快照                      │ │
│  │                                                              │ │
│  │  作用: 保持当前任务焦点，防止意图遗忘                         │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                              ↓ 任务完成后归档                       │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ L2 情景记忆 (Episodic Memory)                   生命周期: 永久 │ │
│  │                                                              │ │
│  │  • task-2026-01-01-001.md   任务摘要 + 上下文 + 关键决策      │ │
│  │  • task-2026-01-02-001.md   ...                              │ │
│  │                                                              │ │
│  │  作用: 提供历史参考，避免重复错误                             │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                              ↓ 提取可复用模式                       │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │ L3 程序记忆 (Procedural Memory)                 生命周期: 永久 │ │
│  │                                                              │ │
│  │  • patterns.md        经过验证的解决方案模式                  │ │
│  │  • anti-patterns.md   失败案例，避免重蹈覆辙                  │ │
│  │                                                              │ │
│  │  作用: 积累项目知识，提升长期效率                             │ │
│  └──────────────────────────────────────────────────────────────┘ │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

---

## 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/timwhitez/ICSP.git

# 2. 将仓库中的 `claude` 复制到你的项目，并重命名为 `.claude`
# 如果你是从 ICSP 仓库使用，请用 `ICSP/claude`；若在当前仓库中，使用 `./claude`
cp -r ICSP/claude your-project/.claude

# 3. 设置权限 (Linux/macOS)
chmod +x your-project/.claude/hooks/*.py

# 4. 启动 Claude Code
cd your-project && claude

# 5. 初始化 ICSP 框架（首次使用必须执行）
/icsp-init

# 6. 运行你的第一个任务
/icsp-run 你的任务描述
```

### 目录命名说明
- 本仓库保留目录名为 `claude`，避免以点开头的隐藏目录在 GitHub 等平台同步异常。
- 使用时请在你的项目中复制并重命名为 `.claude`（即 `your-project/.claude`），以符合 Claude Code 的约定。
- 不要在本仓库中直接改为 `.claude`；仅在你的目标项目中使用点前缀即可。

## 系统要求

- **Claude Code CLI**: 最新版本
- **Python 3.8+**: 用于 Hook 脚本
- **操作系统**: Linux / macOS / Windows (WSL)

## 目录结构

```
your-project/
└── .claude/
    ├── commands/           # 自定义命令 (用户入口)
    │   ├── icsp-init.md    # /icsp-init - 初始化框架
    │   ├── icsp-run.md     # /icsp-run - 启动工作流
    │   ├── icsp-status.md  # /icsp-status - 查看状态
    │   ├── icsp-memory.md  # /icsp-memory - 检索记忆
    │   ├── icsp-audit.md   # /icsp-audit - 触发审核
    │   └── icsp-archive.md # /icsp-archive - 归档任务
    │
    ├── agents/             # Sub Agent 定义
    │   ├── intent-router.md
    │   ├── context-builder.md
    │   ├── task-executor.md
    │   ├── auditor.md
    │   └── summarizer.md
    │
    ├── skills/             # 知识技能
    │   ├── context-engineering/
    │   └── spec-engineering/
    │
    ├── hooks/              # 自动化脚本
    │   ├── initialize.py
    │   ├── context_manager.py
    │   ├── context-checker.py
    │   ├── memory-loader.py
    │   ├── state-updater.py
    │   ├── result-validator.py
    │   └── completion-checker.py
    │
    └── settings.json       # Hook 配置
```

以下目录在首次运行 `/icsp-init` 时自动创建：
- `manifests/` - 任务书存储
- `memory/` - 三级记忆系统
- `blackboard/` - 多 Agent 共享状态

---

## 完整工作流程详解

当你执行 `/icsp-run 实现用户登录功能` 时，框架内部发生了什么？

### 阶段 1: 初始化与意图捕获

```
用户: /icsp-run 实现用户登录功能
         │
         ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. SessionStart Hook 触发                                   │
│    └→ memory-loader.py 执行                                 │
│       ├─ 检查 memory/working/intent-store.md 是否存在       │
│       ├─ 加载历史意图（如果有未完成任务）                     │
│       └─ 读取 memory/episodic/ 中的相关历史任务               │
└─────────────────────────────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. intent-router Agent 启动                                 │
│    ├─ 解析用户输入："实现用户登录功能"                        │
│    ├─ 识别任务类型：功能开发                                  │
│    ├─ 生成初始 SOP 检查清单：                                │
│    │   [◯] 需求分析                                         │
│    │   [◯] 技术选型                                         │
│    │   [◯] 代码实现                                         │
│    │   [◯] 测试验证                                         │
│    │   [◯] 文档更新                                         │
│    └─ 写入 memory/working/intent-store.md                   │
└─────────────────────────────────────────────────────────────┘
```

### 阶段 2: 上下文构建

```
┌─────────────────────────────────────────────────────────────┐
│ 3. context-builder Agent 启动                               │
│    ├─ 检索 memory/episodic/ 中的相关历史任务                  │
│    │   └─ 找到: task-2025-12-01-认证功能.md                  │
│    ├─ 检索 memory/procedural/patterns.md                    │
│    │   └─ 找到: JWT 认证模式                                 │
│    ├─ 扫描项目代码结构                                        │
│    │   └─ 识别: src/auth/, src/middleware/                  │
│    └─ 构建上下文摘要写入 blackboard/current.md               │
└─────────────────────────────────────────────────────────────┘
```

**此时 blackboard/current.md 内容示例:**

```markdown
## 当前状态
- phase: context_building
- sop_progress: [◯,◯,◯,◯,◯]
- intent_anchor: "实现用户登录功能"

## 相关上下文
### 历史经验
- 之前实现过 JWT 认证，使用了 jsonwebtoken 库

### 代码结构
- 认证相关: src/auth/
- 中间件: src/middleware/

### 技术决策
- (待定)
```

### 阶段 3: 任务执行

```
┌─────────────────────────────────────────────────────────────┐
│ 4. task-executor Agent 启动                                 │
│    │                                                        │
│    │  ┌─────────────────────────────────────────────────┐  │
│    │  │ 每次工具调用时:                                   │  │
│    │  │                                                  │  │
│    │  │ PreToolUse Hooks:                                │  │
│    │  │   ├─ context-checker.py                          │  │
│    │  │   │   └─ 估算上下文: 45% (正常)                   │  │
│    │  │   └─ state-updater.py                            │  │
│    │  │       └─ 更新 SOP: [✓,◯,◯,◯,◯]                   │  │
│    │  │                                                  │  │
│    │  │ PostToolUse Hooks:                               │  │
│    │  │   └─ result-validator.py                         │  │
│    │  │       └─ 检查输出是否包含偷懒模式                  │  │
│    │  │       └─ 如果检测到 "..." → 阻止并要求重写        │  │
│    │  └─────────────────────────────────────────────────┘  │
│    │                                                        │
│    ├─ 创建 src/auth/login.ts                               │
│    ├─ 创建 src/middleware/auth.ts                          │
│    ├─ 更新 src/routes/index.ts                             │
│    └─ 执行过程中持续更新 blackboard/current.md              │
└─────────────────────────────────────────────────────────────┘
```

### 阶段 4: 质量审核

```
┌─────────────────────────────────────────────────────────────┐
│ 5. auditor Agent 启动 (Checker 角色)                        │
│    │                                                        │
│    ├─ 读取原始意图: "实现用户登录功能"                        │
│    ├─ 检查验收标准:                                          │
│    │   [✓] 是否有登录接口                                    │
│    │   [✓] 是否有密码验证                                    │
│    │   [✓] 是否有 token 生成                                 │
│    │   [?] 是否有错误处理                                    │
│    │                                                        │
│    ├─ 如果不通过:                                            │
│    │   └─ 返回给 task-executor 修正                         │
│    │                                                        │
│    └─ 如果通过:                                              │
│        └─ 标记任务完成，进入归档阶段                          │
└─────────────────────────────────────────────────────────────┘
```

### 阶段 5: 归档与记忆更新

```
┌─────────────────────────────────────────────────────────────┐
│ 6. Stop Hook 触发                                           │
│    └→ completion-checker.py 执行                            │
│       ├─ 检查 SOP 完成度: [✓,✓,✓,✓,✓] (100%)               │
│       ├─ 检查意图是否满足                                    │
│       └─ 建议归档                                            │
└─────────────────────────────────────────────────────────────┘
         │
         ↓
┌─────────────────────────────────────────────────────────────┐
│ 7. summarizer Agent 启动                                    │
│    ├─ 生成任务摘要 → memory/episodic/task-2026-01-09-001.md │
│    ├─ 提取可复用模式 → memory/procedural/patterns.md        │
│    └─ 清理 memory/working/intent-store.md                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 从零开始使用指南

本节帮助你从完全不了解本框架开始，一步步上手使用。

### 前置条件

在开始之前，请确保你已经：

1. **安装 Claude Code CLI**
   ```bash
   # 安装 Claude Code (需要 Node.js 18+)
   npm install -g @anthropic-ai/claude-code

   # 验证安装
   claude --version
   ```

2. **配置 Anthropic API Key**
   ```bash
   # 设置环境变量
   export ANTHROPIC_API_KEY="your-api-key-here"

   # 或在 ~/.bashrc 或 ~/.zshrc 中添加
   echo 'export ANTHROPIC_API_KEY="your-api-key-here"' >> ~/.bashrc
   ```

3. **安装 Python 3.8+**（用于 Hook 脚本）
   ```bash
   python3 --version  # 确认版本 >= 3.8
   ```

### 第一步：获取框架

```bash
# 方式 1: 克隆仓库
git clone https://github.com/timwhitez/ICSP.git
cd ICSP

# 方式 2: 下载 ZIP（如果不使用 Git）
# 从 GitHub 页面下载并解压
```

### 第二步：部署到你的项目

**场景 A: 在新项目中使用**

```bash
# 1. 创建新项目目录
mkdir my-new-project
cd my-new-project

# 2. 运行部署脚本
chmod +x ../ICSP/.claude/deploy.sh
../ICSP/.claude/deploy.sh .

# 3. 验证部署
ls -la .claude/  # 应该看到 commands/, agents/, hooks/, settings.json
```

**场景 B: 集成到现有项目**

```bash
# 1. 进入你的项目目录
cd /path/to/your-existing-project

# 2. 复制必要文件（不会影响现有文件）
cp -r /path/to/ICSP/.claude .
cp /path/to/ICSP/CLAUDE.md .

# 3. 设置 Hook 脚本权限
chmod +x .claude/hooks/*.py

# 4. 验证
python3 -m py_compile .claude/hooks/*.py  # 检查语法
```

### 第三步：启动 Claude Code

```bash
# 进入项目目录
cd your-project

# 启动 Claude Code
claude

# 你应该看到 Claude Code 的交互界面
# 如果是首次在该项目运行，会自动初始化框架目录
```

### 第四步：执行你的第一个任务

```bash
# 在 Claude Code 中输入:
/icsp-run 创建一个简单的 Hello World API 接口

# 框架会自动:
# 1. 捕获你的意图并持久化
# 2. 分析项目结构
# 3. 逐步执行任务
# 4. 进行质量审核
```

### 第五步：理解框架输出

在执行过程中，你会看到类似的输出：

```
[ICSP] 意图已捕获: "创建一个简单的 Hello World API 接口"
[ICSP] 上下文构建中...
[ICSP] 检测到项目类型: Node.js/Express
[ICSP] SOP 进度: [✓,◯,◯,◯]
[ICSP] 正在创建 src/routes/hello.ts...
[ICSP] ⚠️ 上下文使用率: 65%，任务完成后建议压缩
[ICSP] SOP 进度: [✓,✓,✓,◯]
[ICSP] 质量审核通过
[ICSP] 任务完成！建议执行 /compact 压缩上下文
```

### 常用命令速查表

| 命令 | 用途 | 示例 |
|------|------|------|
| `/icsp-init` | 初始化 ICSP 框架环境 | `/icsp-init` |
| `/icsp-run <任务>` | 启动 ICSP 工作流 | `/icsp-run 添加用户注册功能` |
| `/icsp-status` | 查看当前任务状态 | `/icsp-status` |
| `/icsp-memory <关键词>` | 检索历史记忆 | `/icsp-memory 认证` |
| `/icsp-audit` | 手动触发质量审核 | `/icsp-audit` |
| `/icsp-archive <任务ID>` | 归档已完成任务 | `/icsp-archive task-001` |
| `/compact` | 压缩上下文（内置命令） | `/compact` |

### 什么时候使用 ICSP？

| 场景 | 是否使用 ICSP | 原因 |
|------|---------------|------|
| 简单的代码修改（改个变量名） | ❌ | 直接对话即可 |
| 复杂功能开发（用户认证） | ✅ | 需要多步骤、防遗忘 |
| Bug 修复（明确的单一问题） | ❌ | 直接对话即可 |
| 重构（涉及多个文件） | ✅ | 需要追踪进度 |
| 问答咨询（解释代码） | ❌ | 直接对话即可 |
| 架构设计（需要调研和决策） | ✅ | 需要记录决策过程 |

**经验法则**: 如果任务需要超过 15 分钟或涉及 3+ 个文件，使用 ICSP。

---

## 进阶技巧与最佳实践

### 1. 编写高质量的任务描述

**差的描述:**
```
/icsp-run 修复 bug
```

**好的描述:**
```
/icsp-run 修复登录页面在移动端无法提交的问题，具体表现：
- 在 iPhone Safari 上点击登录按钮无响应
- 控制台显示 "TouchEvent undefined" 错误
- 需要保持桌面端行为不变
```

### 2. 利用记忆系统

```bash
# 在开始新任务前，检索相关历史
/icsp-memory 登录

# 输出示例:
# 找到 2 条相关记忆:
# 1. task-2025-12-01: JWT 认证实现 (相关度: 高)
# 2. task-2025-11-15: OAuth 集成 (相关度: 中)
```

### 3. 主动管理上下文

```bash
# 当看到上下文预警时:
# [ICSP] ⚠️ 上下文使用率: 78%

# 在当前阶段完成后执行压缩:
/compact

# 压缩后可通过最新快照恢复关键信息（意图、SOP 进度等）
```

### 4. 任务拆分策略

**不推荐**: 一次性描述所有需求
```
/icsp-run 创建完整的电商系统，包括用户管理、商品目录、购物车、订单、支付...
```

**推荐**: 分阶段执行
```
# 第一阶段
/icsp-run 创建用户管理模块，包括注册、登录、个人信息

# 归档后，第二阶段
/icsp-run 创建商品目录模块，支持分类、搜索、详情页

# 以此类推...
```

### 5. 自定义 SOP 模板

在 `manifests/templates/` 中创建自定义模板：

```markdown
<!-- manifests/templates/api-development.md -->
---
name: API 开发模板
type: api
---

## SOP 检查清单
- [ ] 定义接口规范 (OpenAPI/Swagger)
- [ ] 实现业务逻辑
- [ ] 添加输入验证
- [ ] 编写单元测试
- [ ] 添加 API 文档
- [ ] 性能测试

## 验收标准
- 所有测试通过
- 文档完整
- 无安全漏洞
```

### 6. 调试 Hook 问题

```bash
# 1. 检查 Hook 是否正确配置
cat .claude/settings.json | python3 -m json.tool

# 2. 手动测试单个 Hook
echo '{"cwd": ".", "tool_name": "Write"}' | python3 .claude/hooks/result-validator.py

# 3. 查看 Hook 日志（如果启用）
tail -f /tmp/icsp-hooks.log
```

---

## 使用指南

### 基本命令

```bash
# 初始化 ICSP 框架（首次使用必须执行）
/icsp-init

# 启动 ICSP 工作流执行复杂任务
/icsp-run 实现用户登录功能

# 查看当前任务状态和进度
/icsp-status

# 检索相关记忆和历史经验
/icsp-memory 认证

# 手动触发质量审核
/icsp-audit

# 归档已完成的任务
/icsp-archive task-2026-01-08-001
```

### 执行流程

```
用户输入
    ↓
┌─────────────┐
│ Phase 1     │ 意图识别与持久化
│ Intent      │ → intent-store.md
└─────────────┘
    ↓
┌─────────────┐
│ Phase 2     │ 上下文构建
│ Context     │ → 检索记忆、扫描代码
└─────────────┘
    ↓
┌─────────────┐
│ Phase 3     │ 规范定义
│ Spec        │ → 设置输出格式和约束
└─────────────┘
    ↓
┌─────────────┐
│ Phase 4     │ 任务执行
│ Prompt      │ → 按 SOP 逐步执行
└─────────────┘
    ↓
┌─────────────┐
│ Phase 5     │ 质量审核
│ Verify      │ → Maker-Checker 验证
└─────────────┘
    ↓
┌─────────────┐
│ Phase 6     │ 归档
│ Archive     │ → 生成记忆、更新模式
└─────────────┘
```

## 架构说明

### 四层组件模型

| 层 | 组件 | 职责 | 触发方式 |
|---|------|-----|---------|
| **Command 层** | icsp-*.md | 用户交互入口 | `/command` 手动触发 |
| **Skill 层** | SKILL.md | 知识注入 | 关键词自动触发 |
| **Agent 层** | *.md | 任务执行 | Task 工具调用 |
| **Hook 层** | *.py | 自动化控制 | 事件自动触发 |

### 记忆系统

| 级别 | 位置 | 生命周期 | 用途 |
|------|------|---------|------|
| **L1 工作记忆** | memory/working/ | 当前会话 | 意图存储、实体快照 |
| **L2 情景记忆** | memory/episodic/ | 永久 | 历史任务摘要 |
| **L3 程序记忆** | memory/procedural/ | 永久 | 可复用模式 |

### Hook 事件

| 事件 | 脚本 | 功能 |
|------|------|-----|
| SessionStart | memory-loader.py | 加载意图和记忆到上下文 |
| PreToolUse | context-checker.py | **主动压缩检查**：估算上下文使用率，建议压缩时机 |
| PreToolUse | state-updater.py | 更新任务状态、记录操作 |
| PostToolUse | result-validator.py | 检测偷懒模式、验证输出 |
| Stop | completion-checker.py | 检查 SOP 和意图完成度，**任务完成时建议压缩** |

## 配置说明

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

### 自定义配置

1. **修改 Hook 行为**: 编辑 `.claude/hooks/*.py`
2. **添加新命令**: 在 `.claude/commands/` 创建 `.md` 文件
3. **添加新 Agent**: 在 `.claude/agents/` 创建 `.md` 文件
4. **添加新 Skill**: 在 `.claude/skills/` 创建目录和 `SKILL.md`

## 防偷懒机制

框架自动检测以下模式并阻止：

| 模式 | 检测规则 |
|------|---------|
| 省略号 | `...` |
| 省略标记 | "省略"、"omit"、"etc." |
| 推卸责任 | "你可以自己"、"请自行"、"留给你" |
| 空占位符 | "TODO:"、"FIXME:" |

检测到时会阻止工具执行并要求修正。

## 主动上下文管理

框架实现了智能的主动压缩机制，避免上下文溢出：

### 压缩触发策略

| 使用率 | 紧急程度 | 触发时机 | 行为 |
|--------|---------|---------|------|
| < 50% | low | 无 | 无提示 |
| 50-70% | medium | 任务完成后 | 建议压缩 |
| 70-85% | high | 下一阶段前 | 强烈建议压缩 |
| ≥ 85% | critical | 立即 | **自动创建快照**，要求立即压缩 |

### 压缩工作流

```
关键节点检查 (Edit/Write/Task)
    ↓
估算上下文使用率
    ↓
[使用率 > 50%] → 生成压缩建议
    ↓
[紧急程度 critical] → 自动创建快照
    ↓
提示用户执行 /compact
    ↓
用户执行压缩
    ↓
从快照恢复关键上下文
    ↓
删除快照文件
```

### 快照机制

压缩前自动保存：
- **意图存储** (intent-store.md) - 最高优先级
- **黑板状态** (blackboard/current.md)
- **活跃任务书** (manifests/active/*.md)

快照位置: `memory/working/.snapshots/snapshot_YYYYMMDD_HHMMSS.json`

### 使用方式

框架会在以下时机自动提示：

1. **工具调用前** (PreToolUse Hook)
   - 检查上下文使用率
   - 在关键工具 (Edit/Write/Task) 调用时触发
   - 显示压缩建议

2. **任务完成时** (Stop Hook)
   - 检查意图完成度
   - 如果任务已完成且上下文使用率 > 50%，建议压缩
   - 为下一个任务腾出空间

**示例提示:**
```
⚠️ 上下文使用率: 78% (剩余 44,000 tokens)
建议在下一个阶段完成后执行 /compact 压缩。
```

用户只需根据提示执行 `/compact` 命令即可。

## 意图防遗忘

1. **持久化存储**: 用户意图第一时间写入 `intent-store.md`
2. **定期检查**: 每 3 次工具调用检查意图对齐
3. **压缩优先**: 上下文压缩时意图信息优先级最高
4. **锚点嵌入**: 任务书和黑板中嵌入意图锚点

## 常见问题

### Q: Hook 脚本不执行？

```bash
# 检查权限
chmod +x .claude/hooks/*.py

# 检查 Python 路径
which python3

# 手动测试脚本
echo '{"cwd": "."}' | python3 .claude/hooks/memory-loader.py
```

### Q: 命令找不到？

确保文件在正确位置：
- 项目命令: `.claude/commands/`
- 个人命令: `~/.claude/commands/`

### Q: Skill 不触发？

检查 SKILL.md 的 frontmatter：
- 必须有 `name` 和 `description`
- `description` 中包含触发关键词

### Q: Agent 报错？

确保 Agent 文件格式正确：
```yaml
---
name: agent-name
description: Agent 描述
tools: Read, Write, Bash
model: sonnet
---
```

## 扩展开发

### 添加新命令

```markdown
---
description: 你的命令描述
argument-hint: [参数提示]
allowed-tools: Read, Write, Bash
---

# 命令标题

使用 $ARGUMENTS 获取用户参数。

执行步骤...
```

### 添加新 Agent

```markdown
---
name: your-agent
description: Agent 功能描述和触发条件
tools: Read, Write, Edit, Bash
model: sonnet
---

# Agent 名称

你是 xxx 专家。

## 输入
...

## 输出
...

## 执行步骤
1. ...
2. ...
```

### 添加新 Skill

```markdown
---
name: your-skill
description: >
  Skill 功能描述。
  触发关键词: keyword1, keyword2
allowed-tools: Read, Write
---

# Skill 名称

## 使用方法
...
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request。

## 致谢

- Anthropic Claude Code 团队
- ICSP 模型设计理念

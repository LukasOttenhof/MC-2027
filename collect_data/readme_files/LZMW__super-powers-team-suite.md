# Super Powers Team Suite

> 给 Claude Code 配一支 AI 开发团队——设计挖掘、设计审问、代码实现全自动完成

---

## 这是什么

一套 Claude Code 的 Agent 团队套件。用协调器 Skill 启动，协调器自动调度多位专家 Agent 协作完成任务。不是单个 AI 对话，而是一支有分工、有协作、有质量门控的虚拟开发团队。

三支团队覆盖软件开发全流程：

```
DM (设计挖掘) → DI (设计审问) → DG (开发实现)
Stage 1-7       Phase 0-12        Gate 0-8
```

所有团队共用**黑板模式（文件夹组 v4.0）**进行专家间状态同步，事件总线解耦通信，INDEX 导航实现按需读取。比链式传递省 50%+ Token。

---

## 三支团队

### DM — Design-Miner（设计挖掘）v6.1

**从参考项目源码中挖掘设计智慧**。10 位专家并行跑三条分析轨道，输出结构化设计资产给 DI 团队。

| 轨道 | 专家 | 产出 |
|------|------|------|
| 架构 | A(模式识别)→B(批判审视)→C(抽象原则) | 15 种 GoF + SOLID + 抽象原则 |
| UX | D(交互)∥E(感知)∥F(情感) | 体感→代码映射 + 状态覆盖 + 情感容错 |
| 元方法论 | G(跨域解构)→H(体系构建)→I(原则蒸馏) | 跨域模式 + 方法论工具箱 + 反模式 |

J(汇总专家) 整合全部黑板为下游可消费的文件夹组产出。

### DI — Design-Interrogator（设计审问官）v4.0

**从零设计新项目**。8 位专家双轨道并行——架构轨道遍历决策树、逐条拷问；UX/UI 轨道研究用户、设计交互、压测视觉。最终 strategist 编译为 DG 可直接消费的规格文档。

K(冲突审查专家) 检测跨 gen 决策不一致——「第一次 run 定 S 弯，第十次改走直线」必被发现。

### DG — Dev-Genius（开发天才）v3.3

**读取 DI 设计规格，按八道门控完成开发**。7 位专家串行执行，每道门不过不许往下走。纯数字 Gate 编号=严格串行，无并行 Gate。

```
Gate 0: F(开发前源码扫描)
Gate 1: Planner(任务分解)
Gate 2: Architect(三级响应：完整架构/影响评估/架构签批)
Gate 3: L(文档校验——Planner↔Architect 一致性)
Gate 4: Developer(TDD: RED→GREEN→REFACTOR)
Gate 5: QA Tester(验收验证，证据驱动)
Gate 6: Analyst(Karpathy四原则 + OWASP审查)
Gate 7: F(开发后重扫描 + 差异报告)
Gate 8: Coordinator(汇总交付)
```

F(源码状态分析师) 是唯一运行两次的专家——Gate 0 拍基准快照，Gate 7 拍结果快照，diff = 净产出。

---

## ⚠️ 安装前必须：MCP 服务器

三支团队依赖以下 MCP 服务器。**请务必在启动团队前安装**，否则专家 Agent 将无法正常工作。

### 必需安装（🔴 核心依赖）

#### 1. CodeGraph — 代码知识图谱

预索引的代码知识图谱，提供跨文件调用链追踪、语义符号搜索、依赖关系分析。**首次 `init -i` 全量索引后，MCP 服务器自带文件监听器自动增量同步——修改代码无需手动重建索引。**

```bash
# 全局安装
npm i -g @colbymchenry/codegraph

# 进入项目，初始化并全量索引（仅首次需要）
cd your-project && codegraph init -i
```

> 仓库：[github.com/colbymchenry/codegraph](https://github.com/colbymchenry/codegraph)

Claude Code 配置：
```json
{
  "mcpServers": {
    "codegraph": {
      "type": "stdio",
      "command": "codegraph",
      "args": ["serve", "--mcp"]
    }
  }
}
```

核心工具（10 个）：`codegraph_search`（符号搜索）, `codegraph_context`（任务上下文）, `codegraph_callers`（调用者追溯）, `codegraph_callees`（被调用者追溯）, `codegraph_impact`（变更影响分析）, `codegraph_trace`（调用路径追踪）, `codegraph_files`（项目文件树）, `codegraph_explore`（符号关系探索）, `codegraph_node`（AST 节点详情）, `codegraph_status`（索引状态）

> 🆕 额外实用工具：`codegraph affected` — 输入变更文件列表，输出受影响的测试文件。QA Tester 和 Analyst 可直接用它定位回归范围，比手工 grep 精准得多。

适用团队：DM（全部 9 位分析专家）、DG（F 源码分析师、Architect）

---

### 推荐安装（🟡 显著提升质量）

#### 2. Context7 — 实时文档查询

获取最新版本的库/框架文档和代码示例，避免 LLM 用过期 API 生成代码。

```bash
claude mcp add context7 -- npx -y @upstash/context7-mcp
```

> 仓库：[github.com/upstash/context7](https://github.com/upstash/context7) · npm: [`@upstash/context7-mcp`](https://www.npmjs.com/package/@upstash/context7-mcp)

工具：`resolve-library-id`, `query-docs`

适用团队：DI（analyst、interrogator）、DG（Architect）

#### 3. Sequential Thinking — 结构化推理

动态逐步推理，支持思路修正、分支探索、假设验证。

```bash
claude mcp add sequential-thinking -- npx -y @modelcontextprotocol/server-sequential-thinking
```

> 仓库：[github.com/modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) · npm: [`@modelcontextprotocol/server-sequential-thinking`](https://www.npmjs.com/package/@modelcontextprotocol/server-sequential-thinking)

工具：`sequentialthinking`

适用团队：DG（Architect——架构决策推理）

---

### 可选安装（🟢 锦上添花）

#### 4. Vision Server — 图像分析

Python MCP 服务器，支持图像识别、文字提取（OCR）、多轮对话。OpenAI 兼容 API，支持多种视觉模型。

```bash
git clone https://github.com/LZMW/mcp-vision-server.git
cd mcp-vision-server
python -m venv venv && source venv/Scripts/activate  # Windows
pip install -e .
cp .env.example .env  # 编辑 .env 填入 VISION_API_KEY
```

Claude Code 配置：
```json
{
  "mcpServers": {
    "vision-server": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "mcp_vision.server"]
    }
  }
}
```

> 仓库：[github.com/LZMW/mcp-vision-server](https://github.com/LZMW/mcp-vision-server) · Python · OpenAI 兼容 API

工具：`analyze_image`, `chat_vision`, `get_status`

适用团队：DI（ixd、ui——分析参考设计图）

---

## 安装

### 建议：先配置 CLAUDE.md

本仓库自带 `CLAUDE.md`，定义了配合 CodeGraph MCP 的代码检索优先级规则。建议将其内容合并到你的项目或全局 CLAUDE.md 中，确保 Claude Code 在工具选择上与三支团队的 Agents 行为一致。

```bash
# 项目级（仅当前项目生效）
cp CLAUDE.md /你的项目路径/CLAUDE.md

# 或全局（所有项目生效）
cp CLAUDE.md ~/.claude/CLAUDE.md
```

核心规则：**codegraph_context 优先 → codegraph_trace 追踪链 → codegraph_search 搜符号 → Grep 仅作兜底**。禁止先用 grep 再 codegraph——直接走 codegraph。

---

```bash
git clone https://github.com/LZMW/super-powers-team-suite.git
cd super-powers-team-suite
```

### 本机用户级安装

将协调器 Skills 和 Agent 配置复制到 Claude Code 用户目录：

```bash
# Skills（协调器入口）
cp -r skills/design-miner-coordinator ~/.claude/skills/
cp -r skills/design-interrogator-coordinator ~/.claude/skills/
cp -r skills/dev-genius-coordinator ~/.claude/skills/

# Agents（专家配置）
cp agents/*.md ~/.claude/agents/
```

安装后在 Claude Code 中直接输入自然语言即可触发，或使用 `/design-miner-coordinator`、`/design-interrogator-coordinator`、`/dev-genius-coordinator`。

### 推荐权限配置（减少弹窗）

在 `~/.claude/settings.json` 中添加以下权限以允许 MCP 工具调用：

```json
{
  "permissions": {
    "allow": [
      "mcp__codegraph__codegraph_search",
      "mcp__codegraph__codegraph_context",
      "mcp__codegraph__codegraph_callers",
      "mcp__codegraph__codegraph_callees",
      "mcp__codegraph__codegraph_impact",
      "mcp__codegraph__codegraph_node",
      "mcp__codegraph__codegraph_explore",
      "mcp__codegraph__codegraph_files",
      "mcp__codegraph__codegraph_status",
      "mcp__codegraph__codegraph_trace",
      "mcp__context7__resolve-library-id",
      "mcp__context7__query-docs",
      "mcp__sequential-thinking__sequentialThinking",
      "mcp__vision-server__analyze_image",
      "mcp__vision-server__chat_vision",
      "mcp__vision-server__get_status"
    ]
  }
}
```

---

## 赞助

如果这个项目帮到了你，欢迎打赏支持。

<p align="center">
  <img src="donate-qr.jpg" width="260" alt="微信赞赏码">
</p>

## 许可证

AGPL-3.0 —— 自由使用、修改、分发，但修改后的源码必须公开。

---

维护者：Mr.Chen · 版本 v4.1 · 更新日期 2026-05-30

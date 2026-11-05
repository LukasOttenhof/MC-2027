# Claude Agent SDK + LLM-wiki，就是最强大的agentic RAG

本项目基础是基于开源项目：https://github.com/kenneth-liao/claude-agent-sdk-intro ， 前6个课程是属于原项目， 而我基于项目进一步发展成：Claude Agent SDK + LLM-wiki，最强大的agentic RAG 。
本项目主要展示了我制作的 llm-wiki 怎样通过 Claude Agent SDK 转为 agentic rag， 效果非常好的。
核心文件是： 7_wiki_writer.py ， wiki_writer_api.py 。


## 🤔 什么是 LLM-wiki？

LLM Wiki：用大语言模型把你的零散知识，自动整理成一部结构化的“个人百科全书”。传统的做法是，每次你想问 AI 一个问题，AI 都要重新翻一遍你的所有资料，找到相关的再回答你（这叫 RAG，检索增强生成）。这就好比你每次问图书管理员一个问题，他都要把整个图书馆的书重新翻一遍。Karpathy 说，这太蠢了。正确的做法是：让 AI 当一个“知识编译器”，先把你的所有资料读一遍，整理成一本结构清晰、彼此关联的百科全书。以后你再提问，AI 直接翻这本百科书就行了。

原来的RAG系统的完整链路是这样的：ingest → chunk → index → retrieve → rerank → prompt-pack → generate → cite ，
Karpathy 大神的确非常深刻，过去几年最重要的ai概念都是他总结出来，都是看起来很简单，但是达到了最本质。llm wiki被大大低估了，这个东西就是开发ai的根。
我给你看看， 其实k大神的意思是这些， 这个wiki格式是非常重要，ai就是靠这个组织了整个知识
所以，它一下子解决了rag全部问题，我已经不再用rag了，因为这个才是答案。
除了rag，它可以一键生成wiki网站，真正的知识库
幸好我测试多个，现在知道这个好东西，基于这个东西，我可以搞很多厉害的项目，因为 理解越深，生成越深，本质就是这样搞ai 。
目前项目的wiki文件夹就是放wiki资料的地方，我暂时放了 鱼皮大牛 写的一些开源文章，用来测试效果。

## 🤔 什么是 Claude Agent SDK？

简单说，这是一个**让AI拥有"手脚"的工具箱**：
- **普通AI** = 只会给建议的顾问
- **Agent SDK加持的AI** = 能直接帮你干活的工程师

它能让Claude不仅会"思考"，还能"动手做事"——比如读取文件、修改代码、运行命令等。

## 🧐 Claude Agent SDK vs Claude Code

### 核心区别
| 维度 | Claude Code | Claude Agent SDK |
|------|-------------|------------------|
| **本质** | 交互式CLI工具 | 编程开发SDK |
| **使用方式** | 终端命令行交互 | 代码中调用 |
| **适用场景** | 日常开发、快速原型 | 构建自动化系统、集成到产品 |
| **灵活性** | 预设工作流 | 完全自定义工作流 |
| **控制粒度** | 粗粒度（任务级） | 细粒度（步骤级） |

### 详细对比

#### 🖥️ Claude Code - 交互式开发助手
**作用**：作为日常开发的AI助手，帮助你快速完成编码任务

**特点**：
- 🎯 **交互式体验**：直接在终端或IDE中对话
- ⚡ **快速上手**：无需编程，输入命令即可使用
- 🛠️ **内置工具**：默认支持读文件、写代码、运行命令
- 🧠 **智能决策**：自主判断下一步该做什么

**适用场景**：
- 快速编写代码片段
- 修复简单的Bug
- 生成文档和注释
- 日常开发辅助

#### 🧰 Claude Agent SDK - 构建自动化系统
**作用**：将Claude的能力集成到你的应用程序中，构建自动化系统

**特点**：
- 🚀 **可编程**：用代码完全控制AI的行为
- 🧩 **可扩展**：自定义工具和工作流
- 🎯 **精准控制**：细粒度控制每一步操作
- 🔌 **可集成**：嵌入到现有系统中

**适用场景**：
- 构建AI驱动的自动化工具
- 集成到产品中提供AI功能
- 构建复杂的多Agent系统
- 批量处理任务

### 🤝 协作关系
Claude Agent SDK 是 Claude Code 的编程接口包装：
- Claude Code 是引擎，提供核心AI能力
- Agent SDK 是驱动程序，让你能在代码中调用引擎
- 两者结合，既可以快速交互，也可以构建复杂系统

> 来源：[掘金文章](https://juejin.cn/post/7628424522785996850)、[Anthropic文档](https://docs.anthropic.com/zh-CN/docs/claude-code/overview)





## 🎯 基础的1-6章节将学到什么

### 核心技能
- ✅ 让AI自动**读文件、写代码、改文档**
- ✅ 构建能记住上下文的**对话式AI助手**
- ✅ 让AI学会使用**外部工具**（比如浏览器、数据库）

### 项目实战
- 🚀 实战：学习使用 `7_wiki_writer.py`：命令行版Wiki文章rag生成器
- 🌐 学习使用 `wiki_writer_api.py`：API版Wiki文章rag生成服务
- ⚙️ 精细控制AI的行为（比如只允许读特定目录）
- 🧩 组合多个AI完成更复杂的工作流

## 🛠️ 前置要求

### 必装工具
1. **Python 3.13+**：编程语言
2. **uv**：Python 包管理器（替代 pip）
   ```bash
   # 安装 uv
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
3. **Claude Code**：AI Agent 核心引擎
   ```bash
   npm install -g @anthropic-ai/claude-code
   ```

### 可选工具（高级功能需要）
- **Chrome 浏览器**：用于网页交互（模块 5-6）
- **Node.js**：用于运行浏览器自动化（模块 5-6）

### API 密钥（二选一）
1. **Anthropic API 密钥**：官方 API（在 [console.anthropic.com](https://console.anthropic.com) 获取）
2. **第三方 API**：比如 DeepSeek（免费额度更高），兼容 claude api则可以。

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone https://github.com/liangdabiao/llm-wiki-claude-agent-sdk-agentic-rag
cd llm-wiki-claude-agent-sdk-agentic-rag
```

### 2. 一键安装依赖
```bash
# 创建虚拟环境并安装所有依赖
uv sync
```

### 3. 激活虚拟环境
```bash
# Windows PowerShell
\.venv\Scripts\Activate.ps1

# Linux/Mac
source .venv/bin/activate
```

## 🎯 核心项目介绍

### 1. `7_wiki_writer.py` - 命令行版Wiki文章rag生成器

#### 📋 功能特点
- **Agentic工作方式**：不需要手动指定调用流程，Claude会自主判断并调用Skill
- **交互式模式**：支持实时对话，输入需求即可生成Wiki文章
- **命令行模式**：适合批量处理和脚本集成
- **自动调用Skill**：自动识别并调用llm-wiki-skill查询知识库

#### 🚀 使用方法
```bash
# 交互式模式（推荐）
python 7_wiki_writer.py --interactive

# 命令行模式
python 7_wiki_writer.py --request "查询关于DeepSeek使用技巧的内容"
```

#### 💡 RAG工作原理
1. 分析用户请求，判断是否需要调用llm-wiki-skill
2. 自动搜索wiki目录中的相关内容
3. 读取并整理相关文件
4. 生成结构化的回答

---

### 2. `wiki_writer_api.py` - API版Wiki文章RAG生成服务

#### 📋 功能特点
- **FastAPI服务**：基于FastAPI构建的高性能HTTP服务
- **SSE流式响应**：支持Server-Sent Events，实时返回生成进度
- **同步响应**：支持直接返回完整结果
- **健康检查**：内置健康检查端点
- **跨域支持**：配置CORS，支持前端调用

#### 🚀 启动服务
```bash
# 开发模式（自动重载）
uvicorn wiki_writer_api:app --host 0.0.0.0 --port 8000 --reload

# 生产模式
uvicorn wiki_writer_api:app --host 0.0.0.0 --port 8000
```

#### 📡 API端点
```
GET  /health                    - 健康检查
POST /api/v1/wiki/generate      - 流式生成 (SSE)
POST /api/v1/wiki/generate/sync - 同步生成 (JSON)
```

#### 📝 请求示例
```bash
# 流式生成请求
curl -X POST "http://localhost:8000/api/v1/wiki/generate" \
  -H "Content-Type: application/json" \
  -d '{
      "request": "查询关于DeepSeek使用技巧的内容",
      "model": "deepseek-chat",
      "stream": true
  }'

# 同步生成请求
curl -X POST "http://localhost:8000/api/v1/wiki/generate/sync" \
  -H "Content-Type: application/json" \
  -d '{
      "request": "查询关于DeepSeek使用技巧的内容",
      "model": "deepseek-chat"
  }'
```

## 🔑 .env 配置 API 密钥（二选一）

#### 方案 A：使用官方 Anthropic API
```bash
# 创建 .env 文件
ANTHROPIC_API_KEY=your_anthropic_api_key
```

#### 方案 B：使用第三方 API（推荐 DeepSeek）
DeepSeek 提供免费额度更高的 API，配置示例：
```bash
# DeepSeek API 配置
ANTHROPIC_AUTH_TOKEN=sk-your_deepseek_api_key
ANTHROPIC_BASE_URL=https://api.deepseek.com/anthropic
MODEL=deepseek-v4-flash
```

### 📝 关键配置说明

#### 1. 环境变量区别
- **`ANTHROPIC_AUTH_TOKEN`**：用于第三方 API（如 DeepSeek）
- **`ANTHROPIC_API_KEY`**：仅用于官方 Anthropic API

#### 2. DeepSeek 模型选择
| 模型名称 | 特点 | 推荐场景 |
|---------|------|---------|
| `deepseek-v4-flash` | 快速、经济 | 日常使用（推荐） |
| `deepseek-v4-pro` | 性能更强 | 复杂任务 |
| `deepseek-chat` | 兼容旧版 | 迁移项目 |
| `deepseek-reasoner` | 推理模式 | 需要深度思考的任务 |

### 3. 环境变量加载问题
如果系统已存在同名环境变量，`.env` 文件中的值可能被覆盖。解决方法：

```python
from dotenv import load_dotenv
import os

# 强制从 .env 文件加载，覆盖系统环境变量
load_dotenv(override=True)

# 读取配置
MODEL = os.getenv("MODEL", "haiku")
AUTH_TOKEN = os.getenv("ANTHROPIC_AUTH_TOKEN")
BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com")

# 创建 Agent 配置
options = ClaudeAgentOptions(
    model=MODEL,
    env={
        "ANTHROPIC_AUTH_TOKEN": AUTH_TOKEN,
        "ANTHROPIC_BASE_URL": BASE_URL,
    }
)
```

### 4. 验证配置
使用 curl 测试 DeepSeek API 是否可访问：
```bash
curl -X POST "https://api.deepseek.com/anthropic/v1/messages" \
  -H "Content-Type: application/json" \
  -H "x-api-key: sk-your_deepseek_api_key" \
  -d '{"model": "deepseek-chat", "max_tokens": 100, "messages": [{"role": "user", "content": "Hi"}]}'
```

### 5. 版本要求
确保 Claude Code CLI 版本 >= 2.0.0：
```bash
claude --version
```

### 6. 项目配置说明
本项目所有 Python 文件已优化为支持第三方 API：
- ✅ 使用 `load_dotenv(override=True)` 确保 `.env` 配置优先
- ✅ 模型从环境变量读取，支持 `MODEL` 环境变量
- ✅ 兼容官方和第三方 API 格式

## 🎉 第一个 Agent 示例
```python
# 20行代码创建一个自动修Bug的AI
from claude_agent_sdk import query, ClaudeAgentOptions

async def fix_bug():
    async for message in query(
        prompt="找到并修复auth.py中的bug",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Edit", "Bash"]  # 允许读文件、改代码、运行命令
        )
    ):
        print(message)  # AI会自动读取文件、找到bug、修复它
```

## 📚 学习路径

### 入门阶段
1. 运行 `7_wiki_writer.py` 熟悉Agentic工作方式
2. 尝试不同的查询请求，观察AI如何调用Skill
3. 理解llm-wiki-skill的工作原理

### 进阶阶段
1. 启动 `wiki_writer_api.py` 服务
2. 使用Postman或curl测试API接口
3. 尝试集成到前端项目中

### 高级阶段
1. 自定义llm-wiki-skill的功能
2. 添加新的工具和能力
3. 构建复杂的多Agent工作流
 
#### 跨平台适配
- **macOS**：默认配置即可
- **Linux**：将 `afplay` 替换为 `aplay`、`paplay` 或 `play`
- **Windows**：使用 PowerShell 命令播放声音
  ```json
  "command": "powershell -c (New-Object Media.SoundPlayer \"C:\\Windows\\Media\\notify.wav\").PlaySync()"
  ```
 
### 5. 运行你的第一个模块

```bash
python 0_querying.py
```

## 模块概述

### 模块 0：查询基础
**文件：** `0_querying.py`

学习与 Claude 交互的两种基本方式：`query()` 用于一次性任务，`ClaudeSDKClient` 用于持续对话。了解何时使用每种方式以及如何配置基本 Agent 选项。

### 模块 1：消息处理
**文件：** `1_messages.py`

掌握解析和显示 SDK 中不同消息类型。学习使用 Rich 创建清晰的 CLI 界面，提供格式化的输出和状态指示器。

### 模块 2：自定义工具
**文件：** `2_tools.py`

通过创建产品搜索函数构建你的第一个自定义工具。学习三步流程：定义工具、创建 MCP 服务器、配置 Agent。了解工具命名约定和集成模式。

### 模块 3：Agent 选项
**文件：** `3_options.py`

使用 `ClaudeAgentOptions` 配置 Agent 行为。控制工具权限、设置自定义系统提示词、选择模型、管理文件访问。尝试不同的选项组合以了解它们如何交互。

### 模块 4：对话循环
**文件：** `4_convo_loop.py`

构建用户与 Agent 来回对话的持续对话界面。学习如何在多个回合中保持上下文并创造自然的对话体验。

### 模块 5：模型上下文协议（MCP）
**文件：** `5_mcp.py` | **文档：** [module-5-mcp.md](docs/module-5-mcp.md)

通过 MCP 服务器集成外部工具。连接 Playwright 实现浏览器自动化，使你的 Agent 能够导航网站、截图并与网页交互。探索 MCP 生态系统并了解如何添加内置工具之外的强大功能。

**前置要求：** Node.js 和 Chrome 浏览器

### 模块 6：子 Agent
**文件：** `6_subagents.py` | **文档：** [module-6-subagents.md](docs/module-6-subagents.md)

创建专门处理特定任务的专用 AI Agent。学习将工作委托给具有隔离上下文和受限工具访问权限的专家子 Agent。构建可以并行研究主题、分析数据和协调复杂工作流的多 Agent 系统。

**前置要求：** 模块 5（使用 MCP 工具）

### 模块 7：Wiki 文章生成器（CLI 版本）
**文件：** `7_wiki_writer.py`

使用 Claude Skill 的 Agentic 工作方式，基于 Wiki 知识库自动生成文章。学习如何：
- 配置 `setting_sources` 和 `allowed_tools` 让 Claude 自动调用 Skill
- 使用 `permission_mode="acceptEdits"` 自动接受编辑操作
- 通过 `cwd` 参数设置工作目录，让 Skill 正确找到 `.wiki-schema.md`
- 实现交互式模式和命令行模式两种使用方式

**核心功能：**
- 自动识别并调用 `llm-wiki-skill` 处理用户请求
- 支持流式输出和工具调用显示
- 基于知识库实体生成综合文章

**运行方式：**
```bash
# 交互式模式
python 7_wiki_writer.py -i

# 命令行模式
python 7_wiki_writer.py -r "帮我写一篇关于乐高建筑技巧的文章"
```

### 模块 8：Wiki 文章生成器 API（HTTP 服务）
**文件：** `wiki_writer_api.py` | **文档：** [wiki_writer_api_docs.md](wiki_writer_api_docs.md)

基于 FastAPI 的 HTTP API 服务，将 `7_wiki_writer.py` 的功能封装为 RESTful API。学习如何：
- 使用 FastAPI 构建生产级 API 服务
- 实现 SSE (Server-Sent Events) 流式响应
- 设计清晰的 API 端点和 Pydantic 模型
- 编写完整的 API 测试脚本

**API 端点：**
- `GET /health` - 健康检查
- `POST /api/v1/wiki/generate` - 流式生成（SSE）
- `POST /api/v1/wiki/generate/sync` - 同步生成（JSON）

**启动服务：**
```bash
# 启动 API 服务
.venv\Scripts\uvicorn.exe wiki_writer_api:app --host 0.0.0.0 --port 8000

# 运行测试
.venv\Scripts\python.exe test_wiki_api.py
```

**测试脚本：** `test_wiki_api.py` - 包含 4 个测试用例的完整测试套件

## 运行模块

每个模块都可以独立运行：

```bash
# 使用默认的 Haiku 模型运行（快速、经济）
python <module_file>.py

# 使用 Sonnet 模型运行（平衡的性能）
python <module_file>.py --model claude-sonnet-4-20250514

# 使用 Opus 模型运行（最大能力）
python <module_file>.py --model claude-opus-4-20250514
```

注意：模块 0-2 的模型是硬编码的。模块 3-6 支持 `--model` 参数。

## 项目结构

```
claude-agent-sdk-intro/
├── 0_querying.py                  # 基本查询模式
├── 1_messages.py                  # 消息解析和显示
├── 2_tools.py                     # 自定义工具创建
├── 3_options.py                   # Agent 配置
├── 4_convo_loop.py                # 对话循环
├── 5_mcp.py                       # MCP 集成
├── 6_subagents.py                 # 多 Agent 系统
├── 7_wiki_writer.py               # Wiki 文章生成器（CLI）
├── wiki_writer_api.py             # Wiki 文章生成器（API 服务）
├── test_wiki_api.py               # API 测试脚本
├── wiki_writer_api_docs.md        # API 详细文档
├── cli_tools.py                   # CLI 辅助函数
├── main.py                        #（可选）主入口
├── db/                            # 工具示例数据
├── docs/                          # 详细模块文档
├── wiki/                          # Wiki 知识库目录
│   ├── entities/                 # 实体文件
│   └── .wiki-schema.md           # Wiki 结构定义
└── .claude/                       # Claude agent 配置
    └── skills/                    # Skill 定义
        └── llm-wiki-skill/        # Wiki Skill
```

## 额外资源

- [Agent SDK 文档（Python）](https://docs.claude.com/en/api/agent-sdk/python)
- [MCP 服务器目录](https://github.com/modelcontextprotocol/servers)
- [Anthropic API 文档](https://docs.anthropic.com)

## 学习建议

1. **按顺序学习** - 每个模块都建立在前面模块的概念之上
2. **动手实验** - 修改代码，尝试不同的提示词，观察结果
3. **阅读文档** - 模块 5 和 6 包含带示例的详细文档
4. **从简单开始** - 使用 Haiku 进行测试，升级到 Sonnet 用于生产
5. **查看源码** - `cli_tools.py` 中的辅助函数展示了有用的模式

## 常见问题

**导入错误：** 确保已运行 `uv sync` 并激活了虚拟环境

**API 错误：** 验证 `.env` 中的 `ANTHROPIC_API_KEY` 设置正确

**模块 5-6 不工作：** 确保已安装 Node.js 和 Chrome 以使用 Playwright

**声音/通知错误：** 更新 `.claude/settings.json` 中的文件路径以匹配你的系统声音文件，或删除声音命令

### 第三方 API（DeepSeek等）常见问题

**401 Authentication Failed 错误：**
- 确认使用 `ANTHROPIC_AUTH_TOKEN` 而非 `ANTHROPIC_API_KEY`
- 检查 API Key 是否正确且未过期
- 验证账户是否有足够余额

**模型不存在错误（"模型不存在，请检查模型代码"）：**
- 确认模型名称正确：`deepseek-v4-flash`、`deepseek-v4-pro`、`deepseek-chat`
- 检查 `ANTHROPIC_BASE_URL` 是否正确：`https://api.deepseek.com/anthropic`（注意没有 `/v1` 后缀）

**环境变量被覆盖：**
- 检查系统环境变量：`echo $ANTHROPIC_AUTH_TOKEN` (Linux/Mac) 或 `$env:ANTHROPIC_AUTH_TOKEN` (PowerShell)
- 使用 `load_dotenv(override=True)` 强制从 `.env` 文件加载
- 直接在代码中硬编码测试：
  ```python
  options = ClaudeAgentOptions(
      model="deepseek-chat",
      env={
          "ANTHROPIC_AUTH_TOKEN": "sk-your_actual_key_here",
          "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
      }
  )
  ```

**请求超时或长时间无响应：**
- 检查网络连接是否能访问 `api.deepseek.com`
- 使用 curl 测试 API 连通性
- 检查是否使用了正确的 base URL 格式

**调试技巧：**
```python
# 打印环境变量确认加载正确
from dotenv import load_dotenv
import os

load_dotenv(override=True)
print("ANTHROPIC_AUTH_TOKEN:", os.getenv("ANTHROPIC_AUTH_TOKEN"))
print("ANTHROPIC_BASE_URL:", os.getenv("ANTHROPIC_BASE_URL"))
print("MODEL:", os.getenv("MODEL"))
```

## 下一步

完成所有模块后：

- 为特定任务构建你自己的专用 Agent
- 探索 MCP 生态系统以获取更多工具
- 结合概念创建复杂的多 Agent 工作流
- 与社区分享你的作品

快乐构建！ 🚀


## Claude Agent SDK 通俗易懂介绍

Claude Agent SDK 是一个**让AI智能体拥有"手脚"的工具箱**。简单说，它能让Claude不仅会"思考"，还能"动手做事"——比如读取文件、修改代码、运行命令等。

## 🧩 通俗理解：给AI装上"工具箱"

想象一下：
- **普通Claude** = 一个很聪明的顾问，只能给你提建议
- **Agent SDK加持的Claude** = 一个能直接帮你干活的工程师

## 🔧 核心功能：AI的"超能力"

### 1. **内置工具集**（开箱即用）
```python
# 20行代码创建一个自动修Bug的AI
from claude_agent_sdk import query, ClaudeAgentOptions

async def fix_bug():
    async for message in query(
        prompt="找到并修复auth.py中的bug",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Edit", "Bash"]  # 允许读文件、改代码、运行命令
        )
    ):
        print(message)  # AI会自动读取文件、找到bug、修复它
```
这个AI能自动完成：读取代码 → 分析问题 → 修改文件 → 测试运行 的全过程。

### 2. **智能体循环**（自主决策）
AI不是一次性的，而是能持续工作：
```
用户：帮我优化这个网站的性能
AI：1. 读取网站代码 → 2. 运行性能测试 → 3. 分析瓶颈 → 4. 修改代码 → 5. 再次测试...
```

## 📚 实际案例：能做什么？

### 案例1：自动代码审查机器人
```python
# 创建一个代码质量检查AI
options = ClaudeAgentOptions(
    system_prompt="你是一个严格的代码审查专家",
    allowed_tools=["Read", "Bash"],
    cwd="/path/to/project"  # 指定工作目录
)

# AI会自动扫描整个项目，找出代码问题
async for message in query("检查这个Python项目的代码质量", options):
    print(message)
```
**效果**：AI能自动检查代码风格、安全漏洞、性能问题，并给出具体修改建议。

### 案例2：24小时值班SRE助手
```python
# 创建一个运维监控AI
async def handle_alert(alert_message):
    async for step in query(
        prompt=f"生产环境告警：{alert_message}，请诊断并修复",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Bash", "Search"],
            permission_mode='acceptEdits'  # 允许直接修改配置文件
        )
    ):
        # AI会：1. 查看日志 2. 分析监控数据 3. 重启服务 4. 修复配置
        send_to_slack(step)
```
**效果**：半夜收到服务器告警时，AI能自动诊断问题并尝试修复，无需人工干预。

### 案例3：个人文档助手
```python
# 创建一个文档处理AI
async def process_document():
    async for result in query(
        "从这些PDF中提取数据，生成Excel报表",
        options=ClaudeAgentOptions(
            allowed_tools=["Read", "Edit"],
            system_prompt="你是一个专业的文档处理专家"
        )
    ):
        save_to_excel(result)
```
**效果**：自动处理各种文档格式，提取信息并生成报告。

## 🎯 适合谁用？

| 使用场景 | 具体用途 | 节省时间 |
|---------|---------|---------|
| **开发者** | 自动修Bug、代码审查、生成测试 | 每天2-3小时 |
| **运维工程师** | 故障排查、配置管理、监控响应 | 紧急情况快速响应 |
| **数据分析师** | 数据清洗、报表生成、自动化分析 | 重复工作自动化 |
| **内容创作者** | 文档处理、格式转换、内容整理 | 批量处理效率提升 |

## 💡 核心价值

1. **降低门槛**：不用懂复杂的AI编排框架，20行代码就能创建智能体
2. **安全可控**：可以精细控制AI能做什么（比如只允许读特定目录）
3. **生产就绪**：内置错误处理、会话管理、性能优化
4. **可扩展**：可以添加自定义工具，让AI学会新技能

## 🚀 快速开始

```bash
# 1. 安装（就一个包）
pip install claude-agent-sdk

# 2. 设置API密钥
export ANTHROPIC_API_KEY="你的密钥"

# 3. 运行第一个智能体
python your_agent.py
```

**一句话总结**：Claude Agent SDK就是**让AI从"顾问"变成"执行者"**的工具箱，你告诉它目标，它自己会想办法完成，还能调用各种工具来帮忙。

如果你有具体的使用场景（比如想自动化什么工作），我可以给你更针对性的代码示例！
---
title: Malik AI - Voice Assistant
emoji: 🎙️
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
update_trigger: 1
---

# Malik AI - Voice Assistant

A privacy-first, cross-platform voice assistant with a multi-agent orchestrator, 40+ integrated tools, persistent memory, and a real-time web interface. Built with OpenAI Agents SDK, Gemini/OpenAI LLMs, and Next.js.

## Features

### Multi-Agent Orchestrator (v3.0)
- **8 Specialist Agents**: Email, Browser, System, Productivity, Communication, Media & Desktop, Search & Info, User Data
- **Intelligent Routing**: Triage agent classifies intent and hands off to the right specialist
- **Multi-Turn Tool Chaining**: Agents call multiple tools sequentially (e.g., "find email from John and reply")
- **Tool Result Caching**: Read-only tools cache results with configurable TTL (weather 10m, system status 30s)
- **Agent Memory**: Learns and stores user preferences across sessions
- **Safety Guardrails**: Rate limiting, command blocklists, confirmation for risky actions
- **Streaming Progress**: Real-time WebSocket updates during agent execution
- **Retry Logic**: Automatic retry on transient errors with friendly error messages

### Integrated Tools (40+)

| Category | Tools |
|----------|-------|
| **Email** | List, read, search, send emails (Gmail API) |
| **Browser** | Navigate, Google search, screenshots, form fill, click, type, execute scripts |
| **System** | CPU/memory/disk status, find files, launch apps, kill processes, screenshots |
| **Productivity** | Notion pages/databases, Trello boards/cards, Google Calendar events |
| **Communication** | Slack messages/channels, Discord servers/messages, WhatsApp (Cloud API) |
| **Media** | Spotify playback/search, volume control, media play/pause/next |
| **Desktop** | Window management, brightness, power control (shutdown/sleep/lock) |
| **Search** | Web search (Tavily/DuckDuckGo), weather, timers |
| **User Data** | Conversation history search, recent sessions |

### Core Capabilities
- **Wake Word Activation**: Hands-free with "Hey Assistant"
- **Intent Recognition**: Informational, task-based, and conversational queries
- **Persistent Memory**: Mem0 cloud + SQLite for cross-session context
- **Semantic Memory**: ChromaDB + sentence-transformers RAG
- **Agentic Planning**: Goal decomposition and multi-step task execution
- **Safety Guardrails**: Confirmation prompts, rate limiting, blocklists

### Web Interface
- **Real-time Chat**: WebSocket-based with live agent progress updates
- **Voice Input**: Push-to-talk with spacebar or microphone button
- **Voice Output**: Automatic TTS playback with speaker controls
- **Tool Execution UI**: Expandable tool results, agent path visualization
- **Confirmation Dialogs**: Frontend prompts for risky actions
- **Conversation History**: Sidebar with search and session loading
- **Cross-Platform**: Next.js 14 accessible from any device

### Platform Support
- Windows 10+
- macOS 11+
- Linux Ubuntu 20.04+
- Raspberry Pi 4/5
- Web Browsers (Chrome, Firefox, Safari, Edge)

## Quick Start

### Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **npm** or **yarn**

### Installation

```bash
# Clone repository
git clone https://github.com/your-org/voice-assistant.git
cd voice-assistant

# Create and activate virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp config/.env.template config/.env
# Edit config/.env with your API keys
```

### Required API Keys

```bash
# At minimum, set ONE of these for the LLM:
GEMINI_API_KEY=your-gemini-key        # Recommended (free tier available)
OPENAI_API_KEY=your-openai-key        # Alternative

# Optional - for additional features:
ELEVENLABS_API_KEY=your-key           # Text-to-speech
PICOVOICE_ACCESS_KEY=your-key         # Wake word detection
MEM0_API_KEY=your-key                 # Cloud memory
TAVILY_API_KEY=your-key               # Web search
SPOTIFY_CLIENT_ID=your-id             # Spotify control
SPOTIFY_CLIENT_SECRET=your-secret
WHATSAPP_API_TOKEN=your-token         # WhatsApp messaging
SLACK_BOT_TOKEN=your-token            # Slack integration
DISCORD_BOT_TOKEN=your-token          # Discord integration
NOTION_TOKEN=your-token               # Notion integration
TRELLO_API_KEY=your-key               # Trello integration
```

### Running

**Terminal 1 - Backend:**
```bash
python -m uvicorn src.api.websocket_server:app --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd web
npm install    # First time only
npm run dev
```

**Access:**
- Web UI: http://localhost:3000
- API: http://localhost:8000
- Health: http://localhost:8000/health
- WebSocket: ws://localhost:8000/ws/voice

### Example Commands

```
"Check my emails"                    → Email Agent lists inbox
"Open google.com and take a screenshot" → Browser Agent navigates + screenshots
"What's my CPU usage?"               → System Agent checks status
"Play some jazz on Spotify"          → Media Agent searches + plays
"Send a Slack message to #general"   → Communication Agent posts
"Create a Trello card for the bug"   → Productivity Agent creates card
"What's the weather in Tokyo?"       → Search Agent fetches weather
"Find email from John and reply"     → Email Agent chains: search → read → send
"Set volume to 50% and dim screen"   → Media Agent chains: volume → brightness
```

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    MALIK AI VOICE ASSISTANT                   │
│                     Multi-Agent System                        │
└───────────────────────────┬──────────────────────────────────┘
                            │
         ┌──────────────────┼──────────────────┐
         ▼                  ▼                  ▼
   ┌──────────┐     ┌─────────────┐    ┌──────────────┐
   │  WEB UI  │     │   BACKEND   │    │  INPUT/OUTPUT│
   │          │     │             │    │              │
   │ Next.js  │◄───►│ FastAPI     │◄──►│ Audio/STT    │
   │ React    │ WS  │ WebSocket   │    │ TTS          │
   │ Chat     │     │ REST API    │    │ Wake Word    │
   └──────────┘     └──────┬──────┘    └──────────────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ORCHESTR- │ │ MEMORY   │ │ SAFETY   │
        │ATOR      │ │          │ │          │
        │          │ │ SQLite   │ │Guardrails│
        │ Triage   │ │ Mem0     │ │Rate Limit│
        │ Agent    │ │ ChromaDB │ │Blocklist │
        │          │ │ Prefs    │ │Confirm   │
        └────┬─────┘ └──────────┘ └──────────┘
             │
    ┌────────┼────────┬─────────┬──────────┐
    ▼        ▼        ▼         ▼          ▼
┌───────┐┌───────┐┌───────┐┌────────┐┌────────┐
│Email  ││Browser││System ││Produc- ││Media & │ ...
│Agent  ││Agent  ││Agent  ││tivity  ││Desktop │
│       ││       ││       ││Agent   ││Agent   │
│Gmail  ││Navigate│CPU/Mem││Notion  ││Spotify │
│Search ││Search ││Files  ││Trello  ││Volume  │
│Send   ││Click  ││Apps   ││Calendar││Bright- │
│       ││Form   ││Procs  ││        ││ness    │
└───────┘└───────┘└───────┘└────────┘└────────┘
```

### How the Orchestrator Works

1. **User sends request** via WebSocket or text
2. **Triage Agent** classifies the domain using keyword routing table
3. **Handoff** to the appropriate specialist agent
4. **Specialist agent** calls one or more tools via function calling
5. **Guardrails** check each tool call for safety before execution
6. **Tool cache** returns cached results for read-only operations
7. **Progress events** stream back to the frontend in real-time
8. **Final response** returned with tool results and agent path metadata

### Technology Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.10+ |
| Agent Framework | OpenAI Agents SDK + LiteLLM |
| LLM | Gemini 2.0 Flash (via LiteLLM) or OpenAI GPT-4o |
| Web Framework | Next.js 14, React 18, TypeScript |
| Backend API | FastAPI, WebSockets |
| Database | SQLite (WAL mode) + Supabase (optional) |
| Memory | Mem0 Cloud + ChromaDB + sentence-transformers |
| Wake Word | pvporcupine (Picovoice) |
| STT | OpenAI Whisper (local/API) |
| TTS | ElevenLabs + Piper (local) |
| Metrics | Prometheus |
| Testing | pytest + pytest-asyncio |

### Project Structure

```
voice-assistant/
├── src/
│   ├── agents/              # Multi-agent system
│   │   ├── orchestrator.py  # Triage + specialist agents (OpenAI Agents SDK)
│   │   ├── tools.py         # Tool base class, registry, built-in tools
│   │   ├── guardrails.py    # Safety checks, rate limiting, blocklists
│   │   ├── planner.py       # Rule-based + LLM planning
│   │   ├── gmail_drive_tools.py
│   │   ├── browser_tools.py
│   │   ├── system_tools.py
│   │   ├── desktop_tools.py
│   │   ├── slack_tools.py
│   │   ├── discord_tools.py
│   │   ├── notion_tools.py
│   │   ├── trello_tools.py
│   │   ├── spotify_tools.py
│   │   ├── whatsapp_tools.py
│   │   ├── calendar_tools.py
│   │   ├── email_categorizer.py
│   │   └── user_tools.py
│   ├── services/            # STT, LLM, TTS, intent, entity extraction
│   ├── memory/              # Semantic memory (ChromaDB + RAG)
│   ├── storage/             # SQLite store (sessions, preferences, profiles)
│   ├── api/                 # FastAPI + WebSocket server
│   ├── core/                # Configuration, context management
│   ├── observability/       # Prometheus metrics, tracing, health
│   ├── models/              # Pydantic data models
│   ├── cli/                 # CLI entry point
│   └── utils/               # Audio, logging utilities
├── web/                     # Next.js web interface
│   └── src/
│       ├── components/chat/ # ChatContainer, MessageBubble, ConversationSidebar
│       ├── hooks/           # useWebSocket, useAudioRecorder
│       └── types/           # TypeScript definitions
├── tests/
│   ├── unit/                # Tool, guardrails, store tests
│   ├── integration/         # Orchestrator, pipeline tests
│   ├── e2e/                 # Smoke tests (full stack)
│   └── fixtures/            # Test data
├── config/                  # .env.template, assistant_config.yaml
├── supabase/                # Database migrations
└── docker/                  # Docker configurations
```

## Testing

```bash
# Run all tests (56 tests)
pytest -o "addopts=" -v

# Run by category
pytest tests/unit/ -o "addopts="           # Unit tests
pytest tests/integration/ -o "addopts="    # Integration tests
pytest tests/e2e/ -o "addopts="            # Smoke tests

# Run with coverage
pytest --cov=src --cov-report=html
```

### Test Coverage

| Suite | Tests | Coverage |
|-------|-------|----------|
| Unit (tools, guardrails, store) | 24 | Tool execution, validation, registry, WhatsApp validation, SQLite CRUD |
| Integration (orchestrator) | 18 | Tool routing, guardrails, caching flags, preferences, orchestrator init |
| E2E (smoke) | 14 | Full registry, real system_status, concurrent SQLite writes, response format |

## Configuration

### Environment Variables

See `config/.env.template` for the complete list. Key sections:

```bash
# LLM (required - pick one)
GEMINI_API_KEY=your-key
OPENAI_API_KEY=your-key

# Orchestrator
ENABLE_ORCHESTRATOR=true
AGENT_MODEL=gemini/gemini-2.0-flash

# Integrations (all optional)
SPOTIFY_CLIENT_ID=...
WHATSAPP_API_TOKEN=...
SLACK_BOT_TOKEN=...
DISCORD_BOT_TOKEN=...
NOTION_TOKEN=...
TRELLO_API_KEY=...
```

### Config File (`config/assistant_config.yaml`)

```yaml
audio_preprocessor:
  enabled: true
  noise_reduction_enabled: true

stt:
  primary_mode: hybrid
  confidence_threshold: 0.6

context:
  max_exchanges: 5
  timeout_seconds: 300
```

## Deployment

### Docker
```bash
docker build -t malik-ai .
docker run -p 8000:8000 --env-file config/.env malik-ai
```

### Production (Vercel + Hugging Face + Supabase)
- **Frontend**: Deploy `web/` to Vercel
- **Backend**: Deploy to Hugging Face Spaces or Render
- **Database**: Supabase PostgreSQL with migrations

See [START_HERE_DEPLOYMENT.md](START_HERE_DEPLOYMENT.md) for detailed guides.

## Performance

| Metric | Target |
|--------|--------|
| Wake word activation | <1 second |
| STT processing | <500ms |
| Intent + Entity extraction | <200ms |
| LLM response | <2 seconds |
| End-to-end | <3 seconds |
| Tool cache hit | <5ms |

## Development Status

**Current Version**: 3.0.0 (Multi-Agent Orchestrator)

### Completed
- [x] Voice pipeline (STT → Intent → LLM → TTS)
- [x] Context management with topic detection
- [x] Audio preprocessing with noise reduction
- [x] Semantic memory (RAG) with ChromaDB
- [x] Persistent memory with Mem0
- [x] Entity extraction and slot filling
- [x] Safety guardrails (rate limiting, blocklists, confirmations)
- [x] Web interface with Next.js 14
- [x] Real-time WebSocket communication
- [x] Voice input/output in browser
- [x] **Multi-agent orchestrator** with 8 specialist agents
- [x] **40+ tools** (Gmail, Browser, System, Slack, Discord, Notion, Trello, Spotify, WhatsApp, Calendar)
- [x] **Tool result caching** with configurable TTL
- [x] **Agent memory** for user preferences
- [x] **Multi-turn tool chaining** (sequential tool calls in one request)
- [x] **Streaming progress** via WebSocket
- [x] **Frontend tool execution UI** with expandable details
- [x] **Confirmation dialogs** for risky actions
- [x] **SQLite WAL mode** for concurrent access
- [x] **56 tests** (unit + integration + e2e)
- [x] CI/CD with GitHub Actions

### Roadmap
- [ ] Voice personalization (speaker ID)
- [ ] Multilingual support
- [ ] Plugin system for custom tools
- [ ] Mobile app (React Native)
- [ ] Continuous learning from interactions

## Contributing

See [CLAUDE.md](CLAUDE.md) for development guidelines and coding standards.

## License

[Your License Here]

## Support

1. Check the [Quickstart Guide](specs/001-voice-assistant-baseline/quickstart.md)
2. Review [Troubleshooting](#troubleshooting)
3. Open a GitHub issue

## Troubleshooting

### Backend won't start
```bash
# Check Python version (needs 3.10+)
python --version

# Install missing dependencies
pip install -r requirements.txt

# Check .env file exists
ls config/.env
```

### "Agent system not available"
```bash
# Set at least one LLM API key in config/.env:
GEMINI_API_KEY=your-key
# or
OPENAI_API_KEY=your-key

# Install agent SDK:
pip install openai-agents "openai-agents[litellm]"
```

### Tools not executing
```bash
# Check specific tool's API key is set (e.g., for Spotify):
SPOTIFY_CLIENT_ID=your-id
SPOTIFY_CLIENT_SECRET=your-secret

# Check guardrails aren't blocking:
# Look for "Blocked:" in response text
```

### WebSocket disconnecting
```bash
# Verify backend is running on port 8000
curl http://localhost:8000/health

# Check frontend .env has correct WS URL
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws/voice
```

### Audio issues
```bash
# List available audio devices
python -c "import sounddevice; print(sounddevice.query_devices())"

# Check microphone permissions in browser settings
```

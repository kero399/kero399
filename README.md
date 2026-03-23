# Hi there, I'm kero399! 👋

### 🎓 Student @ GitHub Global Campus

- 🔭 I'm currently working on **Copilot Agent** – a full-featured AI agent for the terminal
- 🌱 I'm currently learning AI agents, tool-use, and GitHub Copilot APIs
- 👯 I'm looking to collaborate on open-source AI tooling
- 💬 Ask me about Python, AI agents, and GitHub Codespaces
- ⚡ Fun fact: This repo contains a fully autonomous terminal AI agent!

---

# 🤖 Copilot Agent

A powerful, full-featured AI agent that runs in your terminal inside GitHub Codespaces (or anywhere with Python 3.10+). Powered by GitHub Copilot / OpenAI GPT-4o with function-calling tool support.

## ✨ Features

| Capability | Description |
|-----------|-------------|
| 🌐 **Web Browsing** | Fetch and read any webpage |
| 🔍 **Web Search** | Search via DuckDuckGo (no API key needed) |
| 📁 **File Operations** | Read, write, edit, delete, list, search files |
| 🖥️ **Shell Commands** | Execute any shell command |
| 📦 **Package Install** | Install Python (pip), system (apt/brew), or npm packages |
| 🎨 **Rich Terminal UI** | Beautiful colored output with Markdown rendering |
| 💬 **Multi-turn Chat** | Remembers conversation context |
| 🌍 **Arabic & English** | Responds in your language |

## 🚀 Quick Start (GitHub Codespaces)

### 1. Open in Codespaces

Click **Code → Codespaces → Create codespace on main** in this repo.

### 2. Install

```bash
bash setup.sh
```

### 3. Set your token

```bash
# Option A: GitHub token with Copilot scope
export GITHUB_TOKEN=ghp_your_token_here

# Option B: OpenAI API key
export OPENAI_API_KEY=sk-your_key_here
```

> **Tip:** Add the export to your `~/.bashrc` or `~/.zshrc` so it persists across sessions.

### 4. Run the agent

```bash
# Interactive mode
copilot-agent

# Single query mode
copilot-agent "ابحث عن أحدث إصدار من Python"
copilot-agent "list all Python files in this directory"
```

## 💬 Example Session

```
You: ابحث في الانترنت عن أحدث إصدار من Python
  🔧 Calling tool: search_web(query='latest Python release')
🤖 أحدث إصدار من Python هو 3.13.0 وقد صدر في أكتوبر 2024...

You: اكتب ملف hello.py يطبع Hello World
  🔧 Calling tool: write_file(path='hello.py', content='...')
🤖 تم كتابة الملف hello.py بنجاح ✅

You: نفّذ الملف
  🔧 Calling tool: run_command(command='python hello.py')
🤖 المخرجات: Hello World
```

## ⌨️ Built-in Commands

| Command | Description |
|---------|-------------|
| `/help` | Show help |
| `/clear` | Clear conversation history |
| `/tools` | List all available tools |
| `/model` | Show current model |
| `/cwd` | Show current working directory |
| `/exit` | Exit the agent |

## ⚙️ Configuration

| Environment Variable | Default | Description |
|---------------------|---------|-------------|
| `GITHUB_TOKEN` | – | GitHub token (Copilot access) |
| `COPILOT_TOKEN` | – | Copilot-specific token |
| `OPENAI_API_KEY` | – | OpenAI API key (alternative) |
| `COPILOT_API_BASE` | `https://api.githubcopilot.com` | API base URL |
| `COPILOT_MODEL` | `gpt-4o` | Model to use |
| `AGENT_MAX_HISTORY` | `20` | Max conversation turns to keep |

## 📁 Project Structure

```
agent/
├── __init__.py
├── __main__.py      # python -m agent entry point
├── main.py          # Terminal UI (Rich)
├── agent.py         # Core agent loop + tool definitions
├── config.py        # Configuration
└── tools/
    ├── web.py       # Web browsing & search
    ├── files.py     # File operations
    ├── shell.py     # Shell command execution
    └── install.py   # Package installation
.devcontainer/
└── devcontainer.json  # Codespaces configuration
requirements.txt
setup.sh             # One-command setup script
```

## 📄 License

MIT

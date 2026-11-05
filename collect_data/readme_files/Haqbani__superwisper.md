# Superwhisper Custom Modes

9 custom voice dictation modes for [superwhisper](https://superwhisper.com/) on macOS. Speak naturally, get formatted output — code, commit messages, translations, email replies, and more.

## Modes

| Mode | What it does | Auto-activates in |
|------|-------------|-------------------|
| **Clipboard Knife** | Copy text, speak what to do with it (summarize, translate, formalize, etc.) | — |
| **Arabic-English Translate** | Speak Arabic, get English. Speak English, get Arabic. | — |
| **Code Dictation** | Speak and get code. Reads your editor for language context. | VS Code, Cursor, Xcode |
| **Email Reply** | Select an email, speak your reply, get a polished response. | Mail, Outlook |
| **Message Formatter** | Speak a message, get it cleaned up for the platform. | Slack, Messages, WhatsApp, Telegram |
| **CLI Command** | Describe what you want, get the terminal command. | Terminal, iTerm, Warp, Alacritty, kitty |
| **Git Commit** | Describe your changes, get a conventional commit message. | — |
| **PR Description** | Speak about your PR, get a structured description with test plan. | — |
| **Code Review** | Select code, speak feedback, get tagged review comments. | — |

## Install

**Requirements**: [superwhisper](https://superwhisper.com/) installed and opened at least once.

```bash
git clone https://github.com/YOUR_USERNAME/superwisper.git
cd superwisper
./install.sh
```

Then quit and reopen superwhisper. The new modes appear in the mode picker.

## How to Use

### Clipboard Knife
1. Copy any text (Cmd+C)
2. Switch to Clipboard Knife mode
3. Record and say what you want: "summarize this", "make it formal", "translate to Arabic"

### Arabic-English Translate
1. Switch to mode, record, speak in either language
2. Output is the other language — auto-detected

### Code Dictation
1. Open VS Code, Cursor, or Xcode (auto-activates)
2. Select code for context if needed
3. Record: "create a function that validates emails"

### Email Reply
1. Open Mail or Outlook (auto-activates)
2. Select the email you're replying to
3. Record: "tell them I can make Thursday but need to leave by 3"

### Message Formatter
1. Open Slack, Messages, WhatsApp, or Telegram (auto-activates)
2. Record your message naturally
3. Output is cleaned up but keeps your tone

### CLI Command
1. Open any terminal app (auto-activates)
2. Record: "find all Python files changed in the last week"
3. Get the raw command ready to paste

### Git Commit
1. Switch to mode
2. Record: "fixed the login bug where password reset failed"
3. Get: `fix(auth): correct password reset flow`

### PR Description
1. Switch to mode, optionally copy your diff
2. Record what the PR does
3. Get structured description with title, summary, changes, test plan

### Code Review
1. Switch to mode, select the code you're reviewing
2. Record your feedback naturally
3. Get tagged comments: `[critical]`, `[suggestion]`, `[nit]`, `[question]`

## Auto-Activating Modes

4 modes switch on automatically based on which app you're using:

| When you're in... | Mode activates |
|---|---|
| VS Code, Cursor, Xcode | Code Dictation |
| Mail, Outlook | Email Reply |
| Slack, Messages, WhatsApp, Telegram | Message Formatter |
| Terminal, iTerm, Warp, Alacritty, kitty | CLI Command |

The other 5 modes you switch to manually from the superwhisper mode picker.

## Switching Modes

**In the app**: Click the mode name in the superwhisper window and pick from the list.

**From Terminal or scripts**:
```bash
open "superwhisper://mode?key=clipboard-knife"
open "superwhisper://mode?key=translate-ar-en"
open "superwhisper://mode?key=code-dictation"
open "superwhisper://mode?key=email-reply"
open "superwhisper://mode?key=message-formatter"
open "superwhisper://mode?key=cli-command"
open "superwhisper://mode?key=git-commit"
open "superwhisper://mode?key=pr-description"
open "superwhisper://mode?key=code-review"
```

## Customization

All modes use Claude 4.5 Sonnet for AI processing and Ultra Cloud for voice transcription. To change these:

1. Open a mode file in `modes/`
2. Change `languageModelID` (e.g., `sw-gpt-5`, `sw-groq-llama3-8b`)
3. Change `voiceModelID` (e.g., `sw-s1-voice-v1`, `sw-nova-cloud-v1`)
4. Rerun `./install.sh`

## Creating Your Own Modes

This repo includes a [Claude Code](https://claude.ai/code) skill for building new superwhisper modes. Open this repo in Claude Code and ask: "Create a superwhisper mode that [describe what you want]"

## License

MIT

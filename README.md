# Creator Kit

Skills that set up creator tools for you. You say one sentence; your AI agent checks your Mac, installs only what is missing, and proves it works. Works in Claude Code and Codex. Mac only for now.

| Skill | Say this | What happens |
|---|---|---|
| video-editing-setup | "Set up my video editing tools" | Installs FFmpeg with captions, Whisper, auto-editor, ffmpeg-skill and HyperFrames, makes a show folder, renders a captioned test clip |
| video-style-creator | "Help me create my video style" | Interviews you and writes your style as a reusable skill |

## Install

**Claude (desktop app or Claude Code):** open the Code tab and say:

> Install the plugin from github.com/integrationcentral/creator-kit

**Codex:**

```bash
codex plugin marketplace add integrationcentral/creator-kit
```
```bash
codex plugin add creator-kit@creator-kit
```

Then start a new session and say "Set up my video editing tools".

## What it will not do

It never asks for or types a password, never edits your shell profile, and never touches files in `raw/`.

MIT license.

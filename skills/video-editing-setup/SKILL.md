---
name: video-editing-setup
description: Sets up a Mac for editing video and podcasts with an AI coding agent (Claude Code or Codex), then proves it works. Checks what is already installed, installs only what is missing (FFmpeg with caption support, whisper.cpp and its model, auto-editor, ffmpeg-skill, HyperFrames), creates a show folder with editing rules, and renders a captioned test clip. Use when someone says "set up video editing", "install the video editing tools", "get me ready to edit videos or podcasts", or asks why captions, transcription or FFmpeg are not working.
---

# Video editing setup

The person you are helping may never have used a terminal. You run every command. They only approve steps. Before each step, say in one plain sentence what it does. Never ask them to paste commands, except the one case under "Passwords".

Mac only. If `uname -s` is not `Darwin`, say so and stop.

## 1. Check

Run `sh scripts/check.sh` (path relative to this skill's folder). It changes nothing and prints `OK`, `MISSING` or `OPTIONAL` per tool. Tell the person in two or three sentences what they already have and what you will add. If nothing is missing, skip to step 3.

## 2. Install only what is missing

Install in this order, one tool at a time, and re-run the check at the end. Each line says why it is done this way; these are real failures from real installs, so do not "simplify" them.

| Missing | Do this | Why this way |
|---|---|---|
| Homebrew | Run the official installer from brew.sh | Needs the Mac password: see "Passwords" |
| Node | `brew install node` | HyperFrames and ffmpeg-skill install through `npx` |
| Python 3.10+ | `brew install python3` | The Python that ships with macOS is 3.9; ffmpeg-skill fails on it |
| FFmpeg caption filters | `brew install ffmpeg-full` | Plain `brew install ffmpeg` has no `subtitles` or `drawtext` filter, so burned-in captions fail. `ffmpeg-full` is keg-only: always call it by full path, `$(brew --prefix ffmpeg-full)/bin/ffmpeg`. Do not edit the person's shell profile |
| whisper.cpp | `brew install whisper-cpp` | The command it installs is `whisper-cli` |
| Whisper model | Download `https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin` to `~/.cache/whisper.cpp/` (1.5 GB; warn them it takes a few minutes) | ffmpeg-skill only looks in `~/.cache/whisper.cpp/`. Any other folder and it reports the model missing |
| auto-editor | `brew install auto-editor` | |
| ffmpeg-skill | `npx -y ffmpeg-skill` from the home folder | |
| HyperFrames skills | `npx -y hyperframes skills update` from the home folder | Works in every app. Plugin slash-commands do not exist in the Claude desktop app |

If you are running in Codex and a skill landed only in `~/.claude/skills/`, copy its folder to `~/.agents/skills/` so Codex can see it.

Install these only if the person asks for them:

- Podcast noise removal: DeepFilterNet (`deep-filter`).
- Speaker labels: WhisperX. Needs a free Hugging Face token. Have them save the token in a private file; never ask them to paste it in chat.
- Downloading their own videos: `brew install yt-dlp`.
- Scene detection: `uv tool install "scenedetect[opencv]"` or pipx.
- Long video to Shorts: github.com/AgriciDaniel/claude-shorts. Claude Code only; skip it in Codex and say so.

### Passwords

Never type or ask for a password. If a step needs the Mac password (usually only Homebrew), give the person the single line to paste into the app's built-in terminal and tell them the password stays invisible while typing. Wait for them to say it is done, then continue.

## 3. Create the show folder

Ask one question: what is the show or channel called? Then, in the folder they have open (or a new folder with that name if the open folder is not empty), create:

```
brand/     logo, fonts, music
raw/       originals, never edited
work/      transcripts, cut lists, previews
exports/   finished files
```

Write the rules file from `references/rules-template.md`, filling in the show name and the real FFmpeg path from `brew --prefix ffmpeg-full`. Name it `CLAUDE.md` in Claude Code and `AGENTS.md` in Codex. If the file already exists, add to it; do not overwrite.

## 4. Prove it

Run `sh scripts/proof.sh "<show folder>/exports"`. It makes a short clip with a spoken sentence, transcribes it with Whisper, and burns the captions in. On `PASS`, open `exports/proof.mp4` for the person (`open <path>`) and tell them: drop a video into `raw/` and say "edit this". On `FAIL`, read the output, fix the cause, and run it again. Setup is not done until this passes.

## 5. Finish

Give a short summary: what was installed, where the show folder is, and one sentence they can say next. If you installed new skills, tell them to start a new session so the skills load.

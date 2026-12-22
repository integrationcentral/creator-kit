#!/bin/sh
# Reports which video editing tools are present. Changes nothing. Exit 1 if a core tool is missing.
PATH="/opt/homebrew/opt/ffmpeg-full/bin:/usr/local/opt/ffmpeg-full/bin:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$PATH"
MODEL="$HOME/.cache/whisper.cpp/ggml-large-v3-turbo.bin"
miss=0
ok()   { printf 'OK       %s\n' "$1"; }
bad()  { printf 'MISSING  %s\n' "$1"; miss=1; }
opt()  { printf 'OPTIONAL %s\n' "$1"; }
has()  { command -v "$1" >/dev/null 2>&1; }
skill() { for d in "$HOME/.claude/skills" "$HOME/.agents/skills" "$HOME/.codex/skills"; do [ -d "$d/$1" ] && return 0; done; return 1; }

[ "$(uname -s)" = Darwin ] && ok "macOS $(uname -m)" || bad "macOS (this skill is Mac only for now)"
has brew && ok "Homebrew" || bad "Homebrew"
has node && ok "Node $(node -v)" || bad "Node"
if has python3 && python3 -c 'import sys; sys.exit(sys.version_info < (3,10))'; then ok "Python $(python3 -V | cut -d' ' -f2)"; else bad "Python 3.10 or newer (ffmpeg-skill needs it)"; fi
if has ffmpeg; then
  if ffmpeg -hide_banner -filters 2>/dev/null | grep -q ' subtitles '; then ok "FFmpeg with caption filters ($(command -v ffmpeg))"
  else bad "FFmpeg caption filters (plain ffmpeg found; ffmpeg-full is needed to burn in captions)"; fi
else bad "FFmpeg"; fi
has whisper-cli && ok "whisper.cpp" || bad "whisper.cpp"
[ -s "$MODEL" ] && ok "Whisper model large-v3-turbo" || bad "Whisper model at $MODEL"
has auto-editor && ok "auto-editor" || bad "auto-editor"
skill ffmpeg-skill && ok "ffmpeg-skill" || bad "ffmpeg-skill"
skill hyperframes && ok "HyperFrames skills" || bad "HyperFrames skills"
for t in yt-dlp scenedetect deep-filter whisperx; do has $t && ok "$t (optional)" || opt "$t not installed"; done
free=$(df -g "$HOME" | awk 'NR==2{print $4}'); [ "${free:-0}" -ge 5 ] && ok "${free} GB free" || bad "disk space (${free} GB free, about 5 GB needed)"
exit $miss

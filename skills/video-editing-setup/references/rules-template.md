# {{SHOW NAME}}: editing rules

## Tools on this Mac
- FFmpeg: always use `{{FFMPEG_FULL_PREFIX}}/bin/ffmpeg` (and `ffprobe` beside it). The plain `ffmpeg` cannot burn in captions.
- Transcription: `whisper-cli -m ~/.cache/whisper.cpp/ggml-large-v3-turbo.bin`
- Silence removal: `auto-editor`
- Skills: ffmpeg-skill for cuts and exports, HyperFrames for captions and motion graphics.

## Rules
- Never change or delete anything in `raw/`. Working files go in `work/`, finished files in `exports/`.
- Transcribe first. Show me the cut list and wait for my OK before rendering.
- Render a low-resolution preview first. Render full quality only after I approve it.
- Check every export after rendering: it plays, the length is right, the audio is in sync.

## Show
- Name: {{SHOW NAME}}
- Formats: (fill in as we go: lengths, aspect ratios, caption style)

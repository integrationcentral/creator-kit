#!/bin/sh
# Proof test: makes a short talking clip, transcribes it, burns in captions.
# Usage: proof.sh <output-folder>. Writes proof.mp4 there; leaves everything else alone.
set -e
PATH="/opt/homebrew/opt/ffmpeg-full/bin:/usr/local/opt/ffmpeg-full/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
OUT="${1:?give an output folder}"; mkdir -p "$OUT"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
say -o "$T/v.aiff" "My editing setup works. These captions were written by listening to my voice."
ffmpeg -v error -y -f lavfi -i "color=c=0x1d1d2b:s=1080x1920:r=30" -i "$T/v.aiff" -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac "$T/raw.mp4"
ffmpeg -v error -y -i "$T/raw.mp4" -ar 16000 -ac 1 "$T/a.wav"
whisper-cli -m "$HOME/.cache/whisper.cpp/ggml-large-v3-turbo.bin" -f "$T/a.wav" -osrt -of "$T/a" >/dev/null 2>&1
grep -qi "editing" "$T/a.srt" || { echo "FAIL: transcript did not contain the spoken words"; cat "$T/a.srt"; exit 1; }
# cd so the subtitles filter gets a path with no characters that need escaping
(cd "$T" && ffmpeg -v error -y -i raw.mp4 -vf "subtitles=a.srt:force_style='FontSize=14,Alignment=10'" -c:a copy out.mp4)
cp "$T/out.mp4" "$OUT/proof.mp4"
echo "PASS: $OUT/proof.mp4"

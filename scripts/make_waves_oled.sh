#!/usr/bin/env bash
# Crop waves.mp4 to the vertical OLED aspect (1:4), right-aligned in the
# left half, downscale, Bayer-dither to 1-bit, and pack QMK frames.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${1:-/home/nicho/Code/waves-android/app/src/main/res/raw/waves.mp4}"
FFMPEG="${FFMPEG:-/nix/store/wfdhrw2jxj59gllsf1kh70g7a1n6zyvs-ffmpeg-8.1.2-bin/bin/ffmpeg}"
FFPROBE="$(dirname "$FFMPEG")/ffprobe"

OLED_W=32
OLED_H=128
FPS=10

# 1920x1080 -> left half is 960px. 1:4 of 1080h is 270px.
# Right-align that strip inside the left half: x = 960 - 270 = 690.
CROP="crop=270:1080:690:0"

ASSETS="$ROOT/assets"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$ASSETS"

echo "source: $SRC"
"$FFPROBE" -v error -select_streams v:0 -show_entries stream=width,height,duration,r_frame_rate -of csv=p=0 "$SRC"

echo "crop 1:4, scale to ${OLED_W}x${OLED_H}..."
"$FFMPEG" -y -hide_banner -loglevel error -i "$SRC" \
  -vf "fps=${FPS},${CROP},scale=${OLED_W}:${OLED_H}:flags=lanczos,format=gray" \
  -pix_fmt gray -f rawvideo "$WORK/waves.gray"

python3 "$ROOT/scripts/pack_waves_frames.py" "$WORK/waves.gray" "$OLED_W" "$OLED_H" "$FPS" "$ROOT/lib"

echo "dithered gif..."
"$FFMPEG" -y -hide_banner -loglevel error \
  -f rawvideo -pix_fmt gray -s "${OLED_W}x${OLED_H}" -r "$FPS" -i "$WORK/waves.dither.gray" \
  -loop 0 "$ASSETS/waves_oled.gif"

echo "4x preview gif..."
"$FFMPEG" -y -hide_banner -loglevel error -i "$ASSETS/waves_oled.gif" \
  -vf "scale=128:512:flags=neighbor" -loop 0 "$ASSETS/waves_oled_preview.gif"

echo "done:"
ls -lh "$ASSETS/waves_oled.gif" "$ASSETS/waves_oled_preview.gif" "$ROOT/lib/waves.c" "$ROOT/lib/waves.h"

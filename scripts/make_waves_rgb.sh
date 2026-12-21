#!/usr/bin/env bash
# Map waves.mp4 across the Unicorne RGB matrix: left half = water, right half = sand.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="${1:-/home/nicho/Code/waves-android/app/src/main/res/raw/waves.mp4}"
FFMPEG="${FFMPEG:-/nix/store/wfdhrw2jxj59gllsf1kh70g7a1n6zyvs-ffmpeg-8.1.2-bin/bin/ffmpeg}"

FPS=10
ASSETS="$ROOT/assets"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$ASSETS"

echo "scale full frame to keyboard space 224x64..."
"$FFMPEG" -y -hide_banner -loglevel error -i "$SRC" \
  -vf "fps=${FPS},scale=224:64:flags=lanczos,format=rgb24" \
  -pix_fmt rgb24 -f rawvideo "$WORK/kb.rgb"

python3 "$ROOT/scripts/pack_waves_rgb.py" "$WORK/kb.rgb" "$FPS" "$ROOT/lib" "$ASSETS"

echo "palette png..."
"$FFMPEG" -y -hide_banner -loglevel error -i "$ASSETS/waves_rgb_palette.ppm" "$ASSETS/waves_rgb_palette.png"
rm -f "$ASSETS/waves_rgb_palette.ppm"

echo "keyboard preview gif..."
"$FFMPEG" -y -hide_banner -loglevel error -framerate "$FPS" -i "$WORK/rgb_preview/frame_%03d.ppm" \
  -loop 0 "$ASSETS/waves_rgb_preview.gif"

echo "done:"
ls -lh "$ASSETS/waves_rgb_preview.gif" "$ASSETS/waves_rgb_palette.png" "$ROOT/lib/waves_rgb.c" "$ROOT/lib/waves_rgb.h"

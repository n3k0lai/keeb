#!/usr/bin/env python3
"""Stretch, Bayer-dither, and pack 32x128 gray frames for a QMK OLED."""
from __future__ import annotations

import sys
from pathlib import Path

# 4x4 Bayer matrix scaled to 0..255 thresholds.
BAYER4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)
THRESH = tuple(tuple(int((v + 0.5) * 255 / 16) for v in row) for row in BAYER4)


def percentile(values: bytes, p: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((len(ordered) - 1) * p))))
    return ordered[idx]


def stretch_and_dither(frame: bytearray, black: int, white: int, width: int, height: int) -> bytearray:
    span = max(1, white - black)
    out = bytearray(len(frame))
    for y in range(height):
        row = y * width
        for x in range(width):
            g = frame[row + x]
            if g <= black:
                s = 0
            elif g >= white:
                s = 255
            else:
                s = (g - black) * 255 // span
            out[row + x] = 255 if s > THRESH[y & 3][x & 3] else 0
    return out


def pack_rot90(frame: bytes, width: int, height: int) -> bytearray:
    buf = bytearray(width * (height // 8))
    for y in range(height):
        row = y * width
        page = (y // 8) * width
        bit = 1 << (y % 8)
        for x in range(width):
            if frame[row + x] > 127:
                buf[page + x] |= bit
    return buf


def main() -> None:
    raw_path, width_s, height_s, fps_s, out_dir = sys.argv[1:]
    width, height, fps = int(width_s), int(height_s), int(fps_s)
    frame_px = width * height
    data = bytearray(Path(raw_path).read_bytes())
    count = len(data) // frame_px
    if count < 1 or len(data) != count * frame_px:
        raise SystemExit(f"unexpected raw size {len(data)} for {width}x{height}")

    sample = bytes(data[i] for i in range(0, len(data), 8))
    black = percentile(sample, 0.02)
    white = percentile(sample, 0.98)
    if white <= black:
        black, white = min(data), max(data)

    dithered = bytearray()
    packed = []
    lit_total = 0
    for i in range(count):
        frame = data[i * frame_px : (i + 1) * frame_px]
        mono = stretch_and_dither(frame, black, white, width, height)
        dithered.extend(mono)
        packed.append(pack_rot90(mono, width, height))
        lit_total += sum(1 for b in mono if b)
    frame_size = len(packed[0])

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    Path(raw_path).with_suffix(".dither.gray").write_bytes(dithered)

    (out / "waves.h").write_text(
        "#pragma once\n"
        "\n"
        "#include <stdint.h>\n"
        "\n"
        f"#define WAVES_FRAME_COUNT {count}\n"
        f"#define WAVES_FRAME_SIZE  {frame_size}\n"
        f"#define WAVES_FRAME_MS    {1000 // fps}\n"
        "\n"
        "extern const uint8_t waves_frames[WAVES_FRAME_COUNT][WAVES_FRAME_SIZE];\n"
    )

    lines = [
        '#include "waves.h"',
        "",
        "const uint8_t waves_frames[WAVES_FRAME_COUNT][WAVES_FRAME_SIZE] = {",
    ]
    for frame in packed:
        hexes = ", ".join(f"0x{b:02X}" for b in frame)
        lines.append(f"    {{{hexes}}},")
    lines.append("};")
    lines.append("")
    (out / "waves.c").write_text("\n".join(lines))
    print(
        f"packed {count} frames, {frame_size} bytes each, "
        f"stretch {black}-{white}, lit {100 * lit_total / (count * frame_px):.1f}%"
    )


if __name__ == "__main__":
    main()

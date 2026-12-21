#!/usr/bin/env python3
"""Map waves.mp4 onto Unicorne RGB-matrix LEDs.

Left half samples the left of the frame (teal water). Right half samples
the right (sand / foam). Halves are not mirrored. Colors are quantized
to an LED-readable teal→sand palette driven by each sample's luma and
water-vs-sand chroma.
"""
from __future__ import annotations

import sys
from pathlib import Path

# Boardsource Unicorne rgb_matrix.layout x,y. 27 left + 27 right.
LEDS = [
    (85, 16), (50, 13), (16, 20), (16, 38), (50, 48), (85, 52),
    (95, 63), (85, 39), (85, 21), (85, 4), (68, 2), (68, 19),
    (68, 37), (80, 58), (60, 55), (50, 35), (50, 13), (50, 0),
    (33, 3), (33, 20), (33, 37), (16, 42), (16, 24), (16, 7),
    (0, 7), (0, 24), (0, 41),
    (139, 16), (174, 13), (208, 20), (208, 38), (174, 48), (139, 52),
    (129, 63), (139, 39), (139, 21), (139, 4), (156, 2), (156, 19),
    (156, 37), (144, 58), (164, 55), (174, 35), (174, 13), (174, 0),
    (191, 3), (191, 20), (191, 37), (208, 42), (208, 24), (208, 7),
    (223, 7), (223, 24), (223, 41),
]

# Stylized RGB codes for WS2812: punchy teal water, warm sand, white splash.
PALETTE = [
    (0, 96, 88),      # 0 deep teal
    (0, 150, 132),    # 1 teal
    (8, 196, 172),    # 2 bright teal
    (72, 220, 200),   # 3 light water
    (186, 236, 224),  # 4 foam splash
    (168, 132, 88),   # 5 wet sand
    (204, 160, 96),   # 6 sand
    (232, 208, 160),  # 7 sunlit sand
]

FRAME_W = 224
FRAME_H = 64
SPLIT_X = 112
LED_COUNT = len(LEDS)
RADIUS = 4
BAYER4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


def clamp(v: int, lo: int = 0, hi: int = 255) -> int:
    return lo if v < lo else hi if v > hi else v


def sample_led(frame: bytes, x: int, y: int) -> tuple[int, int, int]:
    x0, x1 = max(0, x - RADIUS), min(FRAME_W - 1, x + RADIUS)
    y0, y1 = max(0, y - RADIUS), min(FRAME_H - 1, y + RADIUS)
    rs = gs = bs = n = 0
    for yy in range(y0, y1 + 1):
        row = yy * FRAME_W * 3
        for xx in range(x0, x1 + 1):
            i = row + xx * 3
            rs += frame[i]
            gs += frame[i + 1]
            bs += frame[i + 2]
            n += 1
    return (rs // n, gs // n, bs // n)


def luma(rgb: tuple[int, int, int]) -> int:
    r, g, b = rgb
    return (r + g * 2 + b) // 4


def water_score(rgb: tuple[int, int, int]) -> int:
    """Teal water is green-dominant; sand is nearly neutral."""
    r, g, _b = rgb
    return g - r


def quantize(rgb: tuple[int, int, int], x: int, y: int) -> int:
    t = (BAYER4[y & 3][x & 3] - 8) * 3
    y_luma = luma(rgb) + t
    water = water_score(rgb)
    if x < SPLIT_X:
        # Left half: always water. Luma walks the teal ramp (0-3).
        if y_luma < 90:
            return 0
        if y_luma < 110:
            return 1
        if y_luma < 130:
            return 2
        return 3
    # Right half: sand, with teal/foam washing in where the source is still watery.
    if water > 22:
        if y_luma < 125:
            return 2
        if y_luma < 145:
            return 3
        return 4
    if y_luma < 128:
        return 5
    if y_luma < 148:
        return 6
    return 7


def write_ppm(path: Path, width: int, height: int, pixels: bytes) -> None:
    path.write_bytes(f"P6\n{width} {height}\n255\n".encode("ascii") + pixels)


def main() -> None:
    raw_path, fps_s, out_lib, out_assets = sys.argv[1:]
    fps = int(fps_s)
    frame_sz = FRAME_W * FRAME_H * 3
    data = Path(raw_path).read_bytes()
    count = len(data) // frame_sz
    if count < 1 or len(data) != count * frame_sz:
        raise SystemExit(f"unexpected raw size {len(data)}")

    indices: list[list[int]] = []
    for fi in range(count):
        frame = data[fi * frame_sz : (fi + 1) * frame_sz]
        row = []
        for x, y in LEDS:
            row.append(quantize(sample_led(frame, x, y), x, y))
        indices.append(row)

    lib = Path(out_lib)
    assets = Path(out_assets)
    lib.mkdir(parents=True, exist_ok=True)
    assets.mkdir(parents=True, exist_ok=True)

    (lib / "waves_rgb.h").write_text(
        "#pragma once\n"
        "\n"
        "#include <stdint.h>\n"
        "\n"
        f"#define WAVES_RGB_LED_COUNT    {LED_COUNT}\n"
        f"#define WAVES_RGB_FRAME_COUNT  {count}\n"
        f"#define WAVES_RGB_PALETTE_SIZE {len(PALETTE)}\n"
        f"#define WAVES_RGB_FRAME_MS     {1000 // fps}\n"
        "\n"
        "extern const uint8_t waves_rgb_palette[WAVES_RGB_PALETTE_SIZE][3];\n"
        "extern const uint8_t waves_rgb_frames[WAVES_RGB_FRAME_COUNT][WAVES_RGB_LED_COUNT];\n"
    )

    pal_lines = ", ".join(f"{{{c[0]}, {c[1]}, {c[2]}}}" for c in PALETTE)
    frame_lines = ["    {" + ", ".join(str(v) for v in idxs) + "}," for idxs in indices]
    (lib / "waves_rgb.c").write_text(
        '#include "waves_rgb.h"\n'
        "\n"
        f"const uint8_t waves_rgb_palette[WAVES_RGB_PALETTE_SIZE][3] = {{{pal_lines}}};\n"
        "\n"
        "const uint8_t waves_rgb_frames[WAVES_RGB_FRAME_COUNT][WAVES_RGB_LED_COUNT] = {\n"
        + "\n".join(frame_lines)
        + "\n};\n"
    )

    scale = 4
    pw, ph = FRAME_W * scale, FRAME_H * scale
    work = Path(raw_path).parent / "rgb_preview"
    work.mkdir(exist_ok=True)
    radius = 8
    for fi, idxs in enumerate(indices):
        pix = bytearray(pw * ph * 3)
        for led_i, idx in enumerate(idxs):
            cx = LEDS[led_i][0] * scale + scale // 2
            cy = LEDS[led_i][1] * scale + scale // 2
            r, g, b = PALETTE[idx]
            r2 = radius * radius
            for yy in range(cy - radius, cy + radius + 1):
                if yy < 0 or yy >= ph:
                    continue
                dy = yy - cy
                for xx in range(cx - radius, cx + radius + 1):
                    if 0 <= xx < pw and dy * dy + (xx - cx) * (xx - cx) <= r2:
                        i = (yy * pw + xx) * 3
                        pix[i : i + 3] = bytes((r, g, b))
        write_ppm(work / f"frame_{fi:03d}.ppm", pw, ph, bytes(pix))

    sw = 48 * len(PALETTE)
    swatch = bytearray(sw * 48 * 3)
    for i, (r, g, b) in enumerate(PALETTE):
        for y in range(48):
            for x in range(48):
                j = (y * sw + i * 48 + x) * 3
                swatch[j : j + 3] = bytes((r, g, b))
    write_ppm(assets / "waves_rgb_palette.ppm", sw, 48, bytes(swatch))

    mid = count // 2
    print("palette:")
    for i, c in enumerate(PALETTE):
        print(f"  [{i}] #{c[0]:02X}{c[1]:02X}{c[2]:02X}  rgb{c}")
    print("mid-frame left ", indices[mid][:27])
    print("mid-frame right", indices[mid][27:])
    print(f"packed {count} frames x {LED_COUNT} leds")
    print(f"preview ppms: {work}")


if __name__ == "__main__":
    main()

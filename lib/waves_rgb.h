#pragma once

#include <stdint.h>

#define WAVES_RGB_LED_COUNT    54
#define WAVES_RGB_FRAME_COUNT  108
#define WAVES_RGB_PALETTE_SIZE 8
#define WAVES_RGB_FRAME_MS     100

extern const uint8_t waves_rgb_palette[WAVES_RGB_PALETTE_SIZE][3];
extern const uint8_t waves_rgb_frames[WAVES_RGB_FRAME_COUNT][WAVES_RGB_LED_COUNT];

#pragma once

#include <stdint.h>

#define WAVES_FRAME_COUNT 108
#define WAVES_FRAME_SIZE  512
#define WAVES_FRAME_MS    100

extern const uint8_t waves_frames[WAVES_FRAME_COUNT][WAVES_FRAME_SIZE];

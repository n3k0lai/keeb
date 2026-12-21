// Custom RGB matrix effect: waves.mp4 mapped across both halves.
// Left LEDs sample the teal water; right LEDs sample sand/foam.
// !!! DO NOT ADD #pragma once !!!

RGB_MATRIX_EFFECT(WAVES)

#ifdef RGB_MATRIX_CUSTOM_EFFECT_IMPLS

#include "lib/waves_rgb.h"

static bool WAVES(effect_params_t* params) {
    RGB_MATRIX_USE_LIMITS(led_min, led_max);

    const uint8_t  frame = (timer_read32() / WAVES_RGB_FRAME_MS) % WAVES_RGB_FRAME_COUNT;
    const uint8_t  v     = rgb_matrix_config.hsv.v;
    const uint8_t *idx   = waves_rgb_frames[frame];

    for (uint8_t i = led_min; i < led_max; i++) {
        if (i >= WAVES_RGB_LED_COUNT) {
            break;
        }
        const uint8_t *c = waves_rgb_palette[idx[i]];
        rgb_matrix_set_color(i, (c[0] * v) / 255, (c[1] * v) / 255, (c[2] * v) / 255);
    }
    return rgb_matrix_check_finished_leds(led_max);
}

#endif

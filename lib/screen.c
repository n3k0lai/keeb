#include QMK_KEYBOARD_H
#include "lib/layer.h"
#include "lib/waves.h"

#ifdef OLED_ENABLE

oled_rotation_t oled_init_user(oled_rotation_t rotation) {
    return OLED_ROTATION_90;
}

static void render_waves(void) {
    const uint8_t frame = (timer_read32() / WAVES_FRAME_MS) % WAVES_FRAME_COUNT;
    oled_write_raw((const char *)waves_frames[frame], WAVES_FRAME_SIZE);
}

static void render_layer(void) {
    oled_clear();
    switch (get_highest_layer(layer_state)) {
        case NUMERIC:
            oled_write_P(PSTR("NUM\n"), false);
            break;
        case UTIL:
            oled_write_P(PSTR("UTIL\n"), false);
            break;
        default:
            oled_write_P(PSTR("??\n"), false);
            break;
    }
}

bool oled_task_user(void) {
    if (get_highest_layer(layer_state) == BASE) {
        render_waves();
    } else {
        render_layer();
    }
    return false;
}

#endif

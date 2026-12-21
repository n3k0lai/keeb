#include QMK_KEYBOARD_H
#include "lib/layer.h"

#ifdef POINTING_DEVICE_ENABLE

static bool scrolling = false;

report_mouse_t pointing_device_task_user(report_mouse_t mouse_report) {
    if (scrolling) {
        mouse_report.h = mouse_report.x;
        mouse_report.v = mouse_report.y;
        mouse_report.x = 0;
        mouse_report.y = 0;
    }
    return mouse_report;
}

layer_state_t layer_state_set_user(layer_state_t state) {
    scrolling = layer_state_cmp(state, UTIL);
    return state;
}

#endif

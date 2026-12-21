# START-MUGUR-REGION

FORCE_NKRO       = yes
LEADER_ENABLE    = no
TAP_DANCE_ENABLE = no
COMBO_ENABLE     = no

# END-MUGUR-REGION

RGBLIGHT_ENABLE    = no
RGB_MATRIX_ENABLE  = yes # WS2812 # per-key RGB and underglow
RGB_MATRIX_CUSTOM_USER = yes

UNICODE_ENABLE     = yes

OLED_ENABLE        = yes

# HID gamepad joystick is the wrong feature; the FJ08K is a mouse.
JOYSTICK_ENABLE    = no
POINTING_DEVICE_ENABLE = yes
POINTING_DEVICE_DRIVER = analog_joystick
MOUSEKEY_ENABLE    = yes
CONSOLE_ENABLE     = no  # debug info

VIA_ENABLE         = no  # to enable configuraiton with VIA

SRC += lib/joystick.c
SRC += lib/screen.c
SRC += lib/waves.c
SRC += lib/waves_rgb.c

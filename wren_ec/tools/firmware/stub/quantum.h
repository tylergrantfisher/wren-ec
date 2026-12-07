/* Host stubs: declarations copied from qmk_firmware (platforms/chibios/gpio.h, platforms/timer.h, quantum/keyboard.h, quantum/quantum.h, quantum/eeconfig.h, quantum/keycodes.h, quantum/action.h) */
#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
typedef uint32_t pin_t;                     /* ioline_t on ChibiOS */
enum { A2 = 2, A3 = 3, A6 = 6, A8 = 8, A9 = 9, B0 = 16, B4 = 20, B5 = 21, B6 = 22, B7 = 23 };
typedef uint8_t matrix_row_t;               /* MATRIX_COLS 8 */
void palSetLineMode(pin_t line, uint32_t mode);
#define PAL_MODE_INPUT_ANALOG 3u
void gpio_write_pin_high(pin_t pin);
void gpio_write_pin_low(pin_t pin);
void gpio_write_pin(pin_t pin, uint8_t level);
void gpio_set_pin_output(pin_t pin);
void gpio_set_pin_output_open_drain(pin_t pin);
void wait_us(uint32_t us);
void wait_ms(uint32_t ms);
uint32_t timer_read32(void);
uint32_t timer_elapsed32(uint32_t last);
bool is_keyboard_master(void);
typedef struct { struct { bool pressed; } event; } keyrecord_t;
bool process_record_user(uint16_t keycode, keyrecord_t *record);
void keyboard_post_init_user(void);
void eeconfig_init_user(void);
void eeconfig_init_kb(void);
void keyboard_post_init_kb(void);
bool process_record_kb(uint16_t keycode, keyrecord_t *record);
void matrix_init_custom(void);
bool matrix_scan_custom(matrix_row_t current_matrix[]);
enum qk_keycode_defines { QK_KB_0 = 0x7E00 };

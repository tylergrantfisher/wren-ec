#pragma once
#include <stdint.h>
typedef struct { uint16_t input; uint8_t adc; } adc_mux;   /* platforms/chibios/drivers/analog.h */
adc_mux pinToMux(pin_t pin);
int16_t adc_read(adc_mux mux);

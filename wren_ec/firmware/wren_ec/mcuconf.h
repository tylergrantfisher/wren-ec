// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
#pragma once

#include_next <mcuconf.h>

/* ADC1 reads the EC sense amplifier on A3 */
#undef STM32_ADC_USE_ADC1
#define STM32_ADC_USE_ADC1 TRUE

/* USART2 (A2, AF7) carries the split link */
#undef STM32_SERIAL_USE_USART2
#define STM32_SERIAL_USE_USART2 TRUE

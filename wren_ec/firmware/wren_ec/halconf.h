// Copyright 2026 Wren EC
// SPDX-License-Identifier: GPL-2.0-or-later
// EC sensing follows Cipulot's EC60 and keyboards/cipulot/common in QMK (GPL-2.0-or-later).
#pragma once

#define HAL_USE_ADC TRUE
#define HAL_USE_SERIAL TRUE

#include_next <halconf.h>

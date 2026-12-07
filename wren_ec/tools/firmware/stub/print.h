#pragma once
int print_printf(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
#define uprintf print_printf
#define print(s) print_printf("%s", s)

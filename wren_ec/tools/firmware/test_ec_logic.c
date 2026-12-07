// Host unit tests for firmware/wren_ec/ec_logic.c
// cc -std=c11 -Wall -Wextra -Werror -I../../firmware/wren_ec test_ec_logic.c ../../firmware/wren_ec/ec_logic.c
#include <stdio.h>
#include <string.h>
#include "config.h"
#include "ec_logic.h"

static int fails = 0, checks = 0;
#define CHECK(c, ...) do { checks++; if (!(c)) { fails++; printf("FAIL %s:%d: ", __FILE__, __LINE__); printf(__VA_ARGS__); printf("\n"); } } while (0)

static void fill_floor(ec_state_t *s, uint16_t f) {
    for (int r = 0; r < EC_ROWS; r++) for (int c = 0; c < EC_COLS; c++) s->noise_floor[r][c] = f;
}

int main(void) {
    ec_state_t s; memset(&s, 0, sizeof s);

    /* used positions: 17 keys per half */
    int used = 0; for (int r = 0; r < EC_ROWS; r++) for (int c = 0; c < EC_COLS; c++) used += ec_is_used(r, c);
    CHECK(used == 17, "used positions %d", used);

    /* rescale = Cipulot rescale(level, 0, 1023, floor, bottom) */
    CHECK(ec_rescale(550, 100, 1023) == 100 + 550 * 923 / 1023, "rescale %u", ec_rescale(550, 100, 1023));
    CHECK(ec_rescale(0, 100, 1023) == 100 && ec_rescale(1023, 100, 1023) == 1023, "rescale ends");
    CHECK(ec_rescale(550, 500, 400) == 500, "rescale guard");

    /* uncalibrated keys use the default bottom-out reading */
    fill_floor(&s, 100); ec_recompute_all(&s);
    CHECK(s.act[1][2] == ec_rescale(EC_ACTUATION_LEVEL, 100, EC_DEFAULT_BOTTOMING_READING), "uncal act %u", s.act[1][2]);
    CHECK(s.rel[1][2] < s.act[1][2], "hysteresis rel %u act %u", s.rel[1][2], s.act[1][2]);
    CHECK(ec_needs_calibration(&s), "needs calibration at first boot");

    /* press / release with hysteresis */
    uint16_t A = s.act[1][2], R = s.rel[1][2];
    bool p = false;
    p = ec_update(&s, 1, 2, A, p);     CHECK(!p, "at act: not pressed (strictly above)");
    p = ec_update(&s, 1, 2, A + 1, p); CHECK(p, "above act: pressed");
    p = ec_update(&s, 1, 2, R, p);     CHECK(p, "at rel: still pressed");
    p = ec_update(&s, 1, 2, (R + A) / 2, p); CHECK(p, "between rel and act: stays pressed");
    p = ec_update(&s, 1, 2, R - 1, p); CHECK(!p, "below rel: released");
    p = ec_update(&s, 1, 2, (R + A) / 2, p); CHECK(!p, "between rel and act: stays released");

    /* noise floor follows a large drop, ignores small ones and rises */
    ec_update(&s, 0, 3, 100 - EC_NOISE_FLOOR_THRESHOLD, false); CHECK(s.noise_floor[0][3] == 100, "drop of exactly threshold ignored");
    ec_update(&s, 0, 3, 100 - EC_NOISE_FLOOR_THRESHOLD - 1, false); CHECK(s.noise_floor[0][3] == 49, "large drop followed: %u", s.noise_floor[0][3]);
    CHECK(s.act[0][3] == ec_rescale(EC_ACTUATION_LEVEL, 49, EC_DEFAULT_BOTTOMING_READING), "thresholds recomputed");
    ec_update(&s, 0, 3, 300, false); CHECK(s.noise_floor[0][3] == 49, "floor never rises at runtime");
    ec_update(&s, 0, 4, 10, true);  CHECK(s.noise_floor[0][4] == 100, "floor not moved while pressed");
    fill_floor(&s, 100); ec_recompute_all(&s);

    /* calibration: no reports, completes only when every key was pressed and all are released */
    uint16_t cur[EC_ROWS][EC_COLS]; memset(cur, 0, sizeof cur);
    ec_calibration_start(&s);
    CHECK(!ec_update(&s, 0, 0, 1000, false), "no key reports while calibrating (unused position, so no key data changes)");
    int n = 0;
    for (int r = 0; r < EC_ROWS; r++) for (int c = 0; c < EC_COLS; c++) {
        if (!ec_is_used(r, c)) continue;
        if (++n == 17) continue;              /* leave the last key unpressed */
        ec_update(&s, r, c, 600 + r * 10 + c, false);
    }
    CHECK(!ec_calibration_complete(&s, cur), "incomplete with one key never pressed");
    /* press the last key (row 2, col 7) but keep it held */
    ec_update(&s, 2, 7, 650, false); cur[2][7] = 650;
    CHECK(!ec_calibration_complete(&s, cur), "incomplete while a key is held");
    cur[2][7] = 110;
    CHECK(ec_calibration_complete(&s, cur), "complete once all pressed and released");
    uint8_t got = ec_calibration_finish(&s);
    CHECK(got == 17 && !s.calibrating, "finish stored %u keys", got);
    CHECK(s.bottom[1][2] == 612 && s.act[1][2] == ec_rescale(EC_ACTUATION_LEVEL, 100, 612), "calibrated act %u", s.act[1][2]);
    CHECK(s.bottom[0][0] == 0, "unused position untouched");
    CHECK(!ec_needs_calibration(&s), "calibrated");

    /* a key not pressed in a later calibration keeps its old reading */
    ec_calibration_start(&s);
    ec_update(&s, 1, 2, 700, false);
    got = ec_calibration_finish(&s);
    CHECK(got == 1 && s.bottom[1][2] == 700 && s.bottom[1][3] == 613, "partial recalibration %u %u %u", got, s.bottom[1][2], s.bottom[1][3]);

    /* a light touch (below floor + threshold) is not taken as bottom-out */
    ec_calibration_start(&s);
    ec_update(&s, 1, 4, 100 + EC_BOTTOMING_CALIBRATION_THRESHOLD, false);
    ec_calibration_finish(&s);
    CHECK(s.bottom[1][4] == 614, "light touch ignored: %u", s.bottom[1][4]);

    /* a stale calibration below floor + threshold falls back to the default */
    s.bottom[1][5] = 150; ec_recompute(&s, 1, 5);
    CHECK(s.act[1][5] == ec_rescale(EC_ACTUATION_LEVEL, 100, EC_DEFAULT_BOTTOMING_READING), "stale bottom ignored");

    /* every pressed reading above act registers, at every used key, after calibration */
    int okk = 0;
    for (int r = 0; r < EC_ROWS; r++) for (int c = 0; c < EC_COLS; c++) if (ec_is_used(r, c)) okk += ec_update(&s, r, c, s.bottom[r][c] >= s.noise_floor[r][c] + EC_BOTTOMING_CALIBRATION_THRESHOLD ? s.bottom[r][c] : EC_DEFAULT_BOTTOMING_READING, false);
    CHECK(okk == 17, "bottomed keys register: %d", okk);

    printf("%d/%d checks passed\n", checks - fails, checks);
    return fails != 0;
}

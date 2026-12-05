#include <Arduino.h>

#ifndef NOAH_BUILD_STAGE
#define NOAH_BUILD_STAGE 0
#endif

#if NOAH_BUILD_STAGE == 1
#include "stages/stage1_board_check.h"
static noah::stages::Stage1BoardCheck g_app;
#elif NOAH_BUILD_STAGE == 2
#include "stages/stage2_openloop.h"
static noah::stages::Stage2OpenLoop g_app;
#elif NOAH_BUILD_STAGE == 3
#include "stages/stage3_current_sense.h"
static noah::stages::Stage3CurrentSense g_app;
#elif NOAH_BUILD_STAGE == 4
#include "stages/stage4_torque_foc.h"
static noah::stages::Stage4TorqueFoc g_app;
#elif NOAH_BUILD_STAGE == 5
#include "stages/stage5_can_test.h"
static noah::stages::Stage5CanTest g_app;
#else
#include "stages/stage0_production_app.h"
static noah::stages::Stage0ProductionApp g_app;
#endif

void setup() {
    g_app.setup();
}

void loop() {
    g_app.loop();
}

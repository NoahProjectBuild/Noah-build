#pragma once

#include <cmath>
#include <limits>

namespace noah::core {

// Board1 v1.0 VBUS_SENSE divider: R1 = 100 kOhm (VM), R2 = 10 kOhm (GND) -> ratio 11:1.
inline constexpr float kVbusDividerGain = 11.0f;

// Board1 v1.0 NTC divider: R14 = 10 kOhm (+3V3), R15 = NCP18XH103F03RB (10k @ 25C, B=3380K).
inline constexpr float kNtcPullupOhm = 10000.0f;
inline constexpr float kNtcR25Ohm = 10000.0f;
inline constexpr float kNtcBetaK = 3380.0f;
inline constexpr float kKelvinOffset = 273.15f;

// TODO(1C-1): Convert ADC millivolts to VM bus voltage (V).
// Refer to firmware/actuator_esp32s3/guides/GUIDE_1C1_ANALOG_SENSORS.md
inline float vbus_from_adc_mv(float adc_mv) {
    (void)adc_mv;
    return 0.0f;
}

// TODO(1C-1): Convert NTC divider ADC millivolts to MOSFET temperature (degC).
// Return std::numeric_limits<float>::quiet_NaN() if adc_mv <= 5.0f or adc_mv >= vcc_mv - 5.0f.
inline float ntc_celsius_from_adc_mv(float adc_mv, float vcc_mv = 3300.0f) {
    (void)adc_mv;
    (void)vcc_mv;
    return 0.0f;
}

// TODO(1C-1): Convert DRV8323RS SOx output (mV) to phase current (A).
inline float phase_current_from_so_mv(
    float so_mv,
    float offset_mv = 1650.0f,
    float gain_vv = 10.0f,
    float r_shunt_ohm = 0.005f) {
    (void)so_mv;
    (void)offset_mv;
    (void)gain_vv;
    (void)r_shunt_ohm;
    return 0.0f;
}
} // namespace noah::core

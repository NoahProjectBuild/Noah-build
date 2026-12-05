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
    if (adc_mv <= 0.0f) {
        return 0.0f;
    }
    return (adc_mv * 0.001f) * kVbusDividerGain; // adc_mv(mV) -> V -> Vbus(V), adc_mv is raw value from ADC, which is divided by 11
}

// TODO(1C-1): Convert NTC divider ADC millivolts to MOSFET temperature (degC).
// Return std::numeric_limits<float>::quiet_NaN() if adc_mv <= 5.0f or adc_mv >= vcc_mv - 5.0f.
inline float ntc_celsius_from_adc_mv(float adc_mv, float vcc_mv = 3300.0f) {
    if (adc_mv <= 5.0f || adc_mv >= vcc_mv - 5.0f) {
        return std::numeric_limits<float>::quiet_NaN();
    }
    const float r_ntc = kNtcPullupOhm * (adc_mv / (vcc_mv - adc_mv));
    const float inv_t = (1.0f / (25.0f + kKelvinOffset) + (std::log(r_ntc / kNtcR25Ohm) / kNtcBetaK));
    return (1.0f / inv_t) - kKelvinOffset;
}

// TODO(1C-1): Convert DRV8323RS SOx output (mV) to phase current (A).
inline float phase_current_from_so_mv(
    float so_mv,
    float offset_mv = 1650.0f,
    float gain_vv = 10.0f,
    float r_shunt_ohm = 0.005f)
    {
        const float denom = gain_vv * r_shunt_ohm;
        if (denom <= 0.0f) {
            return 0.0f; // prevent dividing by 0
        }
        const float diff_v = (so_mv - offset_mv) * 0.001f;
        return diff_v / denom;
    }    
} // namespace noah::core

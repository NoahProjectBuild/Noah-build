#pragma once

#include <cstdint>

namespace noah::config {

// Power Stage & Current Sensing (Board1 v1.0)
inline constexpr float kNominalVbusV        = 24.0f;
inline constexpr float kShuntResistorOhm    = 0.005f;   // 5 mOhm 3W (PA2512FKE7T0R005E)
inline constexpr int   kDrvCsaGainVv        = 10;       // 10 V/V -> 50 mV/A, +-33A linear
inline constexpr long  kPwmFrequencyHz      = 25000L;   // 25 kHz center-aligned MCPWM
inline constexpr float kPwmDeadZone         = 0.02f;    // 2% dead-time in 6-PWM
inline constexpr float kMaxDutyVoltageRatio = 0.92f;    // Preserves low-side shunt sampling window

// Motor & QDD Reducer Defaults (5010 360KV + 7.0:1 Herringbone Planetary 12/30/72)
inline constexpr uint8_t kDefaultNodeId      = 1;
inline constexpr int     kDefaultPolePairs   = 7;       // 12N14P 5010 360KV
inline constexpr float   kDefaultPhaseROhm   = 0.12f;
inline constexpr float   kDefaultKtNmPerA    = 0.025f;
inline constexpr float   kDefaultGearRatio   = 7.0f;    // 7.0:1 (Phase 1B herringbone, ICD-ACT-1B)
inline constexpr float   kDefaultGearEff     = 0.88f;

// Safe Bench & Operational Limits
inline constexpr float kDefaultCurrentLimitA = 25.0f;   // 1C-0: ICD spec 25 A continuous
inline constexpr float kMaxCurrentLimitA     = 25.0f;
inline constexpr float kDefaultTorqueLimitNm = 6.0f;    // 1C-0: ICD spec 6.0 Nm joint
inline constexpr float kCalibVoltageAlignV   = 2.5f;
inline constexpr float kOpenLoopDefaultV     = 1.5f;

// CAN Bus (TWAI @ 1 Mbps)
inline constexpr uint32_t kCanBitrateBps     = 1000000u;

}  // namespace noah::config

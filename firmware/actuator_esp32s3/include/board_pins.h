#pragma once

// Exact GPIO pinout for Noah QDD FOC v1.0 (Board1, ESP32-S3-WROOM-1-N8).
// Verified against docs/HARDWARE_1A_ACTUATOR_PCB.md.
// NOTE: Board1 swapped ENC_CS (21) and STAT_LED (14) relative to the early draft.

namespace noah::pins {

// Analog Inputs (ADC1 ONLY: GPIO1..10; ADC2 is avoided for stability).
inline constexpr int kPinSoA       = 1;   // ADC1_CH0 - Phase A low-side shunt amp
inline constexpr int kPinSoB       = 2;   // ADC1_CH1 - Phase B low-side shunt amp
inline constexpr int kPinSoC       = 4;   // ADC1_CH3 - Phase C low-side shunt amp
inline constexpr int kPinVbusSense = 5;   // ADC1_CH4 - 1/11 VM voltage divider
inline constexpr int kPinNtcTemp   = 6;   // ADC1_CH5 - MOSFET NTC thermistor

// 6-PWM Gate Drive (MCPWM Group 0)
inline constexpr int kPinInhA = 7;
inline constexpr int kPinInlA = 8;
inline constexpr int kPinInhB = 9;
inline constexpr int kPinInlB = 10;
inline constexpr int kPinInhC = 11;
inline constexpr int kPinInlC = 15;

// MT6701CT-ACD-R Magnetic Encoder (SPI2_HOST, 3-wire SSI)
inline constexpr int kPinEncClk  = 12;
inline constexpr int kPinEncMiso = 13;
inline constexpr int kPinEncCs   = 21;    // Board1 actual routed pin

// DRV8323RSRGZR Gate Driver (SPI3_HOST + control)
inline constexpr int kPinDrvMosi   = 38;
inline constexpr int kPinDrvMiso   = 39;
inline constexpr int kPinDrvSclk   = 40;
inline constexpr int kPinDrvCs     = 41;
inline constexpr int kPinDrvEnable = 42;
inline constexpr int kPinDrvNfault = 16;  // Active LOW, external 10k pull-up

// CAN Bus (TWAI + SN65HVD230DR, 1 Mbps)
inline constexpr int kPinCanTx = 17;
inline constexpr int kPinCanRx = 18;

// Status & Boot
inline constexpr int kPinStatLed = 14;    // Board1 actual routed pin
inline constexpr int kPinBootBtn = 0;     // Strapping pin (input only)

// Compile-time safety checks for ESP32-S3-WROOM-1-N8.
constexpr bool is_adc1_pin(int gpio) {
    return gpio >= 1 && gpio <= 10;
}

constexpr bool is_reserved_or_strapping_output(int gpio) {
    // Strapping: 0, 3, 45, 46; SPI Flash / PSRAM: 26..37; USB D-/D+: 19, 20
    return gpio == 0 || gpio == 3 || gpio == 45 || gpio == 46 ||
           (gpio >= 26 && gpio <= 37) || gpio == 19 || gpio == 20;
}

static_assert(is_adc1_pin(kPinSoA), "SOA must be on ADC1");
static_assert(is_adc1_pin(kPinSoB), "SOB must be on ADC1");
static_assert(is_adc1_pin(kPinSoC), "SOC must be on ADC1");
static_assert(is_adc1_pin(kPinVbusSense), "VBUS_SENSE must be on ADC1");
static_assert(is_adc1_pin(kPinNtcTemp), "NTC_TEMP must be on ADC1");

static_assert(!is_reserved_or_strapping_output(kPinInhA));
static_assert(!is_reserved_or_strapping_output(kPinInlA));
static_assert(!is_reserved_or_strapping_output(kPinInhB));
static_assert(!is_reserved_or_strapping_output(kPinInlB));
static_assert(!is_reserved_or_strapping_output(kPinInhC));
static_assert(!is_reserved_or_strapping_output(kPinInlC));
static_assert(!is_reserved_or_strapping_output(kPinEncCs));
static_assert(!is_reserved_or_strapping_output(kPinDrvCs));
static_assert(!is_reserved_or_strapping_output(kPinDrvEnable));
static_assert(!is_reserved_or_strapping_output(kPinCanTx));
static_assert(!is_reserved_or_strapping_output(kPinStatLed));

}  // namespace noah::pins

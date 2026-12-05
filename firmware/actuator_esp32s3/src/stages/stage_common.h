#pragma once

#include <Arduino.h>
#include <WiFi.h>
#include "esp_bt.h"
#include "board_pins.h"
#include "actuator_config.h"
#include "core/analog_sensors.h"
#include "drivers/drv8323_spi_esp32.h"
#include "drivers/mt6701_ssi_esp32.h"

namespace noah::stages {

inline void disable_radios_for_ldo_headroom() {
    WiFi.mode(WIFI_OFF);
    btStop();
}

inline void init_status_led_and_adc() {
    pinMode(noah::pins::kPinStatLed, OUTPUT);
    digitalWrite(noah::pins::kPinStatLed, LOW);
    analogReadResolution(12);
    analogSetPinAttenuation(noah::pins::kPinVbusSense, ADC_11db);
    analogSetPinAttenuation(noah::pins::kPinNtcTemp, ADC_11db);
}

inline float read_vbus_volts() {
    const uint32_t mv = analogReadMilliVolts(noah::pins::kPinVbusSense);
    return noah::core::vbus_from_adc_mv(static_cast<float>(mv));
}

inline float read_ntc_celsius() {
    const uint32_t mv = analogReadMilliVolts(noah::pins::kPinNtcTemp);
    return noah::core::ntc_celsius_from_adc_mv(static_cast<float>(mv));
}

inline const char* field_status_str(noah::core::Mt6701FieldStatus st) {
    switch (st) {
        case noah::core::Mt6701FieldStatus::kNormal:    return "NORMAL";
        case noah::core::Mt6701FieldStatus::kTooStrong: return "TOO_STRONG";
        case noah::core::Mt6701FieldStatus::kTooWeak:   return "TOO_WEAK";
        default:                                       return "RESERVED";
    }
}

inline void print_drv_regs(noah::drivers::NoahDRV8323Driver& drv) {
    uint16_t regs[7] = {0};
    drv.readAllRegs(regs);
    char fault_buf[128] = {0};
    noah::core::drv8323_decode_faults(regs[0], regs[1], fault_buf, sizeof(fault_buf));
    Serial.printf("[DRV8323] R0=0x%03X R1=0x%03X R2=0x%03X R3=0x%03X R4=0x%03X R5=0x%03X R6=0x%03X | nFAULT=%d | Faults: %s\n",
                  regs[0], regs[1], regs[2], regs[3], regs[4], regs[5], regs[6],
                  drv.isFaultPinActive() ? 0 : 1, fault_buf);
}

}  // namespace noah::stages

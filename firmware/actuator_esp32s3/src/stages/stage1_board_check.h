#pragma once

#include "stages/stage_common.h"

namespace noah::stages {

// Stage 1: Safe Hardware Bring-Up Check (MOSFET PWM pins forced LOW).
class Stage1BoardCheck {
public:
    void setup() {
        Serial.begin(115200);
        disable_radios_for_ldo_headroom();
        init_status_led_and_adc();

        // Force all 6-PWM gate inputs LOW before enabling DRV8323.
        const int pwm_pins[6] = {
            noah::pins::kPinInhA, noah::pins::kPinInlA,
            noah::pins::kPinInhB, noah::pins::kPinInlB,
            noah::pins::kPinInhC, noah::pins::kPinInlC,
        };
        for (int p : pwm_pins) {
            pinMode(p, OUTPUT);
            digitalWrite(p, LOW);
        }

        enc_.begin();
        drv_.begin();

        delay(300);
        Serial.println("\n=== Noah Stage 1: Safe Hardware Check ===");
        Serial.println("Commands: 'drv on' | 'drv off' | 'regs' | 'clr'");
    }

    void loop() {
        handle_serial();
        const uint32_t now = millis();
        if (now - last_print_ms_ >= 500) {
            last_print_ms_ = now;
            digitalWrite(noah::pins::kPinStatLed, !digitalRead(noah::pins::kPinStatLed));

            const auto frame = enc_.readFrame();
            const float vbus = read_vbus_volts();
            const float temp = read_ntc_celsius();
            Serial.printf("VBUS=%.2fV | NTC=%.1fC | ENC raw=%5u (%.2f deg) CRC=%s Mag=%s Loss=%d | DRV_EN=%d nFAULT=%d\n",
                          vbus, temp, frame.raw_angle, frame.angle_rad * 57.29578f,
                          frame.crc_ok ? "OK" : "ERR", field_status_str(frame.field_status),
                          frame.track_loss ? 1 : 0, drv_.isEnabled() ? 1 : 0,
                          drv_.isFaultPinActive() ? 0 : 1);
        }
    }

private:
    void handle_serial() {
        if (!Serial.available()) return;
        String line = Serial.readStringUntil('\n');
        line.trim();
        if (line == "drv on") {
            drv_.setEnabled(true);
            const bool ok = drv_.configureDefault(noah::config::kDrvCsaGainVv);
            Serial.printf("DRV8323 enabled & configured (ok=%d, expected R6=0x%03X)\n",
                          ok ? 1 : 0, noah::core::drv8323_build_csa_ctrl(noah::config::kDrvCsaGainVv, false));
            print_drv_regs(drv_);
        } else if (line == "drv off") {
            drv_.setEnabled(false);
            Serial.println("DRV8323 disabled (sleep)");
        } else if (line == "regs") {
            print_drv_regs(drv_);
        } else if (line == "clr") {
            drv_.clearLatchedFaults();
            print_drv_regs(drv_);
        }
    }

    noah::drivers::NoahMT6701Sensor enc_{noah::pins::kPinEncClk, noah::pins::kPinEncMiso, noah::pins::kPinEncCs};
    noah::drivers::NoahDRV8323Driver drv_{
        noah::pins::kPinDrvMosi, noah::pins::kPinDrvMiso, noah::pins::kPinDrvSclk,
        noah::pins::kPinDrvCs, noah::pins::kPinDrvEnable, noah::pins::kPinDrvNfault};
    uint32_t last_print_ms_ = 0;
};

}  // namespace noah::stages

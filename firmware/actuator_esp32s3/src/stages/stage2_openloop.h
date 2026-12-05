#pragma once

#include <SimpleFOC.h>
#include "stages/stage_common.h"

namespace noah::stages {

// Stage 2: Open-Loop Spin & Pole-Pair / Phase-Order Verification.
class Stage2OpenLoop {
public:
    void setup() {
        Serial.begin(115200);
        disable_radios_for_ldo_headroom();
        init_status_led_and_adc();

        enc_.init();
        drv_.begin();
        drv_.setEnabled(true);
        drv_.configureDefault(noah::config::kDrvCsaGainVv);

        const float vbus = read_vbus_volts();
        driver_.voltage_power_supply = (vbus > 6.0f) ? vbus : noah::config::kNominalVbusV;
        driver_.voltage_limit = 3.0f;
        driver_.pwm_frequency = noah::config::kPwmFrequencyHz;
        driver_.dead_zone = noah::config::kPwmDeadZone;
        driver_.init();

        motor_.linkDriver(&driver_);
        motor_.voltage_limit = target_voltage_;
        motor_.controller = MotionControlType::velocity_openloop;
        motor_.init();

        Serial.println("\n=== Noah Stage 2: Open-Loop Spin & Pole-Pair Check ===");
        Serial.println("Commands: 'v <volts>' (default 1.5) | 'w <rad/s>' (default 2.0) | 'stop'");
    }

    void loop() {
        handle_serial();
        motor_.move(target_vel_);
        enc_.update();

        const uint32_t now = millis();
        if (now - last_print_ms_ >= 250) {
            last_print_ms_ = now;
            digitalWrite(noah::pins::kPinStatLed, !digitalRead(noah::pins::kPinStatLed));
            const float mech_vel = enc_.getVelocity();
            const float est_pp = (fabsf(mech_vel) > 0.05f) ? (target_vel_ / (mech_vel * motor_.pole_pairs)) : 0.0f;
            Serial.printf("VBUS=%.2fV | V_lim=%.2fV | w_elec_cmd=%.2f | enc_ang=%.3f | enc_vel=%.3f | ratio=%.2f\n",
                          read_vbus_volts(), motor_.voltage_limit, target_vel_,
                          enc_.getAngle(), mech_vel, est_pp);
        }
    }

private:
    void handle_serial() {
        if (!Serial.available()) return;
        String line = Serial.readStringUntil('\n');
        line.trim();
        if (line == "stop") {
            target_vel_ = 0.0f;
        } else if (line.startsWith("v ")) {
            target_voltage_ = constrain(line.substring(2).toFloat(), 0.0f, 4.0f);
            motor_.voltage_limit = target_voltage_;
        } else if (line.startsWith("w ")) {
            target_vel_ = constrain(line.substring(2).toFloat(), -20.0f, 20.0f);
        }
    }

    noah::drivers::NoahMT6701Sensor enc_{noah::pins::kPinEncClk, noah::pins::kPinEncMiso, noah::pins::kPinEncCs};
    noah::drivers::NoahDRV8323Driver drv_{
        noah::pins::kPinDrvMosi, noah::pins::kPinDrvMiso, noah::pins::kPinDrvSclk,
        noah::pins::kPinDrvCs, noah::pins::kPinDrvEnable, noah::pins::kPinDrvNfault};
    BLDCMotor motor_{noah::config::kDefaultPolePairs};
    BLDCDriver6PWM driver_{
        noah::pins::kPinInhA, noah::pins::kPinInlA,
        noah::pins::kPinInhB, noah::pins::kPinInlB,
        noah::pins::kPinInhC, noah::pins::kPinInlC};
    float target_voltage_ = noah::config::kOpenLoopDefaultV;
    float target_vel_ = 2.0f;
    uint32_t last_print_ms_ = 0;
};

}  // namespace noah::stages

#pragma once

#include <SimpleFOC.h>
#include "stages/stage_common.h"
#include "core/impedance_controller.h"
#include "drivers/nvs_storage_esp32.h"

namespace noah::stages {

// Stage 4: Closed-Loop Torque FOC & QDD Backdrive Bench over USB Serial.
class Stage4TorqueFoc {
public:
    void setup() {
        Serial.begin(115200);
        disable_radios_for_ldo_headroom();
        init_status_led_and_adc();

        enc_.init();
        drv_.begin();
        drv_.setEnabled(true);
        drv_.configureDefault(noah::config::kDrvCsaGainVv);
        drv_.runCsaCalibration(noah::config::kDrvCsaGainVv);

        const float vbus = read_vbus_volts();
        if (vbus < 12.0f) {
            Serial.printf("[WARN] VBUS=%.2fV too low. Connect 24V PSU.\n", vbus);
            return;
        }

        driver_.voltage_power_supply = vbus;
        driver_.voltage_limit = vbus * noah::config::kMaxDutyVoltageRatio;
        driver_.pwm_frequency = noah::config::kPwmFrequencyHz;
        driver_.dead_zone = noah::config::kPwmDeadZone;
        driver_.init();

        current_sense_.linkDriver(&driver_);
        current_sense_.init();

        motor_.linkDriver(&driver_);
        motor_.linkSensor(&enc_);
        motor_.linkCurrentSense(&current_sense_);
        motor_.controller = MotionControlType::torque;
        motor_.torque_controller = TorqueControlType::foc_current;
        motor_.foc_modulation = FOCModulationType::SpaceVectorPWM;
        motor_.current_limit = noah::config::kDefaultCurrentLimitA;

        noah::drivers::StoredCalibration cfg{};
        if (store_.load(cfg) && cfg.calibrated) {
            motor_.sensor_direction = (cfg.sensor_direction < 0) ? Direction::CCW : Direction::CW;
            motor_.zero_electric_angle = cfg.zero_electric_angle;
            kin_.joint_zero_rotor_rad = cfg.joint_zero_rotor_rad;
            kin_.gear_ratio = cfg.gear_ratio;
        }

        motor_.init();
        foc_ready_ = motor_.initFOC();
        Serial.println("\n=== Noah Stage 4: Torque FOC & QDD Backdrive Bench ===");
        Serial.println("Commands: 'free' | 'iq <A>' | 'spring <kp> <kd> <q_des>'");
    }

    void loop() {
        handle_serial();
        if (!foc_ready_) return;

        motor_.loopFOC();
        const float q = kin_.rotor_to_joint_pos(enc_.getAngle());
        const float qd = kin_.rotor_to_joint_vel(enc_.getVelocity());

        float iq_cmd = direct_iq_;
        if (spring_mode_) {
            const auto out = noah::core::compute_mit_impedance(
                mit_cmd_, q, qd, kin_,
                noah::config::kDefaultCurrentLimitA,
                noah::config::kDefaultTorqueLimitNm);
            iq_cmd = out.iq_des_a;
        }
        motor_.move(iq_cmd);

        const uint32_t now = millis();
        if (now - last_print_ms_ >= 250) {
            last_print_ms_ = now;
            digitalWrite(noah::pins::kPinStatLed, !digitalRead(noah::pins::kPinStatLed));
            Serial.printf("q=%.3frad | qd=%.2frad/s | iq_cmd=%.2fA | VBUS=%.2fV | NTC=%.1fC\n",
                          q, qd, iq_cmd, read_vbus_volts(), read_ntc_celsius());
        }
    }

private:
    void handle_serial() {
        if (!Serial.available()) return;
        String line = Serial.readStringUntil('\n');
        line.trim();
        if (line == "free") {
            spring_mode_ = false;
            direct_iq_ = 0.0f;
        } else if (line.startsWith("iq ")) {
            spring_mode_ = false;
            direct_iq_ = constrain(line.substring(3).toFloat(), -8.0f, 8.0f);
        } else if (line.startsWith("spring ")) {
            float kp = 0.0f, kd = 0.0f, qd = 0.0f;
            if (sscanf(line.c_str() + 7, "%f %f %f", &kp, &kd, &qd) >= 2) {
                mit_cmd_.kp = kp;
                mit_cmd_.kd = kd;
                mit_cmd_.p_des = qd;
                mit_cmd_.v_des = 0.0f;
                mit_cmd_.t_ff = 0.0f;
                spring_mode_ = true;
            }
        }
    }

    noah::drivers::NoahMT6701Sensor enc_{noah::pins::kPinEncClk, noah::pins::kPinEncMiso, noah::pins::kPinEncCs};
    noah::drivers::NoahDRV8323Driver drv_{
        noah::pins::kPinDrvMosi, noah::pins::kPinDrvMiso, noah::pins::kPinDrvSclk,
        noah::pins::kPinDrvCs, noah::pins::kPinDrvEnable, noah::pins::kPinDrvNfault};
    noah::drivers::NoahCalibrationStore store_;
    BLDCMotor motor_{noah::config::kDefaultPolePairs};
    BLDCDriver6PWM driver_{
        noah::pins::kPinInhA, noah::pins::kPinInlA,
        noah::pins::kPinInhB, noah::pins::kPinInlB,
        noah::pins::kPinInhC, noah::pins::kPinInlC};
    LowsideCurrentSense current_sense_{
        noah::config::kShuntResistorOhm,
        static_cast<float>(noah::config::kDrvCsaGainVv),
        noah::pins::kPinSoA, noah::pins::kPinSoB, noah::pins::kPinSoC};
    noah::core::JointKinematics kin_{};
    noah::core::MITCommand mit_cmd_{};
    bool foc_ready_ = false;
    bool spring_mode_ = false;
    float direct_iq_ = 0.0f;
    uint32_t last_print_ms_ = 0;
};

}  // namespace noah::stages

#pragma once

#include <SimpleFOC.h>
#include "stages/stage_common.h"
#include "drivers/nvs_storage_esp32.h"

namespace noah::stages {

// Stage 3: Low-Side Current Sense Calibration & FOC Alignment.
class Stage3CurrentSense {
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
            Serial.printf("[WARN] VBUS=%.2fV too low for FOC alignment. Connect 24V PSU!\n", vbus);
            return;
        }

        driver_.voltage_power_supply = vbus;
        driver_.voltage_limit = vbus * noah::config::kMaxDutyVoltageRatio;
        driver_.pwm_frequency = noah::config::kPwmFrequencyHz;
        driver_.dead_zone = noah::config::kPwmDeadZone;
        driver_.init();

        current_sense_.linkDriver(&driver_);
        if (!current_sense_.init()) {
            Serial.println("[ERR] LowsideCurrentSense init failed!");
            return;
        }

        motor_.linkDriver(&driver_);
        motor_.linkSensor(&enc_);
        motor_.linkCurrentSense(&current_sense_);
        motor_.voltage_sensor_align = noah::config::kCalibVoltageAlignV;
        motor_.controller = MotionControlType::torque;
        motor_.torque_controller = TorqueControlType::foc_current;
        motor_.foc_modulation = FOCModulationType::SpaceVectorPWM;
        motor_.current_limit = 5.0f;

        motor_.init();
        foc_ready_ = motor_.initFOC();
        Serial.printf("Stage 3 initFOC=%s | zero_elec=%.4f | dir=%d\n",
                      foc_ready_ ? "OK" : "FAIL",
                      motor_.zero_electric_angle,
                      static_cast<int>(motor_.sensor_direction));
        Serial.println("Commands: 'save' (write NVS) | 'regs'");
    }

    void loop() {
        if (Serial.available()) {
            String line = Serial.readStringUntil('\n');
            line.trim();
            if (line == "save" && foc_ready_) {
                noah::drivers::StoredCalibration cfg{};
                cfg.sensor_direction = (motor_.sensor_direction == Direction::CCW) ? -1 : 1;
                cfg.zero_electric_angle = motor_.zero_electric_angle;
                cfg.joint_zero_rotor_rad = enc_.getAngle();
                cfg.calibrated = true;
                Serial.printf("NVS save: %s\n", store_.save(cfg) ? "OK" : "FAIL");
            } else if (line == "regs") {
                print_drv_regs(drv_);
            }
        }

        if (foc_ready_) {
            motor_.loopFOC();
            motor_.move(0.0f);  // Zero current hold
        }

        const uint32_t now = millis();
        if (now - last_print_ms_ >= 250) {
            last_print_ms_ = now;
            digitalWrite(noah::pins::kPinStatLed, !digitalRead(noah::pins::kPinStatLed));
            if (foc_ready_) {
                const PhaseCurrent_s pc = current_sense_.getPhaseCurrents();
                const DQCurrent_s dq = current_sense_.getFOCCurrents(motor_.electrical_angle);
                Serial.printf("Ia=%.3f Ib=%.3f Ic=%.3f | Id=%.3f Iq=%.3f | ang=%.3f\n",
                              pc.a, pc.b, pc.c, dq.d, dq.q, enc_.getAngle());
            }
        }
    }

private:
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
    bool foc_ready_ = false;
    uint32_t last_print_ms_ = 0;
};

}  // namespace noah::stages

#pragma once

#include <SimpleFOC.h>
#include <atomic>
#include "stages/stage_common.h"
#include "core/mit_can_codec.h"
#include "core/impedance_controller.h"
#include "core/safety_supervisor.h"
#include "drivers/nvs_storage_esp32.h"
#include "drivers/twai_can_esp32.h"

namespace noah::stages {

// Full Dual-Core Production Firmware:
// - Core 1 (loop): 10-20 kHz FOC + 2 kHz MIT impedance law
// - Core 0 (commsTask): 1 kHz TWAI MIT CAN RX/TX, ADC1 VBUS/NTC, SafetySupervisor, USB CLI
class Stage0ProductionApp {
public:
    void setup() {
        Serial.begin(115200);
        disable_radios_for_ldo_headroom();
        init_status_led_and_adc();

        enc_.init();
        drv_.begin();
        drv_.setEnabled(false);

        if (!store_.load(stored_cal_)) {
            stored_cal_.node_id = noah::config::kDefaultNodeId;
            stored_cal_.pole_pairs = noah::config::kDefaultPolePairs;
            stored_cal_.gear_ratio = noah::config::kDefaultGearRatio;
            stored_cal_.kt_nm_per_a = noah::config::kDefaultKtNmPerA;
            stored_cal_.calibrated = false;
        }

        kin_.gear_ratio = stored_cal_.gear_ratio;
        kin_.kt_nm_per_a = stored_cal_.kt_nm_per_a;
        kin_.joint_zero_rotor_rad = stored_cal_.joint_zero_rotor_rad;
        motor_.pole_pairs = stored_cal_.pole_pairs;

        const float vbus = read_vbus_volts();
        vbus_v_.store(vbus);
        temp_c_.store(read_ntc_celsius());

        if (vbus >= 12.0f) {
            init_power_stage(vbus);
        } else {
            Serial.printf("[BOOT] USB-only power (VBUS=%.2fV). FOC armed blocked until 24V VM.\n", vbus);
        }

        can_.begin(false);
        xTaskCreatePinnedToCore(comms_task_entry, "noah_comms", 4096, this, 4, &comms_task_, 0);
        // 1C-0: interrupt-driven TWAI RX — comms task blocks in waitForRx() instead of
        // fixed vTaskDelay polling, giving low-jitter 1 kHz MIT command response.
        if (comms_task_ != nullptr) {
            can_.attachRxNotify(comms_task_);
        }
        Serial.printf("=== Noah QDD FOC v1.0 Ready (Node=%u, Gear=%.1f:1, Cal=%d) ===\n",
                      stored_cal_.node_id, stored_cal_.gear_ratio, stored_cal_.calibrated ? 1 : 0);
    }

    void loop() {
        const bool enabled = outputs_enabled_.load(std::memory_order_acquire);
        if (!foc_ready_ || !enabled) {
            enc_.update();
            joint_pos_.store(kin_.rotor_to_joint_pos(enc_.getAngle()), std::memory_order_relaxed);
            joint_vel_.store(kin_.rotor_to_joint_vel(enc_.getVelocity()), std::memory_order_relaxed);
            joint_tau_.store(0.0f, std::memory_order_relaxed);
            phase_abs_a_.store(0.0f, std::memory_order_relaxed);
            delayMicroseconds(200);
            return;
        }

        motor_.loopFOC();

        const uint32_t now_us = micros();
        if (now_us - last_imp_us_ >= 500u) {  // 2 kHz outer MIT impedance update
            last_imp_us_ = now_us;
            const float q = kin_.rotor_to_joint_pos(enc_.getAngle());
            const float qd = kin_.rotor_to_joint_vel(enc_.getVelocity());
            const noah::core::MITCommand cmd = read_cmd_lockfree();

            const float temp = temp_c_.load(std::memory_order_relaxed);
            const float derate = noah::core::compute_thermal_derate_scale(temp);
            const auto out = noah::core::compute_mit_impedance(
                cmd, q, qd, kin_,
                noah::config::kDefaultCurrentLimitA,
                noah::config::kDefaultTorqueLimitNm,
                derate);

            iq_target_ = out.iq_des_a;
            joint_pos_.store(q, std::memory_order_relaxed);
            joint_vel_.store(qd, std::memory_order_relaxed);
            joint_tau_.store(kin_.iq_to_joint_torque(motor_.current.q), std::memory_order_relaxed);
        }
        motor_.move(iq_target_);

        // 1C-0 software OCP link: max-hold |iq| between FOC iterations so the
        // comms-core SafetySupervisor (1 kHz) can latch kFaultOvercurrent via
        // tel.max_phase_abs_a even for sub-millisecond current spikes.
        const float iq_abs = fabsf(motor_.current.q);
        if (iq_abs > phase_abs_a_.load(std::memory_order_relaxed)) {
            phase_abs_a_.store(iq_abs, std::memory_order_relaxed);
        }
    }

private:
    bool init_power_stage(float vbus) {
        drv_.setEnabled(true);
        drv_.configureDefault(noah::config::kDrvCsaGainVv);
        drv_.runCsaCalibration(noah::config::kDrvCsaGainVv);

        driver_.voltage_power_supply = vbus;
        driver_.voltage_limit = vbus * noah::config::kMaxDutyVoltageRatio;
        driver_.pwm_frequency = noah::config::kPwmFrequencyHz;
        driver_.dead_zone = noah::config::kPwmDeadZone;
        if (!driver_.init()) return false;

        current_sense_.linkDriver(&driver_);
        if (!current_sense_.init()) return false;

        motor_.linkDriver(&driver_);
        motor_.linkSensor(&enc_);
        motor_.linkCurrentSense(&current_sense_);
        motor_.controller = MotionControlType::torque;
        motor_.torque_controller = TorqueControlType::foc_current;
        motor_.foc_modulation = FOCModulationType::SpaceVectorPWM;
        motor_.current_limit = noah::config::kDefaultCurrentLimitA;

        if (stored_cal_.calibrated) {
            motor_.sensor_direction = (stored_cal_.sensor_direction < 0) ? Direction::CCW : Direction::CW;
            motor_.zero_electric_angle = stored_cal_.zero_electric_angle;
        }
        motor_.init();
        foc_ready_ = motor_.initFOC();
        drv_.setEnabled(false);
        return foc_ready_;
    }

    void write_cmd_lockfree(const noah::core::MITCommand& cmd) {
        cmd_seq_.fetch_add(1, std::memory_order_release);
        shared_cmd_ = cmd;
        cmd_seq_.fetch_add(1, std::memory_order_release);
    }

    noah::core::MITCommand read_cmd_lockfree() const {
        noah::core::MITCommand copy{};
        uint32_t s1 = 0, s2 = 0;
        do {
            s1 = cmd_seq_.load(std::memory_order_acquire);
            if (s1 & 1u) continue;
            copy = shared_cmd_;
            s2 = cmd_seq_.load(std::memory_order_acquire);
        } while (s1 != s2);
        return copy;
    }

    static void comms_task_entry(void* arg) {
        static_cast<Stage0ProductionApp*>(arg)->comms_loop();
    }

    void comms_loop() {
        uint32_t last_adc_ms = 0;
        uint32_t last_led_ms = 0;
        for (;;) {
            const uint32_t now_ms = millis();
            can_.serviceAlerts();

            if (now_ms - last_adc_ms >= 10u) {
                last_adc_ms = now_ms;
                vbus_v_.store(read_vbus_volts(), std::memory_order_relaxed);
                temp_c_.store(read_ntc_celsius(), std::memory_order_relaxed);
            }

            noah::core::SafetyTelemetry tel{};
            tel.vbus_v = vbus_v_.load(std::memory_order_relaxed);
            tel.temp_c = temp_c_.load(std::memory_order_relaxed);
            tel.drv_nfault_active = drv_.isFaultPinActive();
            tel.encoder_ok = enc_.isHealthy();
            tel.calibrated = stored_cal_.calibrated;
            tel.now_ms = now_ms;
            // 1C-0: software OCP input — consume the FOC-core max-hold |iq| snapshot.
            tel.max_phase_abs_a = phase_abs_a_.exchange(0.0f, std::memory_order_acq_rel);
            safety_.update(tel);

            noah::drivers::CanFrame rx{};
            while (can_.receive(rx)) {
                if (rx.id == noah::core::can_rx_id_for_node(stored_cal_.node_id) && rx.dlc == 8) {
                    handle_can_frame(rx.data, tel);
                    send_mit_reply();
                }
            }

            if (safety_.state() == noah::core::ActuatorState::kPassiveDamp) {
                noah::core::MITCommand damp{};
                damp.kd = safety_.passive_damp_kd();
                write_cmd_lockfree(damp);
            }

            const bool en = safety_.outputs_enabled() && foc_ready_;
            if (en != drv_.isEnabled()) {
                if (en) {
                    // 1C-0: re-init DRV8323 SPI registers on every enable transition
                    // (recovers config lost to VM power-cycle / bus-off / fault latch).
                    drv_.configureDefault(noah::config::kDrvCsaGainVv);
                }
                drv_.setEnabled(en);
            }
            outputs_enabled_.store(en, std::memory_order_release);

            handle_serial_cli(tel);
            update_status_led(now_ms, last_led_ms, tel.vbus_v);
            // 1C-0: block until a CAN RX ISR notification arrives (or 1 ms fallback
            // tick for ADC/safety/LED cadence) instead of unconditional vTaskDelay(1).
            can_.waitForRx(1);
        }
    }

    void handle_can_frame(const uint8_t data[8], const noah::core::SafetyTelemetry& tel) {
        const auto special = noah::core::detect_mit_special_frame(data);
        if (special == noah::core::MITSpecialFrame::kEnterMotorMode) {
            write_cmd_lockfree(noah::core::make_bumpless_hold_command(joint_pos_.load(std::memory_order_relaxed)));
            safety_.request_arm(tel, true);
        } else if (special == noah::core::MITSpecialFrame::kExitMotorMode) {
            safety_.request_disarm();
        } else if (special == noah::core::MITSpecialFrame::kZeroPosition) {
            stored_cal_.joint_zero_rotor_rad = enc_.getAngle();
            kin_.joint_zero_rotor_rad = stored_cal_.joint_zero_rotor_rad;
            write_cmd_lockfree(noah::core::make_bumpless_hold_command(0.0f));
        } else if (special == noah::core::MITSpecialFrame::kClearFaults) {
            drv_.clearLatchedFaults();
            safety_.clear_faults(tel);
        } else {
            noah::core::MITCommand cmd{};
            noah::core::decode_mit_command(data, cmd);
            write_cmd_lockfree(cmd);
            safety_.notify_can_command(tel.now_ms);
        }
    }

    void send_mit_reply() {
        noah::core::MITState st{};
        st.node_id = stored_cal_.node_id;
        st.fault_nibble = safety_.fault_nibble();
        st.pos = joint_pos_.load(std::memory_order_relaxed);
        st.vel = joint_vel_.load(std::memory_order_relaxed);
        st.torque = joint_tau_.load(std::memory_order_relaxed);
        st.vbus_v = vbus_v_.load(std::memory_order_relaxed);
        st.temp_c = temp_c_.load(std::memory_order_relaxed);

        uint8_t tx[8] = {0};
        noah::core::encode_mit_reply(st, tx);
        can_.send(noah::core::can_tx_id_for_node(stored_cal_.node_id), tx, 8, false);
    }

    void handle_serial_cli(const noah::core::SafetyTelemetry& tel) {
        if (!Serial.available()) return;
        String line = Serial.readStringUntil('\n');
        line.trim();
        if (line == "help") {
            Serial.println("CLI: status | regs | enc | zero | arm | disarm | clr | save | id <1..15> | gear <ratio>");
        } else if (line == "status") {
            Serial.printf("State=%d Faults=0x%04X VBUS=%.2fV NTC=%.1fC q=%.3f qd=%.2f tau=%.2f CAN(tx=%lu rx=%lu)\n",
                          static_cast<int>(safety_.state()), safety_.faults(),
                          tel.vbus_v, tel.temp_c,
                          joint_pos_.load(std::memory_order_relaxed),
                          joint_vel_.load(std::memory_order_relaxed),
                          joint_tau_.load(std::memory_order_relaxed),
                          static_cast<unsigned long>(can_.txCount()),
                          static_cast<unsigned long>(can_.rxCount()));
        } else if (line == "regs") {
            print_drv_regs(drv_);
        } else if (line == "enc") {
            const auto f = enc_.lastFrame();
            Serial.printf("MT6701 raw=%u rad=%.4f crc=%s mag=%s err=%lu\n",
                          f.raw_angle, f.angle_rad, f.crc_ok ? "OK" : "ERR",
                          field_status_str(f.field_status),
                          static_cast<unsigned long>(enc_.crcErrorCount()));
        } else if (line == "zero") {
            stored_cal_.joint_zero_rotor_rad = enc_.getAngle();
            kin_.joint_zero_rotor_rad = stored_cal_.joint_zero_rotor_rad;
            Serial.println("Joint zero updated.");
        } else if (line == "arm") {
            write_cmd_lockfree(noah::core::make_bumpless_hold_command(joint_pos_.load(std::memory_order_relaxed)));
            Serial.printf("Arm: %s\n", safety_.request_arm(tel, false) ? "OK" : "BLOCKED");
        } else if (line == "disarm") {
            safety_.request_disarm();
            Serial.println("Disarmed.");
        } else if (line == "clr") {
            drv_.clearLatchedFaults();
            Serial.printf("Clear faults: %s\n", safety_.clear_faults(tel) ? "OK" : "BLOCKED");
        } else if (line == "save") {
            Serial.printf("NVS save: %s\n", store_.save(stored_cal_) ? "OK" : "FAIL");
        } else if (line.startsWith("id ")) {
            const int id = constrain(line.substring(3).toInt(), 1, 15);
            stored_cal_.node_id = static_cast<uint8_t>(id);
            Serial.printf("Node ID = %u (run 'save' to persist)\n", stored_cal_.node_id);
        } else if (line.startsWith("gear ")) {
            const float gr = line.substring(5).toFloat();
            if (gr >= 1.0f && gr <= 30.0f) {
                stored_cal_.gear_ratio = gr;
                kin_.gear_ratio = gr;
                Serial.printf("Gear ratio = %.2f (run 'save' to persist)\n", gr);
            }
        }
    }

    void update_status_led(uint32_t now_ms, uint32_t& last_led_ms, float vbus) {
        const auto st = safety_.state();
        if (st == noah::core::ActuatorState::kArmedMit) {
            digitalWrite(noah::pins::kPinStatLed, HIGH);
            return;
        }
        const uint32_t period = (st == noah::core::ActuatorState::kFaultLatched) ? 100u :
                                (vbus < 6.0f ? 1200u : 500u);
        if (now_ms - last_led_ms >= period) {
            last_led_ms = now_ms;
            digitalWrite(noah::pins::kPinStatLed, !digitalRead(noah::pins::kPinStatLed));
        }
    }

    noah::drivers::NoahMT6701Sensor enc_{noah::pins::kPinEncClk, noah::pins::kPinEncMiso, noah::pins::kPinEncCs};
    noah::drivers::NoahDRV8323Driver drv_{
        noah::pins::kPinDrvMosi, noah::pins::kPinDrvMiso, noah::pins::kPinDrvSclk,
        noah::pins::kPinDrvCs, noah::pins::kPinDrvEnable, noah::pins::kPinDrvNfault};
    noah::drivers::NoahCanBus can_{noah::pins::kPinCanTx, noah::pins::kPinCanRx};
    noah::drivers::NoahCalibrationStore store_;
    noah::drivers::StoredCalibration stored_cal_{};
    noah::core::JointKinematics kin_{};
    noah::core::SafetySupervisor safety_{};

    BLDCMotor motor_{noah::config::kDefaultPolePairs};
    BLDCDriver6PWM driver_{
        noah::pins::kPinInhA, noah::pins::kPinInlA,
        noah::pins::kPinInhB, noah::pins::kPinInlB,
        noah::pins::kPinInhC, noah::pins::kPinInlC};
    LowsideCurrentSense current_sense_{
        noah::config::kShuntResistorOhm,
        static_cast<float>(noah::config::kDrvCsaGainVv),
        noah::pins::kPinSoA, noah::pins::kPinSoB, noah::pins::kPinSoC};

    TaskHandle_t comms_task_ = nullptr;
    std::atomic<bool> outputs_enabled_{false};
    std::atomic<float> vbus_v_{0.0f};
    std::atomic<float> temp_c_{25.0f};
    std::atomic<float> joint_pos_{0.0f};
    std::atomic<float> joint_vel_{0.0f};
    std::atomic<float> joint_tau_{0.0f};
    std::atomic<float> phase_abs_a_{0.0f};  // 1C-0: max-hold |iq| for software OCP

    std::atomic<uint32_t> cmd_seq_{0};
    noah::core::MITCommand shared_cmd_{};
    bool foc_ready_ = false;
    float iq_target_ = 0.0f;
    uint32_t last_imp_us_ = 0;
};

}  // namespace noah::stages

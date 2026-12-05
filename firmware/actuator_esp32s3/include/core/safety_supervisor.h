#pragma once

#include <cmath>
#include <cstdint>

namespace noah::core {

enum class ActuatorState : uint8_t {
    kDisarmed = 0,
    kCalibrating = 1,
    kArmedMit = 2,
    kPassiveDamp = 3,
    kFaultLatched = 4,
};

enum class PowerStatus : uint8_t {
    kUsbOnly = 0,   // VBUS < 6.0 V (safe bench debugging over USB-C)
    kVmLow = 1,     // 6.0 <= VBUS < 18.0 V
    kVmOk = 2,      // 18.0 <= VBUS <= 30.5 V
    kVmHigh = 3,    // VBUS > 30.5 V
};

enum FaultFlags : uint16_t {
    kFaultNone        = 0x0000u,
    kFaultUvp         = (1u << 0),
    kFaultOvp         = (1u << 1),
    kFaultOtp         = (1u << 2),
    kFaultOvercurrent = (1u << 3),
    kFaultDrvNfault   = (1u << 4),
    kFaultEncInvalid  = (1u << 5),
    kFaultCanWatchdog = (1u << 6),
};

struct SafetyConfig {
    float vbus_usb_only_max_v = 6.0f;
    float vbus_arm_min_v = 18.0f;
    float vbus_uvp_trip_v = 17.5f;
    float vbus_ovp_trip_v = 30.5f;
    float temp_otp_trip_c = 90.0f;
    float phase_ocp_trip_a = 28.0f;
    uint32_t can_watchdog_ms = 200u;
    uint32_t passive_damp_ms = 200u;
    float passive_damp_kd = 0.35f;
};

struct SafetyTelemetry {
    float vbus_v = 0.0f;
    float temp_c = 25.0f;
    float max_phase_abs_a = 0.0f;
    bool drv_nfault_active = false;
    bool encoder_ok = true;
    bool calibrated = false;
    uint32_t now_ms = 0;
};

class SafetySupervisor {
public:
    explicit SafetySupervisor(const SafetyConfig& cfg = SafetyConfig{}) : cfg_(cfg) {}

    void reset() {
        state_ = ActuatorState::kDisarmed;
        faults_ = kFaultNone;
        can_armed_ = false;
        last_can_cmd_ms_ = 0;
        damp_enter_ms_ = 0;
    }

    // TODO(1C-5): Classify bus voltage into kUsbOnly / kVmLow / kVmOk / kVmHigh.
    // Refer to firmware/actuator_esp32s3/guides/GUIDE_1C5_SAFETY_FSM.md
    PowerStatus classify_power(float vbus_v) const {
        (void)vbus_v;
        return PowerStatus::kUsbOnly;
    }

    // TODO(1C-5): Transition to kArmedMit only when faults==0, calibrated, encoder_ok, and kVmOk.
    bool request_arm(const SafetyTelemetry& tel, bool from_can) {
        (void)tel;
        (void)from_can;
        return false;
    }

    // TODO(1C-5): Disarm unless already in kFaultLatched.
    void request_disarm() {
    }

    // TODO(1C-5): Refresh CAN watchdog timestamp; if in kPassiveDamp with no faults, resume kArmedMit.
    void notify_can_command(uint32_t now_ms) {
        (void)now_ms;
    }

    // TODO(1C-5): Clear latched faults only when physical fault sources (nFAULT, OVP, OTP) are gone.
    bool clear_faults(const SafetyTelemetry& tel) {
        (void)tel;
        return false;
    }

    // TODO(1C-5): Evaluate OVP/OTP/OCP/nFAULT/encoder faults, UVP when armed, and CAN watchdog -> kPassiveDamp -> kDisarmed.
    void update(const SafetyTelemetry& tel) {
        (void)tel;
    }

    // TODO(1C-5): Return true only in kArmedMit or kPassiveDamp.
    bool outputs_enabled() const {
        return false;
    }

    ActuatorState state() const { return state_; }
    uint16_t faults() const { return faults_; }
    uint8_t fault_nibble() const { return static_cast<uint8_t>(faults_ & 0x0Fu); }
    float passive_damp_kd() const { return cfg_.passive_damp_kd; }

private:
    void latch_fault(uint16_t flag) {
        faults_ |= flag;
        can_armed_ = false;
        state_ = ActuatorState::kFaultLatched;
    }

    SafetyConfig cfg_{};
    ActuatorState state_ = ActuatorState::kDisarmed;
    uint16_t faults_ = kFaultNone;
    bool can_armed_ = false;
    uint32_t last_can_cmd_ms_ = 0;
    uint32_t damp_enter_ms_ = 0;
};

}  // namespace noah::core

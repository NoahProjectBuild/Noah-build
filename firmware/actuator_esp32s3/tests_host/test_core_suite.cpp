#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <set>
#include <string>
#include <vector>

#include "board_pins.h"
#include "actuator_config.h"
#include "core/analog_sensors.h"
#include "core/crc6_mt6701.h"
#include "core/drv8323_regs.h"
#include "core/impedance_controller.h"
#include "core/mit_can_codec.h"
#include "core/safety_supervisor.h"

using namespace noah::core;
using namespace noah::pins;

namespace {

struct StageResult {
    int stage_id = 0;
    const char* name = "";
    int passed = 0;
    int total = 0;
    std::vector<std::string> failures;

    void check(bool cond, const char* label, const std::string& detail = "") {
        ++total;
        if (cond) {
            ++passed;
        } else if (failures.size() < 5) {
            std::string msg = std::string("  - [FAIL] ") + label;
            if (!detail.empty()) {
                msg += " (" + detail + ")";
            }
            failures.push_back(msg);
        }
    }

    void check_near(float actual, float expected, float tol, const char* label) {
        char buf[96];
        std::snprintf(buf, sizeof(buf), "expected %.4f +- %.4f, got %.4f", expected, tol, actual);
        check(!std::isnan(actual) && std::fabs(actual - expected) <= tol, label, buf);
    }

    template <typename T>
    void check_eq(T actual, T expected, const char* label) {
        char buf[96];
        std::snprintf(buf, sizeof(buf), "expected %lld (0x%llX), got %lld (0x%llX)",
                      static_cast<long long>(expected), static_cast<unsigned long long>(expected),
                      static_cast<long long>(actual), static_cast<unsigned long long>(actual));
        check(actual == expected, label, buf);
    }

    bool ok() const { return passed == total; }
};

StageResult run_stage0() {
    StageResult r{0, "Stage 0: Board1 v1.0 Pinmap & GPIO Invariants"};
    r.check_eq(kPinEncCs, 21, "ENC_CS == GPIO21");
    r.check_eq(kPinStatLed, 14, "STAT_LED == GPIO14");
    const std::vector<int> used = {
        kPinSoA, kPinSoB, kPinSoC, kPinVbusSense, kPinNtcTemp,
        kPinInhA, kPinInlA, kPinInhB, kPinInlB, kPinInhC, kPinInlC,
        kPinEncClk, kPinEncMiso, kPinEncCs,
        kPinDrvMosi, kPinDrvMiso, kPinDrvSclk, kPinDrvCs, kPinDrvEnable, kPinDrvNfault,
        kPinCanTx, kPinCanRx, kPinStatLed, kPinBootBtn
    };
    std::set<int> uniq(used.begin(), used.end());
    r.check_eq(uniq.size(), used.size(), "All 24 Board1 GPIOs are unique");
    return r;
}

StageResult run_stage1() {
    StageResult r{1, "Stage 1C-1: Analog Sensors (VBUS / NTC / Phase Current)"};
    r.check_near(vbus_from_adc_mv(2181.818f), 24.0f, 0.02f, "VBUS 2181.8 mV -> 24.0 V");
    r.check_near(vbus_from_adc_mv(2290.909f), 25.2f, 0.02f, "VBUS 2290.9 mV -> 25.2 V");
    r.check_near(vbus_from_adc_mv(-10.0f), 0.0f, 1e-4f, "VBUS negative clamp -> 0.0 V");

    r.check_near(ntc_celsius_from_adc_mv(1650.0f), 25.0f, 0.1f, "NTC 1650 mV -> 25.0 C");
    r.check_near(ntc_celsius_from_adc_mv(800.0f), 58.13f, 0.5f, "NTC 800 mV -> ~58.1 C");
    r.check(std::isnan(ntc_celsius_from_adc_mv(0.0f)), "NTC 0 mV (short) -> NaN");
    r.check(std::isnan(ntc_celsius_from_adc_mv(3300.0f)), "NTC 3300 mV (open) -> NaN");

    r.check_near(phase_current_from_so_mv(1650.0f, 1650.0f, 10.0f, 0.005f), 0.0f, 1e-3f, "SO 1650 mV -> 0.0 A");
    r.check_near(phase_current_from_so_mv(2150.0f, 1650.0f, 10.0f, 0.005f), 10.0f, 1e-2f, "SO 2150 mV @ 10V/V -> +10.0 A");
    r.check_near(phase_current_from_so_mv(1150.0f, 1650.0f, 10.0f, 0.005f), -10.0f, 1e-2f, "SO 1150 mV @ 10V/V -> -10.0 A");
    r.check_near(phase_current_from_so_mv(2150.0f, 1650.0f, 20.0f, 0.005f), 5.0f, 1e-2f, "SO 2150 mV @ 20V/V -> +5.0 A");
    return r;
}

StageResult run_stage2() {
    StageResult r{2, "Stage 1C-2: SPI Bit Protocols (MT6701 CRC-6 & DRV8323RS)"};

    const uint32_t data18_a = (4096u << 4) | 0x0u;
    r.check_eq(static_cast<uint32_t>(crc6_mt6701_18bit(data18_a)), 0x35u, "MT6701 CRC-6 for raw_angle=4096");
    const uint32_t raw24_a = (data18_a << 6) | 0x35u;
    const Mt6701Frame fa = decode_mt6701_ssi24(raw24_a);
    r.check(fa.crc_ok, "MT6701 valid frame crc_ok == true");
    r.check_eq(static_cast<int>(fa.raw_angle), 4096, "MT6701 raw_angle == 4096");
    r.check_near(fa.angle_rad, kTwoPi * 0.25f, 1e-4f, "MT6701 angle_rad == pi/2");

    const Mt6701Frame f_bad = decode_mt6701_ssi24(raw24_a ^ (1u << 14));
    r.check(!f_bad.crc_ok, "MT6701 1-bit flip rejected (crc_ok == false)");

    const uint32_t data18_flags = (8192u << 4) | 0xEu;  // track_loss=1, push=1, TooWeak=2
    const uint8_t crc_flags = crc6_mt6701_18bit(data18_flags);
    const Mt6701Frame ff = decode_mt6701_ssi24((data18_flags << 6) | (crc_flags & 0x3Fu));
    r.check(ff.crc_ok && crc_flags <= 0x3Fu, "MT6701 flagged frame CRC valid");
    r.check(ff.track_loss && ff.push_button && ff.field_status == Mt6701FieldStatus::kTooWeak,
            "MT6701 status flags decoded (track_loss, push, TooWeak)");

    r.check_eq(static_cast<int>(drv8323_make_read_frame(0x06)), 0xB000, "DRV8323 read frame(0x06) == 0xB000");
    r.check_eq(static_cast<int>(drv8323_make_write_frame(0x06, 0x0243u)), 0x3243, "DRV8323 write frame(0x06, 0x0243) == 0x3243");
    r.check_eq(static_cast<int>(drv8323_extract_data(0xF243u)), 0x0243, "DRV8323 extract_data(0xF243) == 0x0243");
    r.check_eq(static_cast<int>(drv8323_build_driver_ctrl(true, false, false, true)), 0x0001, "DRV8323 driver_ctrl(6x, clr_flt) == 0x0001");
    r.check_eq(static_cast<int>(drv8323_build_driver_ctrl(false, true, false, false)), 0x0024, "DRV8323 driver_ctrl(3x, coast) == 0x0024");
    r.check_eq(static_cast<int>(drv8323_build_csa_ctrl(10, false)), 0x0243, "DRV8323 csa_ctrl(10V/V, norm) == 0x0243 (VREF_DIV=1)");
    r.check_eq(static_cast<int>(drv8323_build_csa_ctrl(20, false)), 0x0283, "DRV8323 csa_ctrl(20V/V, norm) == 0x0283 (VREF_DIV=1)");
    r.check_eq(static_cast<int>(drv8323_build_csa_ctrl(10, true)), 0x025F, "DRV8323 csa_ctrl(10V/V, cal) == 0x025F");
    return r;
}

StageResult run_stage3() {
    StageResult r{3, "Stage 1C-3: MIT Mini Cheetah 8-Byte CAN Codec"};
    r.check_eq(float_to_uint(0.0f, -12.5f, 12.5f, 16), 32768u, "float_to_uint(0.0, [-12.5,12.5], 16b) == 32768");
    r.check_eq(float_to_uint(99.0f, -12.5f, 12.5f, 16), 65535u, "float_to_uint clamp max -> 65535");
    r.check_near(uint_to_float(32768u, -12.5f, 12.5f, 16), 0.0f, 1e-3f, "uint_to_float(32768) ~ 0.0");

    uint8_t buf[8] = {0};
    encode_mit_special_frame(MITSpecialFrame::kEnterMotorMode, buf);
    r.check(detect_mit_special_frame(buf) == MITSpecialFrame::kEnterMotorMode, "Special frame Enter (0xFC)");
    encode_mit_special_frame(MITSpecialFrame::kExitMotorMode, buf);
    r.check(detect_mit_special_frame(buf) == MITSpecialFrame::kExitMotorMode, "Special frame Exit (0xFD)");
    encode_mit_special_frame(MITSpecialFrame::kZeroPosition, buf);
    r.check(detect_mit_special_frame(buf) == MITSpecialFrame::kZeroPosition, "Special frame Zero (0xFE)");

    const MITCommand tx_cmd{1.5f, -3.2f, 45.0f, 1.25f, 2.4f};
    encode_mit_command(tx_cmd, buf);
    const uint8_t golden[8] = {0x8Fu, 0x5Cu, 0x76u, 0xE1u, 0x71u, 0x40u, 0x09u, 0x11u};
    r.check(std::memcmp(buf, golden, 8) == 0, "MIT command matches golden bytes 8F 5C 76 E1 71 40 09 11");
    r.check(detect_mit_special_frame(buf) == MITSpecialFrame::kNone, "Normal command not detected as special frame");

    MITCommand rx_cmd{};
    decode_mit_command(buf, rx_cmd);
    r.check_near(rx_cmd.p_des, 1.5f, 0.001f, "Decoded p_des ~ 1.5");
    r.check_near(rx_cmd.v_des, -3.2f, 0.03f, "Decoded v_des ~ -3.2");
    r.check_near(rx_cmd.kp, 45.0f, 0.2f, "Decoded kp ~ 45.0");
    r.check_near(rx_cmd.kd, 1.25f, 0.005f, "Decoded kd ~ 1.25");
    r.check_near(rx_cmd.t_ff, 2.4f, 0.02f, "Decoded t_ff ~ 2.4");

    const MITState tx_st{3, 0x05, -2.1f, 4.5f, -1.8f, 24.2f, 42.0f};
    encode_mit_reply(tx_st, buf);
    MITState rx_st{};
    decode_mit_reply(buf, rx_st);
    r.check_eq(static_cast<int>(rx_st.node_id), 3, "Reply node_id == 3");
    r.check_eq(static_cast<int>(rx_st.fault_nibble), 5, "Reply fault_nibble == 5");
    r.check_near(rx_st.pos, -2.1f, 0.001f, "Reply pos ~ -2.1");
    r.check_near(rx_st.vel, 4.5f, 0.03f, "Reply vel ~ 4.5");
    r.check_near(rx_st.torque, -1.8f, 0.02f, "Reply torque ~ -1.8");
    r.check_near(rx_st.vbus_v, 24.2f, 0.2f, "Reply vbus_v ~ 24.2");
    r.check_near(rx_st.temp_c, 42.0f, 1.0f, "Reply temp_c ~ 42.0");
    return r;
}

StageResult run_stage4() {
    StageResult r{4, "Stage 1C-4: QDD Kinematics & MIT Impedance Law"};
    JointKinematics kin{};
    kin.gear_ratio = 6.0f;
    kin.efficiency = 0.88f;
    kin.kt_nm_per_a = 0.025f;
    kin.joint_zero_rotor_rad = 6.0f;

    r.check_near(kin.rotor_to_joint_pos(6.0f), 0.0f, 1e-4f, "rotor_to_joint_pos at zero == 0.0");
    r.check_near(kin.rotor_to_joint_pos(12.0f), 1.0f, 1e-4f, "rotor_to_joint_pos(12 rad) == 1.0 rad");
    r.check_near(kin.rotor_to_joint_vel(12.0f), 2.0f, 1e-4f, "rotor_to_joint_vel(12 rad/s) == 2.0 rad/s");
    r.check_near(kin.iq_to_joint_torque(10.0f), 1.32f, 1e-3f, "iq_to_joint_torque(10 A) == 1.32 Nm");
    r.check_near(kin.joint_torque_to_iq(1.32f), 10.0f, 1e-2f, "joint_torque_to_iq(1.32 Nm) == 10.0 A");

    const MITCommand hold = make_bumpless_hold_command(1.25f);
    r.check_near(hold.p_des, 1.25f, 1e-4f, "Bumpless hold p_des == 1.25 rad");
    r.check_near(hold.kp, 0.0f, 1e-4f, "Bumpless hold kp == 0");
    r.check_near(hold.kd, 0.0f, 1e-4f, "Bumpless hold kd == 0");
    const auto out_hold = compute_mit_impedance(hold, 1.25f, 0.0f, kin, 12.0f, 5.0f);
    r.check_near(out_hold.iq_des_a, 0.0f, 1e-4f, "Bumpless hold iq_des == 0 A");

    MITCommand spring{0.0f, 0.0f, 10.0f, 0.5f, 0.0f};
    const auto out_spring = compute_mit_impedance(spring, 0.1f, 0.0f, kin, 12.0f, 5.0f);
    r.check(!out_spring.current_saturated, "Spring at 0.1 rad is unsaturated");
    r.check_near(out_spring.tau_joint_nm, -1.0f, 1e-3f, "Spring at +0.1 rad -> -1.0 Nm");

    const auto out_sat = compute_mit_impedance(spring, 0.2f, 0.0f, kin, 12.0f, 5.0f);
    r.check(out_sat.current_saturated, "Spring at 0.2 rad saturates at 12 A");
    r.check_near(out_sat.iq_des_a, -12.0f, 1e-3f, "Saturated iq_des == -12.0 A");

    r.check_near(compute_thermal_derate_scale(70.0f), 1.0f, 1e-4f, "Thermal derate @ 70C == 1.0");
    r.check_near(compute_thermal_derate_scale(82.5f), 0.5f, 1e-4f, "Thermal derate @ 82.5C == 0.5");
    r.check_near(compute_thermal_derate_scale(95.0f), 0.0f, 1e-4f, "Thermal derate @ 95C == 0.0");
    r.check_near(compute_thermal_derate_scale(std::numeric_limits<float>::quiet_NaN()), 1.0f, 1e-4f, "Thermal derate @ NaN == 1.0");
    return r;
}

StageResult run_stage5() {
    StageResult r{5, "Stage 1C-5: Safety Supervisor FSM"};
    SafetySupervisor sup{};

    r.check(sup.classify_power(5.0f) == PowerStatus::kUsbOnly, "5.0V -> kUsbOnly");
    r.check(sup.classify_power(12.0f) == PowerStatus::kVmLow, "12.0V -> kVmLow");
    r.check(sup.classify_power(24.0f) == PowerStatus::kVmOk, "24.0V -> kVmOk");
    r.check(sup.classify_power(31.0f) == PowerStatus::kVmHigh, "31.0V -> kVmHigh");

    SafetyTelemetry tel{};
    tel.calibrated = true;
    tel.encoder_ok = true;
    tel.drv_nfault_active = false;
    tel.temp_c = 30.0f;
    tel.vbus_v = 5.0f;
    tel.now_ms = 100;

    r.check(!sup.request_arm(tel, true), "USB-only blocks arming");
    r.check(sup.state() == ActuatorState::kDisarmed && sup.faults() == kFaultNone,
            "USB-only does NOT latch UVP fault");

    tel.vbus_v = 24.0f;
    r.check(sup.request_arm(tel, true), "24V allows arming");
    r.check(sup.state() == ActuatorState::kArmedMit && sup.outputs_enabled(), "State == kArmedMit & outputs enabled");

    tel.now_ms = 350;  // > 200ms watchdog
    sup.update(tel);
    r.check(sup.state() == ActuatorState::kPassiveDamp && sup.outputs_enabled(), "Watchdog -> kPassiveDamp");

    sup.notify_can_command(360);
    r.check(sup.state() == ActuatorState::kArmedMit, "CAN recovery in PassiveDamp -> kArmedMit");

    tel.now_ms = 600;  // Trigger watchdog again
    sup.update(tel);
    r.check(sup.state() == ActuatorState::kPassiveDamp, "Watchdog #2 -> kPassiveDamp");
    tel.now_ms = 850;  // > 200ms passive_damp_ms
    sup.update(tel);
    r.check(sup.state() == ActuatorState::kDisarmed && (sup.faults() & kFaultCanWatchdog) != 0,
            "PassiveDamp expiry -> kDisarmed + kFaultCanWatchdog");
    r.check(sup.clear_faults(tel), "clear_faults succeeds when bus is healthy");

    r.check(sup.request_arm(tel, false), "Re-arm over CLI");
    tel.vbus_v = 31.0f;
    sup.update(tel);
    r.check(sup.state() == ActuatorState::kFaultLatched && (sup.faults() & kFaultOvp) != 0, "31V -> kFaultLatched + kFaultOvp");
    r.check(!sup.clear_faults(tel), "clear_faults blocked while OVP persists");
    tel.vbus_v = 24.0f;
    r.check(sup.clear_faults(tel), "clear_faults succeeds after VBUS returns to 24V");
    return r;
}

void print_result(const StageResult& r) {
    const char* badge = r.ok() ? "PASS" : "TODO/FAIL";
    std::printf("[%s] %s (%d/%d)\n", badge, r.name, r.passed, r.total);
    for (const auto& f : r.failures) {
        std::printf("%s\n", f.c_str());
    }
}

}  // namespace

int main(int argc, char** argv) {
    const std::string target = (argc > 1) ? argv[1] : "all";
    std::vector<StageResult> results;

    if (target == "0" || target == "all") results.push_back(run_stage0());
    if (target == "1" || target == "all") results.push_back(run_stage1());
    if (target == "2" || target == "all") results.push_back(run_stage2());
    if (target == "3" || target == "all") results.push_back(run_stage3());
    if (target == "4" || target == "all") results.push_back(run_stage4());
    if (target == "5" || target == "all") results.push_back(run_stage5());

    if (results.empty()) {
        std::printf("Usage: test_core_suite [0|1|2|3|4|5|all]\n");
        return 2;
    }

    int all_ok = 1;
    for (const auto& r : results) {
        print_result(r);
        if (!r.ok()) {
            all_ok = 0;
        }
    }
    return all_ok ? 0 : 1;
}

#pragma once

#include <algorithm>
#include <cmath>
#include "core/mit_can_codec.h"

namespace noah::core {

struct JointKinematics {
    float gear_ratio = 6.0f;           // 6.0:1 or 7.5:1 planetary
    float efficiency = 0.88f;          // Gearbox mechanical efficiency
    float kt_nm_per_a = 0.025f;        // 5010 360KV effective torque constant
    float joint_zero_rotor_rad = 0.0f; // Rotor multi-turn offset for joint zero
    float rotor_sign = 1.0f;           // +1.0 or -1.0

    // TODO(1C-4): Convert multi-turn rotor angle (rad) to joint angle (rad).
    // Refer to firmware/actuator_esp32s3/guides/GUIDE_1C4_IMPEDANCE.md
    float rotor_to_joint_pos(float rotor_rad) const {
        (void)rotor_rad;
        return 0.0f;
    }

    // TODO(1C-4): Convert rotor angular velocity (rad/s) to joint velocity (rad/s).
    float rotor_to_joint_vel(float rotor_vel_rad_s) const {
        (void)rotor_vel_rad_s;
        return 0.0f;
    }

    // TODO(1C-4): Convert motor q-axis current (A) to estimated joint torque (Nm).
    float iq_to_joint_torque(float iq_a) const {
        (void)iq_a;
        return 0.0f;
    }

    // TODO(1C-4): Convert desired joint torque (Nm) to motor q-axis current (A).
    float joint_torque_to_iq(float tau_joint_nm) const {
        (void)tau_joint_nm;
        return 0.0f;
    }
};

struct ImpedanceOutput {
    float tau_joint_nm = 0.0f;
    float iq_des_a = 0.0f;
    bool current_saturated = false;
};

// TODO(1C-4): Compute thermal derating factor in [0.0, 1.0] (1.0 <= warn_c, 0.0 >= trip_c, NaN -> 1.0).
inline float compute_thermal_derate_scale(
    float temp_c,
    float warn_c = 75.0f,
    float trip_c = 90.0f) {
    (void)temp_c;
    (void)warn_c;
    (void)trip_c;
    return 0.0f;
}

// TODO(1C-4): Evaluate MIT impedance law, apply torque & thermal-derated current limits.
inline ImpedanceOutput compute_mit_impedance(
    const MITCommand& cmd,
    float q_joint_rad,
    float q_dot_joint_rad_s,
    const JointKinematics& kin,
    float i_limit_a,
    float tau_limit_nm,
    float thermal_scale = 1.0f) {
    (void)cmd;
    (void)q_joint_rad;
    (void)q_dot_joint_rad_s;
    (void)kin;
    (void)i_limit_a;
    (void)tau_limit_nm;
    (void)thermal_scale;
    return ImpedanceOutput{};
}

// TODO(1C-4): Create a zero-gain hold command at `current_q_rad` for bumpless motor enable.
inline MITCommand make_bumpless_hold_command(float current_q_rad) {
    (void)current_q_rad;
    return MITCommand{};
}

}  // namespace noah::core

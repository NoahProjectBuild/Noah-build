#pragma once

#include <algorithm>
#include <cstdint>

namespace noah::core {

struct MITLimits {
    float p_min = -12.5f;
    float p_max =  12.5f;
    float v_min = -45.0f;
    float v_max =  45.0f;
    float kp_min = 0.0f;
    float kp_max = 500.0f;
    float kd_min = 0.0f;
    float kd_max = 5.0f;
    float t_min = -18.0f;
    float t_max =  18.0f;
};

enum class MITSpecialFrame : uint8_t {
    kNone = 0,
    kEnterMotorMode = 0xFC,
    kExitMotorMode  = 0xFD,
    kZeroPosition   = 0xFE,
    kClearFaults    = 0xFB,
};

struct MITCommand {
    float p_des = 0.0f;
    float v_des = 0.0f;
    float kp = 0.0f;
    float kd = 0.0f;
    float t_ff = 0.0f;
};

struct MITState {
    uint8_t node_id = 1;       // [1..12]
    uint8_t fault_nibble = 0;  // [0..15]
    float pos = 0.0f;
    float vel = 0.0f;
    float torque = 0.0f;
    float vbus_v = 0.0f;       // Packed in byte 6 (0.2 V/LSB, 0..51.0 V)
    float temp_c = 0.0f;       // Packed in byte 7 (1 degC/LSB, 0..255 degC)
};

// TODO(1C-3): Quantize float x in [x_min, x_max] into an unsigned integer of `bits` width.
// Refer to firmware/actuator_esp32s3/guides/GUIDE_1C3_MIT_CAN.md
inline uint32_t float_to_uint(float x, float x_min, float x_max, int bits) {
    const float clamped = std::clamp(x, x_min, x_max);
    const float span = x_max - x_min;
    const uint32_t max_int = (bits >= 32) ? 0xFFFFFFFFu : ((1u << bits) - 1u);
    const float scaled = ((clamped - x_min) / span) * max_int;
    return static_cast<uint32_t>(scaled + 0.5f) & max_int;
}

// TODO(1C-3): Dequantize `bits`-wide unsigned integer back into float in [x_min, x_max].
inline float uint_to_float(uint32_t x_int, float x_min, float x_max, int bits) {
    const uint32_t max_int = (bits >= 32) ? 0xFFFFFFFFu : ((1u << bits) - 1u);
    const float span = x_max - x_min;
    return (static_cast<float>(x_int & max_int) * span) / static_cast<float>(max_int) + x_min;
}

// TODO(1C-3): Detect 8-byte MIT special mode frames (bytes 0..6 == 0xFF, byte 7 == FC/FD/FE/FB).
inline MITSpecialFrame detect_mit_special_frame(const uint8_t data[8]) {
    for (int i = 0; i < 7; i++) {
        if (data[i] != 0xFFu) {
            return MITSpecialFrame::kNone;
        }
    }
    switch (data[7]) {
        case 0xFCu: return MITSpecialFrame::kEnterMotorMode;
        case 0xFDu: return MITSpecialFrame::kExitMotorMode;
        case 0xFEu: return MITSpecialFrame::kZeroPosition;
        case 0xFFu: return MITSpecialFrame::kClearFaults;
        default:    return MITSpecialFrame::kNone;
    }
}

// TODO(1C-3): Encode an 8-byte MIT special mode frame.
inline void encode_mit_special_frame(MITSpecialFrame cmd, uint8_t out[8]) {
    for (int i = 0; i < 7; ++i) {
        out[i] = 0xFFu;
    }

    out[7] = static_cast<uint8_t>(cmd);
}

// TODO(1C-3): Pack MITCommand (16b p_des, 12b v_des, 12b kp, 12b kd, 12b t_ff) into 8 CAN bytes.
inline void encode_mit_command(
    const MITCommand& cmd,
    uint8_t out[8],
    const MITLimits& lim = MITLimits{}) {
    (void)cmd;
    (void)lim;
    for (int i = 0; i < 8; ++i) {
        out[i] = 0u;
    }
}

// TODO(1C-3): Unpack 8 CAN bytes into MITCommand.
inline void decode_mit_command(
    const uint8_t in[8],
    MITCommand& out,
    const MITLimits& lim = MITLimits{}) {
    (void)in;
    (void)lim;
    out = MITCommand{};
}

// TODO(1C-3): Pack MITState into 8 CAN bytes (B0..B5 canonical MIT + B6 vbus*5 + B7 temp_c).
inline void encode_mit_reply(
    const MITState& st,
    uint8_t out[8],
    const MITLimits& lim = MITLimits{}) {
    (void)st;
    (void)lim;
    for (int i = 0; i < 8; ++i) {
        out[i] = 0u;
    }
}

// TODO(1C-3): Unpack 8 CAN bytes into MITState.
inline void decode_mit_reply(
    const uint8_t in[8],
    MITState& st,
    const MITLimits& lim = MITLimits{}) {
    (void)in;
    (void)lim;
    st = MITState{};
}

inline constexpr uint32_t can_rx_id_for_node(uint8_t node_id) {
    return static_cast<uint32_t>(node_id & 0x0Fu);
}

inline constexpr uint32_t can_tx_id_for_node(uint8_t node_id) {
    return 0x100u + static_cast<uint32_t>(node_id & 0x0Fu);
}

}  // namespace noah::core

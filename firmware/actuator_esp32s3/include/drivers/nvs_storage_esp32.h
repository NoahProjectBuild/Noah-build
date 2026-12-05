#pragma once

#include <cstdint>

namespace noah::drivers {

struct StoredCalibration {
    uint32_t magic = 0x4E4F4148u;  // "NOAH"
    uint16_t version = 1;
    uint8_t node_id = 1;
    uint8_t pole_pairs = 7;
    float gear_ratio = 6.0f;
    float kt_nm_per_a = 0.025f;
    int8_t sensor_direction = 1;   // +1 (CW) or -1 (CCW)
    float zero_electric_angle = 0.0f;
    float joint_zero_rotor_rad = 0.0f;
    bool calibrated = false;
};

class NoahCalibrationStore {
public:
    bool load(StoredCalibration& out_cfg);
    bool save(const StoredCalibration& cfg);
    bool clear();
};

}  // namespace noah::drivers

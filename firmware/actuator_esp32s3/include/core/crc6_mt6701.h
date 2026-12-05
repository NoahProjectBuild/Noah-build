#pragma once

#include <cstdint>

namespace noah::core {

constexpr float kTwoPi = 6.28318530717958647692f;
constexpr uint16_t kMt6701Cpr = 16384u;

enum class Mt6701FieldStatus : uint8_t {
    kNormal = 0,
    kTooStrong = 1,
    kTooWeak = 2,
    kReserved = 3,
};

struct Mt6701Frame {
    uint16_t raw_angle = 0;      // 14-bit angle [0..16383]
    float angle_rad = 0.0f;      // [0, 2*pi)
    bool track_loss = false;     // Bit 9
    bool push_button = false;    // Bit 8
    Mt6701FieldStatus field_status = Mt6701FieldStatus::kNormal;  // Bits [7:6]
    uint8_t crc_rx = 0;          // Bits [5:0]
    uint8_t crc_calc = 0;
    bool crc_ok = false;
};

// MagnTek MT6701 CRC-6 lookup table for polynomial x^6 + x + 1 (0x03).
inline constexpr uint8_t kMt6701Crc6Table[64] = {
    0x00, 0x03, 0x06, 0x05, 0x0C, 0x0F, 0x0A, 0x09,
    0x18, 0x1B, 0x1E, 0x1D, 0x14, 0x17, 0x12, 0x11,
    0x30, 0x33, 0x36, 0x35, 0x3C, 0x3F, 0x3A, 0x39,
    0x28, 0x2B, 0x2E, 0x2D, 0x24, 0x27, 0x22, 0x21,
    0x23, 0x20, 0x25, 0x26, 0x2F, 0x2C, 0x29, 0x2A,
    0x3B, 0x38, 0x3D, 0x3E, 0x37, 0x34, 0x31, 0x32,
    0x13, 0x10, 0x15, 0x16, 0x1F, 0x1C, 0x19, 0x1A,
    0x0B, 0x08, 0x0D, 0x0E, 0x07, 0x04, 0x01, 0x02,
};

// TODO(1C-2): Compute 6-bit CRC over the 18-bit payload [D13:0 | Mg3:0] using kMt6701Crc6Table.
// Refer to firmware/actuator_esp32s3/guides/GUIDE_1C2_SPI_PROTOCOLS.md
inline uint8_t crc6_mt6701_18bit(uint32_t data18) {
    uint8_t idx = static_cast<uint8_t>((data18 >> 12) & 0x03Fu);
    uint8_t crc = static_cast<uint8_t>((data18 >> 6) & 0x03Fu);
    idx = static_cast<uint8_t>(crc ^ kMt6701Crc6Table[idx]);

    crc = static_cast<uint8_t>(data18 & 0x03Fu);
    idx = static_cast<uint8_t>(crc ^ kMt6701Crc6Table[idx]);
    return kMt6701Crc6Table[idx];
}

// TODO(1C-2): Unpack 24-bit MT6701 SSI frame into Mt6701Frame and verify CRC-6.
inline Mt6701Frame decode_mt6701_ssi24(uint32_t raw24) {
    Mt6701Frame frame{};
    const uint32_t m = raw24 & 0x00FFFFFFu;                         // 14 bit angle
    frame.raw_angle = static_cast<uint16_t>((m >> 10) & 0x03FFFu);
    frame.angle_rad = (static_cast<float>(frame.raw_angle) / static_cast<float>(kMt6701Cpr)) * kTwoPi;

    frame.track_loss = ((m >> 9) & 0x01u) != 0u;                           // Bit 9
    frame.push_button = ((m >> 8) & 0x01u) != 0u;                          // Bit 8

    frame.field_status = static_cast<Mt6701FieldStatus>((m >> 6) & 0x03u); // Bits [7:6]

    frame.crc_rx = static_cast<uint8_t>(m & 0x3Fu);
    frame.crc_calc = crc6_mt6701_18bit(m >> 6);
    frame.crc_ok = (frame.crc_rx == frame.crc_calc);

    return frame;
}

}  // namespace noah::core

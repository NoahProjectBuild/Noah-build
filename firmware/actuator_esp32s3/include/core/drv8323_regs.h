#pragma once

#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>

namespace noah::core {

enum class Drv8323Reg : uint8_t {
    kFaultStatus1 = 0x00,
    kVgsStatus2   = 0x01,
    kDriverCtrl   = 0x02,
    kGateDriveHs  = 0x03,
    kGateDriveLs  = 0x04,
    kOcpCtrl      = 0x05,
    kCsaCtrl      = 0x06,
};

// Gate drive peak current codes (bits [7:4] = IDRIVEP, bits [3:0] = IDRIVEN).
enum class Drv8323IDriveP : uint8_t {
    k10mA   = 0x0,
    k30mA   = 0x1,
    k60mA   = 0x2,
    k80mA   = 0x3,
    k120mA  = 0x4,
    k140mA  = 0x5,
    k170mA  = 0x6,
    k190mA  = 0x7,
    k260mA  = 0x8,
    k330mA  = 0x9,
    k370mA  = 0xA,
    k440mA  = 0xB,
    k570mA  = 0xC,
    k680mA  = 0xD,
    k820mA  = 0xE,
    k1000mA = 0xF,
};

enum class Drv8323IDriveN : uint8_t {
    k20mA   = 0x0,
    k60mA   = 0x1,
    k120mA  = 0x2,
    k160mA  = 0x3,
    k240mA  = 0x4,
    k280mA  = 0x5,
    k340mA  = 0x6,
    k380mA  = 0x7,
    k520mA  = 0x8,
    k660mA  = 0x9,
    k740mA  = 0xA,
    k880mA  = 0xB,
    k1140mA = 0xC,
    k1360mA = 0xD,
    k1640mA = 0xE,
    k2000mA = 0xF,
};

// TODO(1C-2): Build 16-bit SPI write frame: [15]=0 (W), [14:11]=reg, [10:0]=data11.
// Refer to firmware/actuator_esp32s3/guides/GUIDE_1C2_SPI_PROTOCOLS.md
inline uint16_t drv8323_make_write_frame(uint8_t reg, uint16_t data11) {
    return static_cast<uint16_t>(
        ((static_cast<uint16_t>(reg) & 0x07Fu) << 11) | (data11 & 0x07FFu)
    );
}

// TODO(1C-2): Build 16-bit SPI read frame: [15]=1 (R), [14:11]=reg, [10:0]=0.
inline uint16_t drv8323_make_read_frame(uint8_t reg) {
    return static_cast<uint16_t>(
        (1u << 15) | ((static_cast<uint16_t>(reg) & 0x0Fu) << 11) 
    );
}

// TODO(1C-2): Extract 11-bit register payload [10:0] from 16-bit SPI response word.
inline uint16_t drv8323_extract_data(uint16_t rx_word) {
    return static_cast<uint16_t>(rx_word & 0x07FFu);
}

// TODO(1C-2): Build Register 0x02 (Driver Control) 11-bit value.
// Bits [6:5]=PWM_MODE (00b=6x, 01b=3x), [2]=COAST, [1]=BRAKE, [0]=CLR_FLT.
inline uint16_t drv8323_build_driver_ctrl(
    bool pwm_mode_6x = true,
    bool coast = false,
    bool brake = false,
    bool clr_flt = false) {
    uint16_t val = 0;
    if (!pwm_mode_6x) { val |= (1u << 5 ); }
    if (coast) { val |= (1u << 2); }
    if (brake) { val |= (1u << 1); }
    if (clr_flt) { val |= (1u << 0); }
    return static_cast<uint16_t>(val & 0x07FFu);
}

inline constexpr uint16_t drv8323_build_gate_hs(
    Drv8323IDriveP idrivep = Drv8323IDriveP::k260mA,
    Drv8323IDriveN idriven = Drv8323IDriveN::k520mA,
    uint8_t lock_bits = 0x3u) {
    return static_cast<uint16_t>(((static_cast<uint16_t>(lock_bits) & 0x07u) << 8) |
                                 ((static_cast<uint16_t>(idrivep) & 0x0Fu) << 4) |
                                 (static_cast<uint16_t>(idriven) & 0x0Fu));
}

inline constexpr uint16_t drv8323_build_gate_ls(
    bool cbc = true,
    uint8_t tdrive_code = 0x2u,
    Drv8323IDriveP idrivep = Drv8323IDriveP::k260mA,
    Drv8323IDriveN idriven = Drv8323IDriveN::k520mA) {
    return static_cast<uint16_t>(((cbc ? 1u : 0u) << 10) |
                                 ((static_cast<uint16_t>(tdrive_code) & 0x03u) << 8) |
                                 ((static_cast<uint16_t>(idrivep) & 0x0Fu) << 4) |
                                 (static_cast<uint16_t>(idriven) & 0x0Fu));
}

inline constexpr uint16_t drv8323_build_ocp_ctrl(
    uint8_t deadtime_code = 0x1u,
    bool ocp_latched = true,
    uint8_t deglitch_code = 0x2u,
    uint8_t vds_lvl = 0x9u) {
    const uint16_t ocp_mode = ocp_latched ? 0x0u : 0x1u;
    return static_cast<uint16_t>(((static_cast<uint16_t>(deadtime_code) & 0x03u) << 8) |
                                 (ocp_mode << 6) |
                                 ((static_cast<uint16_t>(deglitch_code) & 0x03u) << 4) |
                                 (static_cast<uint16_t>(vds_lvl) & 0x0Fu));
}

// TODO(1C-2): Build Register 0x06 (CSA Control) 11-bit value.
// CRITICAL: Bit 9 (VREF_DIV) MUST be 1 for bidirectional 1.65V midpoint sensing!
// Expected: gain_vv=10,cal_all=false -> 0x0243; gain_vv=20 -> 0x0283; cal_all=true -> 0x025F.
inline uint16_t drv8323_build_csa_ctrl(
    int gain_vv = 10,
    bool cal_all = false,
    uint8_t sen_lvl = 0x3u) {
        uint16_t gain_code = 0x01u;
        if (gain_vv == 5)       gain_code = 0x0u;
        else if (gain_vv == 10) gain_code = 0x1u;
        else if (gain_vv == 20) gain_code = 0x2u;
        else if (gain_vv == 40) gain_code = 0x3u;
        
        uint16_t val = static_cast<uint16_t>(
            (1u << 9) |
            ((gain_code & 0x03u) << 6) |
            (static_cast<uint16_t>(sen_lvl) & 0x03u)
        );
        if (cal_all) {
            val |= (0x07u << 2);
        }
    return static_cast<uint16_t>(val & 0x07FFu);
}

inline void drv8323_decode_faults(uint16_t reg0, uint16_t reg1, char* buf, size_t len) {
    if (!buf || len == 0) {
        return;
    }
    const uint16_t r0 = reg0 & 0x07FFu;
    const uint16_t r1 = reg1 & 0x07FFu;
    if (r0 == 0u && r1 == 0u) {
        std::snprintf(buf, len, "NONE");
        return;
    }

    buf[0] = '\0';
    auto append_flag = [&](const char* name) {
        const size_t cur = std::strlen(buf);
        if (cur + std::strlen(name) + 2 >= len) {
            return;
        }
        if (cur > 0) {
            std::strcat(buf, " ");
        }
        std::strcat(buf, name);
    };

    if (r0 & (1u << 10)) append_flag("FAULT");
    if (r0 & (1u << 9))  append_flag("VDS_OCP");
    if (r0 & (1u << 8))  append_flag("GDF");
    if (r0 & (1u << 7))  append_flag("UVLO");
    if (r0 & (1u << 6))  append_flag("OTSD");
    if (r0 & (1u << 5))  append_flag("VDS_HA");
    if (r0 & (1u << 4))  append_flag("VDS_LA");
    if (r0 & (1u << 3))  append_flag("VDS_HB");
    if (r0 & (1u << 2))  append_flag("VDS_LB");
    if (r0 & (1u << 1))  append_flag("VDS_HC");
    if (r0 & (1u << 0))  append_flag("VDS_LC");

    if (r1 & (1u << 10)) append_flag("SA_OC");
    if (r1 & (1u << 9))  append_flag("SB_OC");
    if (r1 & (1u << 8))  append_flag("SC_OC");
    if (r1 & (1u << 7))  append_flag("OTW");
    if (r1 & (1u << 6))  append_flag("CPUV");
    if (r1 & (1u << 5))  append_flag("VGS_HA");
    if (r1 & (1u << 4))  append_flag("VGS_LA");
    if (r1 & (1u << 3))  append_flag("VGS_HB");
    if (r1 & (1u << 2))  append_flag("VGS_LB");
    if (r1 & (1u << 1))  append_flag("VGS_HC");
    if (r1 & (1u << 0))  append_flag("VGS_LC");
}

}  // namespace noah::core

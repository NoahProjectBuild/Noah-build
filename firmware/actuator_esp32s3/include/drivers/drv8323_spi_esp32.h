#pragma once

#include <cstdint>
#include "core/drv8323_regs.h"
#include "driver/spi_master.h"

namespace noah::drivers {

class NoahDRV8323Driver {
public:
    NoahDRV8323Driver(
        int pin_mosi,
        int pin_miso,
        int pin_sclk,
        int pin_cs,
        int pin_enable,
        int pin_nfault);

    bool begin();
    void setEnabled(bool en);
    bool isEnabled() const { return enabled_; }
    bool isFaultPinActive() const;

    bool configureDefault(int csa_gain_vv = 10);
    bool runCsaCalibration(int csa_gain_vv = 10);
    bool clearLatchedFaults();

    uint16_t readReg(uint8_t reg);
    bool writeReg(uint8_t reg, uint16_t data11);
    bool readAllRegs(uint16_t out_regs[7]);

private:
    uint16_t transfer16(uint16_t tx_word);

    int pin_mosi_;
    int pin_miso_;
    int pin_sclk_;
    int pin_cs_;
    int pin_enable_;
    int pin_nfault_;
    bool initialized_ = false;
    bool enabled_ = false;
    spi_device_handle_t spi_dev_ = nullptr;
};

}  // namespace noah::drivers

#include "drivers/drv8323_spi_esp32.h"
#include <Arduino.h>

namespace noah::drivers {

NoahDRV8323Driver::NoahDRV8323Driver(
    int pin_mosi,
    int pin_miso,
    int pin_sclk,
    int pin_cs,
    int pin_enable,
    int pin_nfault)
    : pin_mosi_(pin_mosi),
      pin_miso_(pin_miso),
      pin_sclk_(pin_sclk),
      pin_cs_(pin_cs),
      pin_enable_(pin_enable),
      pin_nfault_(pin_nfault) {}

bool NoahDRV8323Driver::begin() {
    if (initialized_) {
        return true;
    }

    pinMode(pin_enable_, OUTPUT);
    digitalWrite(pin_enable_, LOW);
    enabled_ = false;

    pinMode(pin_nfault_, INPUT_PULLUP);
    pinMode(pin_cs_, OUTPUT);
    digitalWrite(pin_cs_, HIGH);

    spi_bus_config_t bus_cfg = {};
    bus_cfg.mosi_io_num = pin_mosi_;
    bus_cfg.miso_io_num = pin_miso_;
    bus_cfg.sclk_io_num = pin_sclk_;
    bus_cfg.quadwp_io_num = -1;
    bus_cfg.quadhd_io_num = -1;
    bus_cfg.max_transfer_sz = 16;

    esp_err_t ret = spi_bus_initialize(SPI3_HOST, &bus_cfg, SPI_DMA_DISABLED);
    if (ret != ESP_OK && ret != ESP_ERR_INVALID_STATE) {
        return false;
    }

    spi_device_interface_config_t dev_cfg = {};
    dev_cfg.command_bits = 0;
    dev_cfg.address_bits = 0;
    dev_cfg.dummy_bits = 0;
    dev_cfg.mode = 1;  // DRV8323 SPI: CPOL=0, CPHA=1 (sample on falling edge)
    dev_cfg.cs_ena_pretrans = 2;
    dev_cfg.cs_ena_posttrans = 2;
    dev_cfg.clock_speed_hz = 1000000;  // 1 MHz conservative
    dev_cfg.spics_io_num = pin_cs_;
    dev_cfg.queue_size = 1;

    ret = spi_bus_add_device(SPI3_HOST, &dev_cfg, &spi_dev_);
    if (ret != ESP_OK) {
        return false;
    }

    initialized_ = true;
    return true;
}

void NoahDRV8323Driver::setEnabled(bool en) {
    digitalWrite(pin_enable_, en ? HIGH : LOW);
    enabled_ = en;
    if (en) {
        delay(2);  // DRV8323 wake-up time (t_WAKE <= 1 ms)
    }
}

bool NoahDRV8323Driver::isFaultPinActive() const {
    return digitalRead(pin_nfault_) == LOW;
}

uint16_t NoahDRV8323Driver::transfer16(uint16_t tx_word) {
    if (!initialized_ || spi_dev_ == nullptr) {
        return 0;
    }
    spi_transaction_t trans = {};
    trans.flags = SPI_TRANS_USE_TXDATA | SPI_TRANS_USE_RXDATA;
    trans.length = 16;
    trans.rxlength = 16;
    trans.tx_data[0] = static_cast<uint8_t>((tx_word >> 8) & 0xFFu);
    trans.tx_data[1] = static_cast<uint8_t>(tx_word & 0xFFu);

    if (spi_device_polling_transmit(spi_dev_, &trans) != ESP_OK) {
        return 0;
    }
    return static_cast<uint16_t>((static_cast<uint16_t>(trans.rx_data[0]) << 8) | trans.rx_data[1]);
}

uint16_t NoahDRV8323Driver::readReg(uint8_t reg) {
    const uint16_t rx = transfer16(noah::core::drv8323_make_read_frame(reg));
    return noah::core::drv8323_extract_data(rx);
}

bool NoahDRV8323Driver::writeReg(uint8_t reg, uint16_t data11) {
    transfer16(noah::core::drv8323_make_write_frame(reg, data11));
    delayMicroseconds(5);
    const uint16_t verify = readReg(reg);
    return (verify == (data11 & 0x07FFu)) || (reg == static_cast<uint8_t>(noah::core::Drv8323Reg::kDriverCtrl));
}

bool NoahDRV8323Driver::configureDefault(int csa_gain_vv) {
    if (!enabled_) {
        setEnabled(true);
    }
    bool ok = true;
    ok &= writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kDriverCtrl),
                   noah::core::drv8323_build_driver_ctrl(true, false, false, true));
    ok &= writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kGateDriveHs),
                   noah::core::drv8323_build_gate_hs());
    ok &= writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kGateDriveLs),
                   noah::core::drv8323_build_gate_ls());
    ok &= writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kOcpCtrl),
                   noah::core::drv8323_build_ocp_ctrl());
    ok &= writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kCsaCtrl),
                   noah::core::drv8323_build_csa_ctrl(csa_gain_vv, false));
    return ok;
}

bool NoahDRV8323Driver::runCsaCalibration(int csa_gain_vv) {
    if (!enabled_) {
        setEnabled(true);
    }
    // Short CSA inputs internally to auto-zero amplifier offset.
    const uint16_t cal_val = noah::core::drv8323_build_csa_ctrl(csa_gain_vv, true);
    const bool cal_ok = writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kCsaCtrl), cal_val);
    delay(2);
    const uint16_t norm_val = noah::core::drv8323_build_csa_ctrl(csa_gain_vv, false);
    const bool norm_ok = writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kCsaCtrl), norm_val);
    return cal_ok && norm_ok;
}

bool NoahDRV8323Driver::clearLatchedFaults() {
    if (!enabled_) {
        return false;
    }
    const uint16_t cur = readReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kDriverCtrl));
    return writeReg(static_cast<uint8_t>(noah::core::Drv8323Reg::kDriverCtrl),
                    static_cast<uint16_t>(cur | 0x0001u));
}

bool NoahDRV8323Driver::readAllRegs(uint16_t out_regs[7]) {
    if (!out_regs) {
        return false;
    }
    for (uint8_t r = 0; r < 7; ++r) {
        out_regs[r] = readReg(r);
    }
    return true;
}

}  // namespace noah::drivers

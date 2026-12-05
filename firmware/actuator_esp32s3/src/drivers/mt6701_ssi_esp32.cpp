#include "drivers/mt6701_ssi_esp32.h"
#include <Arduino.h>

namespace noah::drivers {

NoahMT6701Sensor::NoahMT6701Sensor(int pin_clk, int pin_miso, int pin_cs)
    : pin_clk_(pin_clk), pin_miso_(pin_miso), pin_cs_(pin_cs) {}

bool NoahMT6701Sensor::begin() {
    if (initialized_) {
        return true;
    }

    pinMode(pin_cs_, OUTPUT);
    digitalWrite(pin_cs_, HIGH);

    spi_bus_config_t bus_cfg = {};
    bus_cfg.mosi_io_num = -1;
    bus_cfg.miso_io_num = pin_miso_;
    bus_cfg.sclk_io_num = pin_clk_;
    bus_cfg.quadwp_io_num = -1;
    bus_cfg.quadhd_io_num = -1;
    bus_cfg.max_transfer_sz = 16;

    esp_err_t ret = spi_bus_initialize(SPI2_HOST, &bus_cfg, SPI_DMA_DISABLED);
    if (ret != ESP_OK && ret != ESP_ERR_INVALID_STATE) {
        return false;
    }

    spi_device_interface_config_t dev_cfg = {};
    dev_cfg.command_bits = 0;
    dev_cfg.address_bits = 0;
    dev_cfg.dummy_bits = 0;
    dev_cfg.mode = 1;  // CPOL=0, CPHA=1 (MT6701 SSI)
    dev_cfg.duty_cycle_pos = 0;
    dev_cfg.cs_ena_pretrans = 4;
    dev_cfg.cs_ena_posttrans = 0;
    dev_cfg.clock_speed_hz = 4000000;  // 4 MHz
    dev_cfg.spics_io_num = pin_cs_;
    dev_cfg.queue_size = 1;

    ret = spi_bus_add_device(SPI2_HOST, &dev_cfg, &spi_dev_);
    if (ret != ESP_OK) {
        return false;
    }

    initialized_ = true;
    readFrame();
    return true;
}

void NoahMT6701Sensor::init() {
    begin();
    this->Sensor::init();
}

noah::core::Mt6701Frame NoahMT6701Sensor::readFrame() {
    if (!initialized_ || spi_dev_ == nullptr) {
        return last_frame_;
    }

    spi_transaction_t trans = {};
    trans.flags = SPI_TRANS_USE_RXDATA;
    trans.length = 24;
    trans.rxlength = 24;

    if (spi_device_polling_transmit(spi_dev_, &trans) == ESP_OK) {
        ++read_count_;
        const uint32_t raw24 =
            (static_cast<uint32_t>(trans.rx_data[0]) << 16) |
            (static_cast<uint32_t>(trans.rx_data[1]) << 8) |
            static_cast<uint32_t>(trans.rx_data[2]);
        const auto frame = noah::core::decode_mt6701_ssi24(raw24);
        if (frame.crc_ok) {
            last_frame_ = frame;
        } else {
            ++crc_errors_;
            last_frame_.crc_ok = false;
            last_frame_.crc_rx = frame.crc_rx;
            last_frame_.crc_calc = frame.crc_calc;
        }
    }
    return last_frame_;
}

float NoahMT6701Sensor::getSensorAngle() {
    const auto frame = readFrame();
    return frame.angle_rad;
}

}  // namespace noah::drivers

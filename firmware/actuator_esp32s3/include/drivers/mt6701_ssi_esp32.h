#pragma once

#include <SimpleFOC.h>
#include "core/crc6_mt6701.h"
#include "driver/spi_master.h"

namespace noah::drivers {

// SimpleFOC Sensor subclass for MagnTek MT6701CT-ACD-R via ESP32-S3 SPI2_HOST (3-wire SSI).
class NoahMT6701Sensor : public Sensor {
public:
    NoahMT6701Sensor(int pin_clk, int pin_miso, int pin_cs);

    bool begin();
    void init() override;
    float getSensorAngle() override;

    noah::core::Mt6701Frame readFrame();
    const noah::core::Mt6701Frame& lastFrame() const { return last_frame_; }
    uint32_t crcErrorCount() const { return crc_errors_; }
    uint32_t readCount() const { return read_count_; }
    bool isHealthy() const { return initialized_ && last_frame_.crc_ok && !last_frame_.track_loss; }

private:
    int pin_clk_;
    int pin_miso_;
    int pin_cs_;
    bool initialized_ = false;
    spi_device_handle_t spi_dev_ = nullptr;
    noah::core::Mt6701Frame last_frame_{};
    uint32_t crc_errors_ = 0;
    uint32_t read_count_ = 0;
};

}  // namespace noah::drivers

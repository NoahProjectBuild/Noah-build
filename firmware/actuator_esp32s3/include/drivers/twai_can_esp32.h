#pragma once

#include <cstdint>
#include "driver/twai.h"

namespace noah::drivers {

struct CanFrame {
    uint32_t id = 0;
    uint8_t dlc = 8;
    bool self_reception = false;
    uint8_t data[8] = {0};
};

class NoahCanBus {
public:
    NoahCanBus(int pin_tx, int pin_rx);

    bool begin(bool no_ack_self_test = false);
    void stop();

    bool send(uint32_t id, const uint8_t data[8], uint8_t dlc = 8, bool self_reception = false);
    bool receive(CanFrame& out_frame);
    void serviceAlerts();

    bool isRunning() const { return running_; }
    uint32_t txCount() const { return tx_count_; }
    uint32_t rxCount() const { return rx_count_; }
    uint32_t txErrors() const { return tx_errors_; }
    uint32_t busOffCount() const { return bus_off_count_; }

private:
    int pin_tx_;
    int pin_rx_;
    bool running_ = false;
    uint32_t tx_count_ = 0;
    uint32_t rx_count_ = 0;
    uint32_t tx_errors_ = 0;
    uint32_t bus_off_count_ = 0;
};

}  // namespace noah::drivers

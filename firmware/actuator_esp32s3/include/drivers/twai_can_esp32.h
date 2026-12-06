#pragma once

#include <cstdint>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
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

    // 1C-0: interrupt-driven RX path. Spawns a dedicated RX task that blocks on
    // the TWAI hardware RX queue (woken instantly by the TWAI ISR), copies frames
    // into a lock-free SPSC software ring, and notifies the registered comms task
    // so it can block via waitForRx() instead of polling (low-jitter 1 kHz MIT RX).
    bool attachRxNotify(TaskHandle_t task);
    void detachRxNotify();
    bool waitForRx(uint32_t timeout_ms);  // true = frame pending, false = timeout

    bool isRunning() const { return running_; }
    uint32_t txCount() const { return tx_count_; }
    uint32_t rxCount() const { return rx_count_; }
    uint32_t txErrors() const { return tx_errors_; }
    uint32_t busOffCount() const { return bus_off_count_; }

private:
    static void rx_task_trampoline(void* arg);

    static constexpr uint32_t kRxRingSize = 64;  // power of two

    int pin_tx_;
    int pin_rx_;
    TaskHandle_t rx_task_ = nullptr;        // internal dedicated RX task
    TaskHandle_t rx_notify_task_ = nullptr; // comms task woken on frame arrival
    volatile bool rx_task_running_ = false;
    CanFrame rx_ring_[kRxRingSize]{};      // SPSC ring: rx task writes head, receive() reads tail
    volatile uint32_t rx_head_ = 0;
    volatile uint32_t rx_tail_ = 0;
    bool running_ = false;
    uint32_t tx_count_ = 0;
    uint32_t rx_count_ = 0;
    uint32_t tx_errors_ = 0;
    uint32_t bus_off_count_ = 0;
};

}  // namespace noah::drivers

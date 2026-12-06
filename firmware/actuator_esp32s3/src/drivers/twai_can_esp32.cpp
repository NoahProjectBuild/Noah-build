#include "drivers/twai_can_esp32.h"

namespace noah::drivers {

NoahCanBus::NoahCanBus(int pin_tx, int pin_rx) : pin_tx_(pin_tx), pin_rx_(pin_rx) {}

bool NoahCanBus::begin(bool no_ack_self_test) {
    if (running_) {
        stop();
    }

    const twai_mode_t mode = no_ack_self_test ? TWAI_MODE_NO_ACK : TWAI_MODE_NORMAL;
    twai_general_config_t g_cfg = TWAI_GENERAL_CONFIG_DEFAULT(
        static_cast<gpio_num_t>(pin_tx_),
        static_cast<gpio_num_t>(pin_rx_),
        mode);
    g_cfg.tx_queue_len = 16;
    g_cfg.rx_queue_len = 32;

    twai_timing_config_t t_cfg = TWAI_TIMING_CONFIG_1MBITS();
    twai_filter_config_t f_cfg = TWAI_FILTER_CONFIG_ACCEPT_ALL();

    if (twai_driver_install(&g_cfg, &t_cfg, &f_cfg) != ESP_OK) {
        return false;
    }
    if (twai_start() != ESP_OK) {
        twai_driver_uninstall();
        return false;
    }

    twai_reconfigure_alerts(TWAI_ALERT_BUS_OFF | TWAI_ALERT_ERR_PASS | TWAI_ALERT_BUS_RECOVERED, nullptr);
    running_ = true;
    return true;
}

void NoahCanBus::stop() {
    if (!running_) {
        return;
    }
    detachRxNotify();
    twai_stop();
    twai_driver_uninstall();
    running_ = false;
}

bool NoahCanBus::attachRxNotify(TaskHandle_t task) {
    detachRxNotify();
    if (!running_ || task == nullptr) {
        return false;
    }
    rx_notify_task_ = task;
    rx_head_ = 0;
    rx_tail_ = 0;
    rx_task_running_ = true;
    if (xTaskCreate(rx_task_trampoline, "noah_canrx", 2048, this, 5, &rx_task_) != pdPASS) {
        rx_task_ = nullptr;
        rx_task_running_ = false;
        rx_notify_task_ = nullptr;
        return false;
    }
    return true;
}

void NoahCanBus::detachRxNotify() {
    rx_task_running_ = false;
    TaskHandle_t task = rx_task_;
    rx_task_ = nullptr;
    rx_notify_task_ = nullptr;
    if (task != nullptr) {
        // The RX task exits within one 100 ms blocking-receive timeout window.
        vTaskDelay(pdMS_TO_TICKS(110));
    }
}

bool NoahCanBus::waitForRx(uint32_t timeout_ms) {
    return ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(timeout_ms)) > 0;
}

// Dedicated RX task: blocks on the TWAI hardware RX queue (the TWAI ISR wakes it
// the instant a frame lands), forwards frames into the SPSC ring, and notifies the
// comms task. The 100 ms timeout is only a shutdown check, not a polling cadence.
void NoahCanBus::rx_task_trampoline(void* arg) {
    auto* self = static_cast<NoahCanBus*>(arg);
    while (self->rx_task_running_ && self->running_) {
        twai_message_t msg = {};
        if (twai_receive(&msg, pdMS_TO_TICKS(100)) != ESP_OK) {
            continue;
        }
        const uint32_t head = self->rx_head_;
        if (head - self->rx_tail_ < kRxRingSize) {
            CanFrame& slot = self->rx_ring_[head & (kRxRingSize - 1)];
            slot.id = msg.identifier;
            slot.dlc = msg.data_length_code;
            slot.self_reception = (msg.self != 0);
            for (uint8_t i = 0; i < 8; ++i) {
                slot.data[i] = (i < msg.data_length_code) ? msg.data[i] : 0;
            }
        }
        // Ring full: drop the new frame (comms task is expected to drain at >= 1 kHz).
        self->rx_head_ = head + 1;
        TaskHandle_t notify = self->rx_notify_task_;
        if (notify != nullptr) {
            xTaskNotifyGive(notify);
        }
    }
    vTaskDelete(nullptr);
}

bool NoahCanBus::send(uint32_t id, const uint8_t data[8], uint8_t dlc, bool self_reception) {
    if (!running_) {
        return false;
    }
    twai_message_t msg = {};
    msg.identifier = id;
    msg.data_length_code = (dlc <= 8) ? dlc : 8;
    msg.self = self_reception ? 1 : 0;
    for (uint8_t i = 0; i < msg.data_length_code; ++i) {
        msg.data[i] = data[i];
    }

    if (twai_transmit(&msg, 0) == ESP_OK) {
        ++tx_count_;
        return true;
    }
    ++tx_errors_;
    return false;
}

bool NoahCanBus::receive(CanFrame& out_frame) {
    // 1C-0: prefer the interrupt-driven SPSC ring filled by the dedicated RX task.
    if (rx_tail_ != rx_head_) {
        out_frame = rx_ring_[rx_tail_ & (kRxRingSize - 1)];
        rx_tail_ = (rx_tail_ + 1) & (kRxRingSize - 1);
        ++rx_count_;
        return true;
    }
    if (!running_) {
        return false;
    }
    // Fallback: drain the hardware queue directly (RX task not attached, e.g. stage1~5 builds).
    twai_message_t msg = {};
    if (twai_receive(&msg, 0) != ESP_OK) {
        return false;
    }
    out_frame.id = msg.identifier;
    out_frame.dlc = msg.data_length_code;
    out_frame.self_reception = (msg.self != 0);
    for (uint8_t i = 0; i < 8; ++i) {
        out_frame.data[i] = (i < msg.data_length_code) ? msg.data[i] : 0;
    }
    ++rx_count_;
    return true;
}

void NoahCanBus::serviceAlerts() {
    if (!running_) {
        return;
    }
    uint32_t alerts = 0;
    if (twai_read_alerts(&alerts, 0) == ESP_OK) {
        if (alerts & TWAI_ALERT_BUS_OFF) {
            ++bus_off_count_;
            twai_initiate_recovery();
        }
    }
}

}  // namespace noah::drivers

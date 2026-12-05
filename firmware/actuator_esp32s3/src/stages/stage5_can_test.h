#pragma once

#include "stages/stage_common.h"
#include "core/mit_can_codec.h"
#include "drivers/twai_can_esp32.h"

namespace noah::stages {

// Stage 5: TWAI CAN 1 Mbps Self-Test (NO_ACK) & CANable Sniffer.
class Stage5CanTest {
public:
    void setup() {
        Serial.begin(115200);
        disable_radios_for_ldo_headroom();
        init_status_led_and_adc();

        pinMode(noah::pins::kPinDrvEnable, OUTPUT);
        digitalWrite(noah::pins::kPinDrvEnable, LOW);

        can_.begin(true);  // Default NO_ACK for single-board self-test
        Serial.println("\n=== Noah Stage 5: TWAI CAN 1 Mbps Test ===");
        Serial.println("Commands: 'selftest' | 'normal' | 'noack' | 'ping'");
    }

    void loop() {
        can_.serviceAlerts();

        noah::drivers::CanFrame rx{};
        while (can_.receive(rx)) {
            Serial.printf("[CAN RX] id=0x%03lX dlc=%u self=%d data=",
                          static_cast<unsigned long>(rx.id), rx.dlc, rx.self_reception ? 1 : 0);
            for (int i = 0; i < rx.dlc; ++i) {
                Serial.printf("%02X ", rx.data[i]);
            }
            Serial.println();
        }

        if (Serial.available()) {
            String line = Serial.readStringUntil('\n');
            line.trim();
            if (line == "selftest") {
                can_.begin(true);
                uint8_t tx[8] = {0};
                noah::core::MITState st{1, 0, 1.23f, -2.5f, 0.5f, 24.0f, 32.0f};
                noah::core::encode_mit_reply(st, tx);
                const bool sent = can_.send(noah::core::can_tx_id_for_node(1), tx, 8, true);
                Serial.printf("Self-test frame queued=%d (tx=%lu rx=%lu err=%lu)\n",
                              sent ? 1 : 0,
                              static_cast<unsigned long>(can_.txCount()),
                              static_cast<unsigned long>(can_.rxCount()),
                              static_cast<unsigned long>(can_.txErrors()));
            } else if (line == "normal") {
                Serial.printf("TWAI NORMAL 1Mbps: %s\n", can_.begin(false) ? "OK" : "FAIL");
            } else if (line == "noack") {
                Serial.printf("TWAI NO_ACK 1Mbps: %s\n", can_.begin(true) ? "OK" : "FAIL");
            } else if (line == "ping") {
                uint8_t tx[8] = {0};
                noah::core::MITState st{1, 0, 0.0f, 0.0f, 0.0f, read_vbus_volts(), read_ntc_celsius()};
                noah::core::encode_mit_reply(st, tx);
                can_.send(noah::core::can_tx_id_for_node(1), tx, 8, false);
            }
        }

        const uint32_t now = millis();
        if (now - last_blink_ms_ >= 500) {
            last_blink_ms_ = now;
            digitalWrite(noah::pins::kPinStatLed, !digitalRead(noah::pins::kPinStatLed));
        }
    }

private:
    noah::drivers::NoahCanBus can_{noah::pins::kPinCanTx, noah::pins::kPinCanRx};
    uint32_t last_blink_ms_ = 0;
};

}  // namespace noah::stages

# Stage 1C 액추에이터 펌웨어 및 PC CAN 벤치 레퍼런스 (`Noah QDD FOC v1.0`)

이 문서는 **`Noah QDD FOC v1.0` (`Board1`, Ø54 mm 4층 PCB)** 용 ESP32-S3 SimpleFOC + MIT-CAN 펌웨어(`firmware/actuator_esp32s3/`)와 PC 측 MIT-CAN 컨트롤러·가상 액추에이터 벤치(`software/leg_controller/`)의 아키텍처, 프로토콜, 그리고 실물 보드 도착 후 수행할 **5단계 안전 브링업 체크리스트**를 정리한 기술 레퍼런스입니다.

---

## 1. 듀얼코어 아키텍처 및 주변장치 할당

* **빌드 플랫폼**: PlatformIO + `pioarduino` (`espressif32@55.3.313`, ESP-IDF 5.5 + Arduino-ESP32 3.3.x) + `SimpleFOC` (`^2.3.5`).
  * `ESP32-S3-WROOM-1-N8` (`8MB QIO Flash`, **PSRAM 없음**, Native USB `GPIO19/20`).
  * `AP2112K-3.3` LDO 발열 여유와 ADC 노이즈 억제를 위해 부팅 시 **Wi-Fi 및 BLE를 강제 비활성화**(`WiFi.mode(WIFI_OFF)`, `btStop()`)합니다.
* **공동 개발 학습 트랙 (`GUIDE_1C1 ~ 1C6`)**: 하드웨어 래퍼와 플랫폼 설정은 준비되어 있으며, 핵심 로직(`include/core/*`, `software/leg_controller/`)은 [단계별 레고 설명서](../firmware/actuator_esp32s3/guides/README.md)를 따라 직접 구현하고 `grade.ps1`로 자가 채점합니다.

| 코어 / 주변장치 | 담당 기능 | 핀 / 파라미터 |
| :--- | :--- | :--- |
| **Core 1** (`loop`) | `SimpleFOC` 6-PWM + `2 kHz` MIT 임피던스 루프 | `MCPWM Group 0`, `25 kHz` 센터 정렬 PWM, `voltage_limit = 0.92 * VBUS` |
| **Core 0** (`commsTask`) | TWAI CAN RX/TX (**인터럽트 기반 RX 알림 블로킹 수신**, `1C-0`), `100 Hz` ADC1, `SafetySupervisor` (소프트웨어 OCP `max_phase_abs_a` 연결), USB CLI | 우선순위 `4`, `4096 B` 스택 |
| **`SPI2_HOST`** | `MT6701CT-ACD-R` 24-bit SSI 엔코더 (`4 MHz`, Mode 1) | `CLK=12`, `MISO=13`, **`ENC_CS=21`** *(실물 Board1 핀)*, CRC-6 검증 |
| **`SPI3_HOST`** | `DRV8323RSRGZR` 게이트 드라이버 설정 및 폴트 진단 (`1 MHz`, Mode 1) | `MOSI=38`, `MISO=39`, `SCLK=40`, `CS=41`, `EN=42`, `nFAULT=16` |
| **`ADC1`** | `SOA/SOB/SOC` 로우사이드 전류 + `VBUS_SENSE` + `NTC_TEMP` | `GPIO 1, 2, 4` (`5 mΩ`, `10 V/V`), `GPIO 5` (`1/11`), `GPIO 6` (`10k/10k B3380`) |
| **`TWAI`** | `SN65HVD230DR` 고속 CAN `1 Mbps` | `CAN_TX=17`, `CAN_RX=18` |
| **기타** | 상태 LED / 부트 버튼 | **`STAT_LED=14`** *(실물 Board1 핀)*, `BOOT=0` |

---

## 2. `DRV8323RS` 핵심 레지스터 설정 (`VREF_DIV = 1` 주의)

| 레지스터 | 주소 | 기본 설정값 | 핵심 의미 |
| :--- | :---: | :---: | :--- |
| `Driver Control` | `0x02` | `0x0001` | `PWM_MODE = 00b` (**6x PWM**), 기동 시 래치 폴트 클리어 |
| `Gate Drive HS/LS` | `0x03 / 0x04` | `0x388 / 0x688` | `AON6262E` 링잉 억제를 위한 완만한 슬루(`260 mA / 520 mA`) + CBC 활성화 |
| `OCP Control` | `0x05` | `0x129` | 데드타임 `100 ns`, 래치 OCP 셧다운, 디글리치 `4 µs` |
| **`CSA Control`** | **`0x06`** | **`0x0243`** *(교정 시 `0x025F`)* | **`VREF_DIV = 1` (Bit 9) 필수 유지** → `VREF/2 = 1.65 V` 양방향 중점, `CSA_GAIN = 10 V/V` (`50 mV/A`, `±33 A`) |

> [!CAUTION]
> `DRV8323RS`의 Register `0x06` Bit 9 (`VREF_DIV`)를 `0`으로 끄면 단방향 모드(`VREF = 3.3 V` 기준)로 바뀌어 양방향 상전류(`SOA/SOB/SOC`)가 포화됩니다. 반드시 `0x0243` (`10 V/V`) 또는 `0x0283` (`20 V/V`)처럼 **Bit 9 = `1`을 유지**해야 합니다.

---

## 3. MIT Mini Cheetah 8-Byte CAN 프로토콜 (`1 Mbps`)

* **CAN ID 규칙**: Host → Actuator `0x000 + node_id` (`0x001..0x00C` 다리 12축, `AUX` 상판 확장 시 `0x001..0x00F`), Actuator → Host `0x100 + node_id` (`0x101..0x10C` / 확장 `0x10F`). USB CLI `id <1..15>`로 노드 주소를 설정합니다 (`1C-0`).
* **특수 모드 프레임** (`Byte 0..6 = 0xFF`):
  * `0xFC`: **Enter Motor Mode** (현재 관절 위치로 `p_des`를 초기화하여 **Bumpless Arm**, `VBUS < 6 V` USB 단독 전원 시 차단)
  * `0xFD`: **Exit Motor Mode** (PWM 차단 / `DISARMED`)
  * `0xFE`: **Zero Position** (현재 위치를 관절 0점으로 설정)
  * `0xFB`: **Clear Faults** (`DRV8323` 및 안전 감독기 폴트 해제)
* **명령 패킷 (8 B)**: `p_des` (`16b`, `±12.5 rad`), `v_des` (`12b`, `±45 rad/s`), `kp` (`12b`, `0..500`), `kd` (`12b`, `0..5`), `t_ff` (`12b`, `±18 Nm`).
* **응답 패킷 (8 B)**:
  * `Byte 0`: `[7:4]` `fault_nibble`, `[3:0]` `node_id`
  * `Byte 1..5`: `pos` (`16b`), `vel` (`12b`), `torque` (`12b`)
  * `Byte 6..7` *(Noah 확장 헬스 텔레메트리)*: `Byte 6 = VBUS (0.2 V/LSB)`, `Byte 7 = NTC 온도 (1 °C/LSB)`
* **워치독 & 열 보호**: `ARMED_MIT` 상태에서 `200 ms` 이상 CAN 명령이 끊기면 `200 ms`간 `PASSIVE_DAMP`(`Kd = 0.35`) 후 자동 `DISARMED` 됩니다. MOSFET 온도 `75~90 °C` 구간에서는 전류 한도를 선형 디레이팅하고 `90 °C` 이상 시 트립합니다.

---

## 4. 5단계 하드웨어 브링업 절차 (`PlatformIO` 환경별)

실물 보드(`Board1`) 수령 후 반드시 아래 순서대로 1단계씩 검증하세요.

| 단계 | `PlatformIO` 환경 | 전원 조건 | 합격 기준 (Pass Criteria) |
| :---: | :--- | :--- | :--- |
| **Stage 1** | `stage1_board_check` | **1-A: USB-C 단독** → **1-B: `24V` PSU (`0.3~0.5 A` 리밋)** | 1-A: `MT6701` CRC `OK` 및 자석 세기 `NORM`, `NTC` 상온(`~25°C`), `VBUS ≈ 0V` / 1-B(`24V` + 전해캡): `VBUS ≈ 24.0 V`, `drv on` 후 `DRV8323 R6 = 0x243` 리드백, `nFAULT=1` |
| **Stage 2** | `stage2_openloop` | `24 V` PSU (`0.5 A` 리밋) | `1.5 V` 오픈루프 회전 시 `MT6701` 각도 변화 및 `ratio ≈ 1.0` (`pole_pairs = 7`) 확인 |
| **Stage 3** | `stage3_current_sense` | `24 V` PSU (`1.0 A` 리밋) | `CSA_CAL` 및 `LowsideCurrentSense` 초기화 성공, 무부하 `Ia/Ib/Ic` 오프셋 `≈ 0 A`, `save`로 NVS 저장 |
| **Stage 4** | `stage4_torque_foc` | `24 V` PSU (`2~3 A` 리밋) | `free` 명령 시 손으로 부드러운 백드라이브, `spring 5 0.2 0` 시 탄성 복원력 및 부호 일치 확인 |
| **Stage 5** | `stage5_can_test` | USB-C (+ `CANable 2.0`) | `selftest` (`TWAI_MODE_NO_ACK`) 자가 수신 카운트 증가 확인 → `normal` 모드에서 `1 Mbps` PC 패킷 송수신 확인 |
| **Prod** | `noah_esp32s3` | `24 V` PSU + `CANable 2.0` | `python software/leg_controller/bench_cli.py --interface slcan --channel COMx --mode sine` 추종 |

---

## 5. 오프라인 검증 명령 (보드 수령 전 로컬 검증)

```powershell
# 1. 단계별 C++17 자가 채점 (0=핀맵, 1~5=1C-1~1C-5, all=전체)
.\firmware\actuator_esp32s3\grade.ps1 0
.\firmware\actuator_esp32s3\grade.ps1 1

# 2. ESP32-S3 펌웨어 크로스 컴파일
.\firmware\actuator_esp32s3\grade.ps1 pio

# 3. PC 측 MIT-CAN 코덱·가상 액추에이터 테스트 (1C-6 구현 후)
python -m pytest software/leg_controller/tests -v
python software/leg_controller/bench_cli.py --interface virtual --mode sine --duration 1.0
```

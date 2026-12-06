# 레고 설명서 1C: ESP32-S3 FOC 액추에이터 펌웨어 자력 구현 가이드

목표: **1A PCB 설계 때처럼** 플랫폼 설정·핀맵·ESP32-S3 하드웨어 래퍼와 자동 채점기(`grade.ps1`)는 제공받고, 핵심 펌웨어 로직 6단계를 **C++ 기초 문법부터 하나씩 배우며** 직접 채워 넣습니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) · 전장/CAN 계약: [../../../contracts/icd_electrical_can.md](../../../contracts/icd_electrical_can.md) · 통합 허브: [../../../docs/GUIDES_INDEX.md](../../../docs/GUIDES_INDEX.md)

---

## 1. 매 단계 진행 루틴 (4단계)

1. **0단계 (파일 열기)**: 각 설명서 맨 위 링크를 클릭해 수정할 파일과 줄 번호를 엽니다.
2. **1단계 (새 문법 익히기)**: 이번 단계에서 새로 쓰는 C++/Python 문법 4~5가지만 훑어봅니다.
3. **2단계 (`___` 빈칸 채우기)**: 쉬운 함수부터 순서대로 `___` 빈칸에 수식·비트·조건을 채웁니다.
4. **3단계 (`Ctrl + S` 저장 & 확인)**:
   * 터미널에서 `.\firmware\actuator_esp32s3\grade.ps1 X` 를 실행하거나,
   * **`Ctrl + S` 저장만 하고 채팅창에 `"1C-X 채점해줘"`** 라고 말씀해 주세요!

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 직접 채울 파일 | 이번 단계에서 익히는 핵심 기술 | 자가 채점 명령 |
| :-: | :--- | :--- | :--- | :--- |
| `0` | *(기본 제공)* | [board_pins.h](../include/board_pins.h) | `Board1 v1.0` 실물 핀맵 불변식 (`3/3 PASS` 상태) | `.\firmware\actuator_esp32s3\grade.ps1 0` |
| **1C-1** | [GUIDE_1C1_ANALOG_SENSORS.md](GUIDE_1C1_ANALOG_SENSORS.md) | [analog_sensors.h](../include/core/analog_sensors.h) | `float` 실수 수식, `if`/`\|\|`, `std::log`, `NaN` 방어 | `.\firmware\actuator_esp32s3\grade.ps1 1` |
| **1C-2** | [GUIDE_1C2_SPI_PROTOCOLS.md](GUIDE_1C2_SPI_PROTOCOLS.md) | [drv8323_regs.h](../include/core/drv8323_regs.h) · [crc6_mt6701.h](../include/core/crc6_mt6701.h) | 2진수/16진수, 비트 연산(`<< >> & \| ^`), 룩업 테이블 | `.\firmware\actuator_esp32s3\grade.ps1 2` |
| **1C-3** | [GUIDE_1C3_MIT_CAN.md](GUIDE_1C3_MIT_CAN.md) | [mit_can_codec.h](../include/core/mit_can_codec.h) | `std::clamp`, 반올림, `for`/`switch`, 8바이트 니블 패킹 | `.\firmware\actuator_esp32s3\grade.ps1 3` |
| **1C-4** | [GUIDE_1C4_IMPEDANCE.md](GUIDE_1C4_IMPEDANCE.md) | [impedance_controller.h](../include/core/impedance_controller.h) | 구조체 메서드, QDD 감속비 물리, 임피던스·열 디레이팅 | `.\firmware\actuator_esp32s3\grade.ps1 4` |
| **1C-5** | [GUIDE_1C5_SAFETY_FSM.md](GUIDE_1C5_SAFETY_FSM.md) | [safety_supervisor.h](../include/core/safety_supervisor.h) | 클래스 상태 메모리(`_`), `enum class`, 안전 FSM & 워치독 | `.\firmware\actuator_esp32s3\grade.ps1 5` |
| **1C-6** | [GUIDE_1C6_HOST_BENCH.md](GUIDE_1C6_HOST_BENCH.md) | [mit_can.py](../../../software/leg_controller/mit_can.py) · [virtual_actuator.py](../../../software/leg_controller/virtual_actuator.py) | Python 이식 (`self.`, `bytes`), 1축 QDD 오일러 시뮬레이션 | `python -m pytest software/leg_controller/tests -v` |

---

## 3. 공용 인프라 패치 & 실물 보드 브링업 확장 가이드 *(Wave 1 완료)*

| 단계 | 가이드 | 대상 파일 / 조건 | 핵심 내용 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **1C-0** | [GUIDE_1C0_INFRA_PATCH.md](GUIDE_1C0_INFRA_PATCH.md) | [actuator_config.h](../include/actuator_config.h) · [stage0_production_app.h](../src/stages/stage0_production_app.h) | `7.0:1 / 25 A / 6.0 Nm` 상수 정렬, 인터럽트/큐 기반 TWAI 수신(`1 kHz`), USB CLI `id 1..15`, `setEnabled(true)` 시 `DRV8323` 재초기화 | `grade.ps1 all` & `grade.ps1 pio` 통과 *(스타터 키트 `include/core/*.h` 빈칸 미수정)* |
| **1C-7** | [GUIDE_1C7_HARDWARE_BRINGUP.md](GUIDE_1C7_HARDWARE_BRINGUP.md) | `stage1_board_check` ~ `stage5_can_test` + `noah_esp32s3` | 실물 `Board1 v1.0` 수령 후 전류제한 PSU(`0.5 A → 3 A`) 5단계 안전 브링업 및 부하 열시험 | `DRV8323 R6=0x243` 리드백, `1 kHz` CAN 손실 `< 0.05%`, `10 A` 5분 MOSFET `< 75 °C` |

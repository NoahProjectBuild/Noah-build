# Electrical & CAN Bus Interface Control Document (`icd_electrical_can.md`)

본 문서는 `Board1 v1.0`(액추에이터 드라이버), `Track 3-HW`(`5-Branch` 안전 배전/E-Stop 보드), `Track 1C`(펌웨어), `Track 2B/3C-SW`(호스트 CAN 드라이버), `Track 6`(상판 확장 모듈) 간의 **전원·안전·CAN 통신 경계 계약**입니다.

---

## 1. 불변 하드웨어 인터페이스 (`Board1 v1.0` & `XT30APB(2+2)`)

* **`Board1 v1.0` 실물 핀맵 불변식**: [AGENTS.md](../AGENTS.md) §4 및 [docs/HARDWARE_1A_ACTUATOR_PCB.md](../docs/HARDWARE_1A_ACTUATOR_PCB.md) §3 (`ENC_CS = GPIO21`, `STAT_LED = GPIO14`, `DRV8323RS` Register `0x06` `VREF_DIV = 1` [`0x0243`])을 절대 변경하지 않습니다.
* **`CN1, CN2` 및 상판 `AUX_XT30` 공통 커넥터 핀배열 (`XT30APB(2+2)`)**:
  * `Pad 1` (소신호): **`CAN_H`**
  * `Pad 2` (소신호): **`CAN_L`**
  * `Pad 3` (대전류 중앙 `-`): **`GND`**
  * `Pad 4` (대전류 외곽 평면 `+`): **`24V VM`** (`6S LiPo/Li-Ion`: `21.0 V ~ 25.2 V`, 절대 상한 `< 30.5 V`)

---

## 2. `Track 3-HW` — 6S 안전 배전 · 회생 브레이크 · 듀얼 5V 규격 (`pdb_estop_3`)

1. **입력 및 과전류 보호**:
   * `XT60` 메인 배터리 입력 → **안티스파크 프리차지 메인 스위치** + **`45 A Slow-Blow` 메인 퓨즈** (4다리 동시 점프 피크 `~40.6 A` 수용).
2. **물리 E-Stop & 능동 회생제동 클램프 (필수 안전 회로)**:
   * 물리 E-Stop 스위치는 **5개 모터 출력 브랜치(`FL, FR, RL, RR, AUX`)의 `24V VM`만 즉시 차단**하고, 듀얼 `5V` 로직/연산 레일은 유지해 로그 보존 및 원격 진단을 보장합니다.
   * **회생 과전압 클램프(`Active Brake Chopper`)**: E-Stop 개방 직후 관성/낙하 중인 모터가 고립된 버스 커패시턴스를 `> 35 V`로 충전해 소자를 파괴하는 현상을 막기 위해, E-Stop 후단 모터 버스에 **`VBUS > 28.5 V` 시 파워 저항으로 에너지를 방전하는 브레이크 초퍼 회로**를 내장하여 피크 전압을 **`< 30.5 V`** 로 제한합니다.
3. **듀얼 5V 동기식 벅 & 외부 전원형 USB 3.0 허브**:
   * **Rail A (`5.1 V / 5.0 A`)**: `Raspberry Pi 5` 본체 단독 공급.
   * **Rail B (`5.0 V / 3.0 A`)**: 전원 인가형 USB 3.0 허브(`OAK-D Lite`/`D435i`, 멀티채널 CAN 인터페이스, 냉각팬, 상판 `AUX_USB ≤ 500 mA`) 전용 공급 (RPi 5 온보드 USB `1.6 A` 한계 보호).
4. **5-Branch 출력 & 분산 전해캡**:
   * `FL, FR, RL, RR` 4개 다리 브랜치 + 상판 `AUX` 브랜치(독립 **`15 A` 퓨즈** 장착).
   * 각 PDB 브랜치 출력단 및 **각 다리 데이지체인 하니스 측**에 `100~220 µF (35~50 V Low-ESR)` 전해캡을 분산 배치합니다.

---

## 3. `4+1` 채널 CAN 버스 토폴로지 & `Noah-ModPort` 전장 규칙

### 3.1 호스트 물리 인터페이스 및 타이밍
* **권장 호스트 어댑터**: `USB Full-Speed(1 ms SOF)` 허브 지터를 피하기 위해 **RPi 5 SPI/PCIe 멀티채널 CAN HAT(`MCP2518FD` Classical CAN `1 Mbps` 모드) 또는 USB 2.0 High-Speed 멀티채널 CAN 인터페이스**를 사용합니다.
* **버스 점유율**: `1 Mbps`에서 8바이트 명령+응답 1축 유선 시간은 `0.228~0.276 ms`(3축 합계 `0.684~0.828 ms`)이므로 호스트 드라이버는 3개 TX 프레임을 연속 파이프라인 전송한 뒤 RX를 수거합니다.

### 3.2 채널별 ID 매핑 및 종단 저항 (`120 Ω`)
* 호스트 측 모든 채널(`can0~can4`)에 `120 Ω` 종단 ON.
* 다리 채널(`can0~can3`)은 말단 무릎 보드(`0x03, 0x06, 0x09, 0x0C`)만 `R17 (0 Ω)`을 유지하고 `Hip_AA`·`Hip_FE` 보드의 `R17`은 제거합니다.
* **`can4` (`AUX_XT30` 상판 확장 채널) 보호 규칙**:
  1. `AUX_XT30` 소켓 인접부에 CAN 전용 양방향 TVS(**`PESD1CAN`** 등)를 배치해 탈부착 정전기로부터 트랜시버를 보호합니다.
  2. 상판 모듈 미장착(`payload:=none`) 시 `can4` 오픈 스터브 및 `BUS_OFF`를 막기 위해 **상판 소켓에 `120 Ω` 더미 종단 보호캡을 꽂아 두거나 PDB 내 종단 스위치**를 켭니다.
  3. **Cold-Swap 원칙**: 상판 `AUX_XT30` 연결·분리는 반드시 E-Stop 활성(모터 `VM` 차단) 또는 메인 전원 OFF 상태에서 수행합니다.
* **`AUX_USB` 전력 분리 규칙**:
  * 상판 차폐 `AUX_USB` 포트는 **`5 V (≤ 500 mA)` 통신 및 저전력 손목 카메라 전용**입니다.
  * `STS3215 (7.4 V)` 또는 `Dynamixel (12 V)` 등 손목/그리퍼 서보 전력은 절대 `AUX_USB`에서 끌어 쓰지 않고, **모듈 내부에서 `AUX_XT30 (24 V VM)`을 스텝다운(`24V → 7.4V / 12V`)** 해 공급합니다.

---

## 4. MIT 8-Byte CAN 프로토콜 & Phase 1C 선행 패치(`1C-0`) 계약

* 프레임 비트 레이아웃, 특수 프레임(`0xFC` Arm, `0xFD` Disarm, `0xFE` Zero, `0xFB` Clear Faults), 응답 헬스 바이트(`Byte 6 = VBUS 0.2V/LSB`, `Byte 7 = NTC 1°C/LSB`)는 [docs/FIRMWARE_1C_ACTUATOR.md](../docs/FIRMWARE_1C_ACTUATOR.md) 규격을 그대로 유지합니다.
* **`Knee_FE` 단위 주의**: 액추에이터 보드(`0x03, 0x06, 0x09, 0x0C`) 내부 펌웨어는 액추에이터 출력축(`7.0:1`) 기준으로 동작하므로, **호스트(`noah_hardware`) ↔ 펌웨어 간 벨트비(`1.5:1`) 변환 책임을 `noah_hardware` 호스트 측으로 단일화**(보드 NVS는 12축 모두 `7.0:1` 통일)해 예비 액추에이터의 완벽한 상호 호환성(Swap-in)을 보장합니다.
  * **호스트 → 보드 (`write` 명령 변환, $q_{\text{act}} = 1.5\,q_{\text{knee}}$)**: `pos * 1.5`, `vel * 1.5`, `tau_ff / 1.5`, `kp / 2.25`, `kd / 2.25`
  * **보드 → 호스트 (`read` 상태 변환, $10.5:1$ 조인트 공간)**: `pos / 1.5`, `vel / 1.5`, `tau * 1.5`
* **Phase 1C-0 공용 코드 패치 필수 항목** (`main` 공용 파일만 해당, `include/core/*.h` 빈칸 미수정):
  1. `include/actuator_config.h`: `kDefaultGearRatio = 7.0f`, `kDefaultCurrentLimitA = 25.0f`, `kDefaultTorqueLimitNm = 6.0f`.
  2. `src/stages/stage0_production_app.h`: `vTaskDelay(1)` 폴링 제거 → 인터럽트/큐 블로킹 TWAI 수신(`1 kHz` 저지터 응답), USB CLI `id <1..15>` 확장, `tel.max_phase_abs_a` 갱신 연결, `setEnabled(true)` 시 `DRV8323` SPI 레지스터 재초기화.

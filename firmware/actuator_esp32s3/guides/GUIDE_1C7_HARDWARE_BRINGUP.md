# 레고 설명서 1C-7: 실물 `Board1 v1.0` 5단계 안전 브링업 · 부하 열시험

목표: `Board1 v1.0` 실물 보드를 수령한 뒤, 전류 제한 PSU(`0.5 A → 3 A`)를 단계별로 올리며 **Stage 1 → 5 → 프로덕션(`noah_esp32s3`)** 순서로 안전하게 브링업하고 정량 DoD를 측정합니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) · 전장/CAN 계약: [../../../contracts/icd_electrical_can.md](../../../contracts/icd_electrical_can.md) · 트랙 목차: [README.md](README.md)
> **주의**: 이 가이드는 **실물 하드웨어가 필요한 유일한 1C 단계**입니다. software-only 검증은 [GUIDE_1C6_HOST_BENCH.md](GUIDE_1C6_HOST_BENCH.md)에서 완료해야 합니다.

---

## 0단계: 준비물 · 불변식 확인

1. 👉 **하드웨어**: `Board1 v1.0` assembled PCB, `5010 360KV` 모터 + `7.0:1` QDD 조립체, `MT6701` 자석(에어갭 `0.8 ± 0.3 mm`), 전류 제한 PSU(`24 V`), `CANable 2.0` 등 호스트 CAN, 적외선 열카메라/열전대
2. 👉 **펌웨어**: `1C-1 ~ 1C-5` 코어 빈칸 완성 + `grade.ps1 all` PASS 상태 ([README.md](README.md))
3. **건드리지 않을 영역 (불변식)**:
   * 핀맵: `ENC_CS=21`, `STAT_LED=14`, `ADC1 = SOA/SOB/SOC = 1/2/4`, `CAN 17/18` ([board_pins.h](../include/board_pins.h))
   * `XT30APB(2+2)` 패드: `1=CAN_H, 2=CAN_L, 3=GND, 4=VM` — 역결선 시 트랜시버 소손
   * PSU는 반드시 **전류 제한(CC) 모드** — 브링업 내내 제한값을 단계별로만 상향

---

## 1단계: 브링업 전 핵심 안전 원리 4가지

1. **전류 제한 사다리**: `0.5 A`(단순 전원 인가) → `1.5 A`(Stage 2 오픈루프 구동) → `3 A`(스테이지 3~4) 순으로만 올립니다. `VBUS < 6 V` USB 단독 전원 상태에서는 펌웨어가 아밍을 차단하므로, 초기 검증은 USB-C만으로 충분합니다.
2. **회생 에너지 경로**: 모터 제동 시 `VM`으로 역전류가 흐릅니다. 각 보드 전원선에 `100~220 µF / 35~50 V` Low-ESR 분산 전해캡을 **병렬로 필수 장착**하고, PSU 출력은 반드시 켜 둔 상태(활성 sink 불가)로 시험합니다.
3. **열 디레이팅 구간**: MOSFET 온도가 `75 °C`를 넘으면 출력 허용치를 서서히 낮추고, `90 °C`에서 OTP trip([GUIDE_1C5](GUIDE_1C5_SAFETY_FSM.md) 구현체)입니다. 열시험 중 `75 °C` 도달 시 즉시 중단합니다.
4. **워치독 불변식**: 아밍 후 `200 ms` 내 CAN 커맨드가 끊기면 `kPassiveDamp` → `kDisarmed` 전이여야 합니다. 브링업 DoD의 한 항목이며 임의 변경 금지입니다.

---

## 2단계: 순서대로 직접 따라 해보기 (5단계 브링업)

> 각 단계 빌드: `python -m platformio run -d firmware/actuator_esp32s3 -e <env>` 후 `esptool flash` 또는 PIO 업로드. 시리얼 모니터 `115200`.

### ① Stage 1 — 무부하 하드웨어 체크 (`stage1_board_check`)

* **1-A (`USB-C` 단독 전원, `24V VM` 미인가)**: `+5V/+3.3V` 단락 없음 확인 후 부팅. `MT6701` CRC-6 오류 카운트 `0`, 자석 세기 `NORM`, `NTC ≈ 25 °C`, `VBUS ≈ 0 V`를 확인합니다. *(주의: `DRV8323RS`는 `VM` 전원으로 동작하므로 `USB-C` 단독 상태에서는 `regs` 리드백이 되지 않습니다.)*
* **1-B (`24V` 전류제한 PSU `0.3~0.5 A` + `100~220 µF` 전해캡 인가)**: 6-PWM 핀이 LOW로 고정된 상태에서 `VBUS ≈ 24.0 V`를 확인한 뒤 CLI `drv on` → `regs`로 `DRV8323` 레지스터를 리드백합니다.
* **합격 기준**: `DRV8323 R6 = 0x243` 리드백 (`VREF_DIV=1`, CSA `10 V/V`), `MT6701` CRC-6 오류 카운트 `0`, `nFAULT=1` (비활성).
* 실패 시: `R6`가 다르면 SPI 배선(`MOSI=38, MISO=39, SCLK=40, CS=41`)과 `EN=42`·`VM` 인가 여부를 확인합니다.

### ② Stage 2 — 오픈루프 회전 시험 (`stage2_openloop`)

* VM 인가(`24 V`, PSU 제한 **`1.5 A`**), 모터 무부하. CLI로 저전압 오픈루프 구동.
* **합격 기준**: 6상 PWM 정상, 소음·진동 동등, 전류 제한에 걸리지 않음.
* 실패 시: 상 순서 오류(모터가 진동만 함) → 임의의 두 상 배선(예: `SHA↔SHB`)을 맞바꿔(swap) 재시험.

### ③ Stage 3 — 전류센스 영점 · FOC 정렬 (`stage3_current_sense`)

* PSU 제한 **`3 A`**. `LowsideCurrentSense` 3상 오프셋 캘리브레이션 + 전기각(일렉트릭 각도) 정렬.
* **합격 기준**: 3상 오프셋이 `±0.05 A` 이내, 정렬 후 역기전력 파형 3상 대칭.

### ④ Stage 4 — 토크 FOC · 백드라이브 벤치 (`stage4_torque_foc`)

* 손으로 출력축을 돌려 백드라이브(QDD 특성) 확인, 저토크 속도 루프 시험.
* **합격 기준**: 토크 지시 vs 실측 경향 일치, 백드라이브 시 걸림 없음(`≤ 0.25 Nm` 기구 DoD와 상호 검증).

### ⑤ Stage 5 → 프로덕션 — CAN · `1 kHz` · 열시험 (`stage5_can_test` → `noah_esp32s3`)

* `stage5`: `selftest`(NO_ACK) → `normal` → 호스트 CAN 스니퍼 왕복.
* `noah_esp32s3` 프로덕션: `0xFC` 아밍 → 호스트에서 `1 kHz` MIT 스트림 전송 → 부하 열시험.
* **합격 기준 (Phase 1C DoD)**:
  * `1 kHz` MIT-CAN 손실 **`< 0.05%`** (10분 스트림, 유실 `< 30` 프레임)
  * 오픈벤치 연속 **`10 A` 5분** 구동 시 MOSFET **`< 75 °C`**
  * 아밍 후 커맨드 차단 → **`200 ms` 내** 워치독 차단 동작

---

## 3단계: 자가 검증 (DoD)

| 측정 항목 | 방법 | 합격 기준 |
| :--- | :--- | :--- |
| DRV8323 레지스터 | Stage 1 CLI `regs` | `R6 = 0x243` |
| CAN 손실률 | 호스트 스니퍼 로그 | `< 0.05%` @ `1 kHz`, 10분 |
| MOSFET 온도 | 열카메라/열전대 | 연속 `10 A` 5분 `< 75 °C` |
| 워치독 | `ARMED_MIT (0xFC)` 상태에서 `1 kHz` CAN 송신 중단 | `200 ms` 시점 `kPassiveDamp` → 추가 `200 ms` 후 `kDisarmed` 자동 전환 |
| 엔코더 | CLI `enc` | CRC 오류 0, 에어갭 `0.8 ± 0.3 mm` |

측정 결과를 PR/이슈에 표로 기록해 [ROADMAP.md](../../../docs/ROADMAP.md)의 Phase 1C 게이트 판정에 기여하세요.

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 전원 인가 즉시 PSU 제한 걸림 | 상 단락/게이트 드라이브 고장 | 즉시 전원 차단, Stage 1 `regs`부터 재진행 |
> | `MT6701` CRC 오류 다수 | 자석 에어갭 이탈/축방향 착자 | 에어갭 `0.8 ± 0.3 mm` 재조정, 직경착자 확인 |
> | 열시험 중 `OTP` trip | 디레이팅 미적용 고부하 | `75 °C`에서 시험 중단, 쿨다운 후 전류 재조정 |
> | CAN 전체 버스 마비 | 종단저항 누락/이중 | 버스 양 끝 `120 Ω`만 유지 ([icd_electrical_can.md](../../../contracts/icd_electrical_can.md)) |
> | 브링업 중 보드 소손 | PSU 전류 제한 없이 VM 인가 | **절대 금지** — 항상 CC 모드, 단계별 제한 상향만 |

* **고출력 단계 무단 진입 금지**: Stage 4 완료(백드라이브·토크 검증) 전에 본체 통합(Phase 3) 부하를 걸지 마세요. ([../../../AGENTS.md](../../../AGENTS.md) §3, [../../../SECURITY.md](../../../SECURITY.md))
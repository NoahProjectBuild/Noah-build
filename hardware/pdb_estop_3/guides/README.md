# 레고 설명서 3A (`Track 3-HW`): 6S `5-Branch` 안전 배전 · 회생 브레이크 초퍼 · 듀얼 5V 설계 가이드

목표: `6S` 배터리(`XT60`)로부터 **4개 다리 + 상판 `AUX_XT30` (`5-Branch`)** 에 전력을 안전하게 분배하고, 물리 E-Stop 차단 시 발생하는 **모터 회생 과전압(`> 28.5 V`)을 파워 저항으로 즉시 클램핑(`VBUS < 30.5 V`)** 하며 `RPi 5`와 USB 전장용 듀얼 `5V` 레일을 유지하는 `pdb_estop_3` 보드를 설계·검증합니다.

> 상위 경계 계약: [../../../contracts/icd_electrical_can.md](../../../contracts/icd_electrical_can.md) (`§2~3`) · 안전 정책: [../../../SECURITY.md](../../../SECURITY.md) · 트랙 개요: [../README.md](../README.md) · 통합 허브: [../../../docs/GUIDES_INDEX.md](../../../docs/GUIDES_INDEX.md)
> Tier 1 상세 레퍼런스: [../../../docs/HARDWARE_3_SAFETY_PDB.md](../../../docs/HARDWARE_3_SAFETY_PDB.md) *(완료)*

---

## 1. 매 단계 진행 루틴

1. **0단계 (전력/안전 사양 확인)**: [../../../contracts/icd_electrical_can.md](../../../contracts/icd_electrical_can.md) `§2`의 `45 A` 메인 퓨즈, 듀얼 `5V`, `> 28.5 V` 회생 클램프 규격을 확인합니다.
2. **1단계 (회로 블록별 조립)**: 입력/프리차지(`3A-1`) → E-Stop & 회생 브레이크 초퍼(`3A-2`) → 듀얼 `5V` 벅(`3A-3`) → `5-Branch` 출력/`ModPort` ESD/종단(`3A-4`) 순으로 EasyEDA Pro에서 설계합니다.
3. **2단계 (DRC & Gerber 패키지)**: 라이브 DRC `0건` 및 발열/피크전류 구리 패턴 폭 검증을 통과합니다.
4. **3단계 (단독 벤치 검증)**: 본체 결합 전 `24 V` 전류제한 PSU + 전자부하 + 커패시터 회생 펄스 주입 지그로 클램프 및 강하율을 계측합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 산출물 (`hardware/pdb_estop_3/`) | 이번 단계에서 익히는 핵심 회로 / 수식 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **3A-1** | [GUIDE_3A1_INPUT_PRECHARGE_FUSE.md](GUIDE_3A1_INPUT_PRECHARGE_FUSE.md) | 입력 보호 블록 (`XT60` + 스위치) | 안티스파크 프리차지 저항(돌입전류 억제), **`45 A Slow-Blow` 메인 퓨즈** (4다리 동시 점프 피크 `~40.6 A` 수용), 역극성/TVS 보호 | `6S` 착탈 시 스파크 억제, 연속 `45 A` 열 여유 확인 |
| **3A-2** | [GUIDE_3A2_ESTOP_BRAKE_CHOPPER.md](GUIDE_3A2_ESTOP_BRAKE_CHOPPER.md) | E-Stop 하이사이드 스위치 + 초퍼 | 물리 E-Stop 스위치(`5-Branch 24V VM`만 차단, 듀얼 `5V` 유지), 비교기(`> 28.5 V` 턴온, 히스테리시스) + 전력 MOSFET + 덤프 파워 저항 회생 클램프 | E-Stop 개방 직후 회생 에너지 주입 시 **`VBUS < 30.5 V`** 클램핑 보장 |
| **3A-3** | [GUIDE_3A3_DUAL_5V_BUCK.md](GUIDE_3A3_DUAL_5V_BUCK.md) | 듀얼 동기식 벅 (`5.1V/5A + 5.0V/3A`) | **Rail A (`5.1 V / 5.0 A`)** `RPi 5` 전용, **Rail B (`5.0 V / 3.0 A`)** 전원 인가형 USB 3.0 허브·`OAK-D`·CAN·팬·`AUX_USB` 전용 분리 | 동시 만부하 시 전압 강하 **`< 2%`**, E-Stop 작동 중 `5V` 무중단 유지 |
| **3A-4** | [GUIDE_3A4_BRANCHES_MODPORT_AND_TEST.md](GUIDE_3A4_BRANCHES_MODPORT_AND_TEST.md) | `5-Branch` 출력 · `can4` ESD · 테스트 | `FL/FR/RL/RR` + **`AUX 15 A` 퓨즈**, `XT30(2+2)` 분산 `100~220 µF` 전해캡, `can4` **`PESD1CAN`** ESD & `120 Ω` 종단 스위치, DRC 및 벤치 시험 | EasyEDA 라이브 DRC `0건`, 5개 브랜치·초퍼·5V 단독 벤치 PASS |

---

## 3. 절대 불변 안전 수칙

> [!CAUTION]
> * 물리 E-Stop 스위치는 **모터 `24V VM`만 즉시 차단**하고 `RPi 5`의 `5.1 V` 전원은 끊지 않아야 낙하 중 블랙박스 로그와 텔레메트리가 보존됩니다.
> * **회생 브레이크 초퍼(`> 28.5 V`)가 동작하지 않는 상태**에서는 절대 다리/로봇 낙하 및 고부하 주행 테스트를 수행하지 않습니다 (`DRV8323`/`SMBJ33A` 과전압 소손 방지).

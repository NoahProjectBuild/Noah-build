# 레고 설명서 1A: Ø54 mm 4층 FOC 드라이버 PCB (`Board1 v1.0`) 자력 설계 가이드

목표: `5010 360KV` 액추에이터 후면에 직결되는 **`Ø54.0 mm` 4층 FOC 드라이버 PCB (`Board1 v1.0`)** 의 회로도 설계·배치·4층 배선·DRC 검증·JLCPCB 발주 패키징까지 단계별로 따라 완성합니다.

> 상위 레퍼런스: [../../docs/HARDWARE_1A_ACTUATOR_PCB.md](../../docs/HARDWARE_1A_ACTUATOR_PCB.md) · AI 자동화: [../../docs/EASYEDA_AI_AUTOMATION.md](../../docs/EASYEDA_AI_AUTOMATION.md) · 경계 계약: [../../contracts/icd_electrical_can.md](../../contracts/icd_electrical_can.md) · 통합 허브: [../../docs/GUIDES_INDEX.md](../../docs/GUIDES_INDEX.md)

---

## 1. 매 단계 진행 루틴

1. **0단계 (기준 확인)**: [PINMAP_DRAFT.md](PINMAP_DRAFT.md)와 [OPTIMAL_TOPOLOGY.md](OPTIMAL_TOPOLOGY.md)에서 실물 핀맵과 배치 토폴로지를 확인합니다.
2. **1단계 (부품 상자 확인)**: 각 가이드의 LCSC 부품 번호·분압/게인 계산식을 확인합니다.
3. **2단계 (EasyEDA Pro 실습)**: 회로도(`1A-1 ~ 1A-4`) → PCB 배치(`1A-5 Step A`) → 4층 배선 및 DRC(`1A-5 Step B`) 순서로 작업합니다.
4. **3단계 (검수 & 발주)**: 라이브 DRC `0건`, LCSC 누락 `0건`을 확인한 뒤 [../jlcpcb/ORDER_GUIDE_JLCPCB.md](../jlcpcb/ORDER_GUIDE_JLCPCB.md) 절차로 Gerber/BOM/CPL을 검증합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 산출물 | 이번 단계에서 익히는 핵심 기술 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **1A-1** | [GUIDE_1A1_POWER.md](GUIDE_1A1_POWER.md) | 회로도 전원 블록 | `XT30(2+2)` 데이지체인(`CAN_H/CAN_L/GND/VM`), `SMBJ33A` TVS, `VBUS` `100k/10k` 분압, `DRV8323` 내장 `5.05V` 벅 + `AP2112K-3.3` LDO | `VBUS_SENSE` `24V→2.18V`, `+5.05V` / `+3.3V` 레일 연결 확인 |
| **1A-2** | [GUIDE_1A2_POWER_STAGE.md](GUIDE_1A2_POWER_STAGE.md) | 3상 게이트 드라이버 & 브리지 | `DRV8323RSRGZR` + `AON6262E ×6` 3상 브리지, `5 mΩ ×3` 로우사이드 션트, `DVDD` 독립 `1 µF` 격리, `VREF_DIV` 양방향 센싱 | `DVDD` `+3V3` 비연결 확인, 션트/CSA 매핑 검증 |
| **1A-3** | [GUIDE_1A3_MCU_USB.md](GUIDE_1A3_MCU_USB.md) | `ESP32-S3` MCU · `USB-C` · `NTC` | `ESP32-S3-WROOM-1-N8`, `USB-C` `CC1/CC2 5.1kΩ` + `SS36` OR-ing, `BOOT=0`, `NTC 10k B3380`, `STAT_LED=GPIO14` | 실물 핀맵(`ADC1=1,2,4,5,6`, `6-PWM=7,8,9,10,11,15`) 일치 |
| **1A-4** | [GUIDE_1A4_ENCODER_CAN.md](GUIDE_1A4_ENCODER_CAN.md) | `MT6701` 엔코더 & `CAN` | `MT6701CT-ACD-R` (`SPI2`, `ENC_CS=GPIO21`, Bottom 실장), `SN65HVD230DR` (`17/18`), `R17 (0 Ω)` + `120 Ω` 선택 종단 | 엔코더 중심 `(0, 0)` 배치, `R17` 말단 보드만 실장 규칙 반영 |
| **1A-5A** | [GUIDE_1A5_PCB_LAYOUT.md](GUIDE_1A5_PCB_LAYOUT.md) | `Board1` 배치 & 외곽 DXF | `Ø54.0 mm` 원형 4층 외곽([noah_board_outline_54mm.dxf](noah_board_outline_54mm.dxf)), 실크 가이드([noah_guide_silkscreen.dxf](noah_guide_silkscreen.dxf)), Bottom `U4`/`C24` | `63개` 부품(`Top 61 / Bottom 2`) 외곽 내 무간섭 배치 |
| **1A-5B** | [GUIDE_1A5_STEP_B_ROUTING.md](GUIDE_1A5_STEP_B_ROUTING.md) | 4층 배선 & DRC 0건 | `Top / Inner1(GND) / Inner2(Power) / Bottom` 스택업, 대전류 3상·션트 패턴, `278` 비아 & 라이브 DRC | 라이브 DRC 에러 `0건`, `checkDetailed totalCount = 0` |
| **1A-6** | [../jlcpcb/ORDER_GUIDE_JLCPCB.md](../jlcpcb/ORDER_GUIDE_JLCPCB.md) | Gerber / BOM / CPL | JLCPCB PCBA 발주(`4층 JLC04161H-7628`), LCSC 누락 점검, 수령 후 `USB-C` 단독 초기 전원 인가 | LCSC 누락 `0건`, `5V/3.3V` 단락 없음 및 펌웨어 Stage 1 진입 |

---

## 3. 보조 설계 도구 & 불변 안전 수칙

* **Direct Bridge / MCP 자동화**: [direct-bridge/README_DIRECT_BRIDGE.md](direct-bridge/README_DIRECT_BRIDGE.md) 참고
* **불변 핀맵 & `XT30(2+2)`**: `ENC_CS=GPIO21`, `STAT_LED=GPIO14`, `CN1/CN2`: `Pad 1=CAN_H, Pad 2=CAN_L, Pad 3=GND, Pad 4=24V VM`.
* **양방향 전류 센싱 불변식**: `DRV8323RS` Register `0x06` Bit 9 (`VREF_DIV = 1`) 유지로 `1.65 V` 중점 보장.

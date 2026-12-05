# Stage 1A 하드웨어 설계 및 검증 레퍼런스 (`Noah QDD FOC v1.0`)

이 문서는 **Noah 4족보행 로봇** 1단계 액추에이터용 Ø54 mm 4층 FOC BLDC 드라이버 PCB(`Board1 v1.0`)의 최종 확정 사양, 실물 보드 기준 핀맵(펌웨어 개발 기준), 4층 스택업·배치·라우팅 구조, 발주 전 전기 감사 및 트러블슈팅 이력, 그리고 JLCPCB 제조 산출물을 정리한 기술 레퍼런스입니다.

---

## 1. 보드 개요 및 확정 제원

| 항목 | 확정 사양 |
| :--- | :--- |
| **EasyEDA Pro 프로젝트** | `Noah` (`projectId`: `4ce6ab23e2a14a8593717abf3dcc4836`) |
| **회로도 / PCB** | 회로도 `P1` (`859ac3884fec4729`) / 4층 PCB `Board1` (`566d7f54664f08bb`) |
| **보드 외형 / 두께** | 원형 **Ø54.0 mm** ($R = 27.0\text{ mm}$, `1063.0 mil`), **4층 `1.6 mm`** (`JLC04161H-7628`) |
| **구리 두께** | 외층(`Top / Bottom`) `1 oz`, 내층(`Inner1 / Inner2`) `0.5 oz` |
| **구동 대상 / 전원** | `5010 360KV` 아웃러너 BLDC, **6S LiPo / 24V DC** (최대 입력 `30V`, TVS 클램프 `33V`) |
| **부품 구성** | 총 **63개** (`27종`: JLCPCB `Basic 40개` + `Extended 23개`, LCSC 코드 누락 **0건**) |
| **실장 분포** | **Top(앞면) 61개** (`SMD 59` + `THT XT30 2`), **Bottom(뒷면) 2개** (`U4 MT6701` + `C24 100nF`) |
| **비아 규격** | 총 `278`개 (`Board` 배선·전원 비아 `266`개 전부 `≥ 0.305 / 0.452 mm`, `U3` 내장 써멀 비아 `12`개 `0.25 / 0.40 mm`) |
| **라이브 DRC 상태** | **에러 `0`건** (`pcb_Drc.check` `0`, `checkDetailed totalCount = 0`) |

---

## 2. 아키텍처 선정 및 전원·아날로그 설계

### 2.1 Option B 채택 근거
초기 검토한 **Option A**(`FD6288T` + `INA240 ×3` + 별도 `12V/5V` 벅)는 부품 수와 점유 면적이 커서 `Ø54 mm` 원형 기판 안에 `ESP32-S3-WROOM-1` 및 `XT30(2+2)` 2개를 함께 넣기 어려웠습니다. 이에 따라 게이트 드라이버, 3채널 전류 센싱 앰프(CSA), 내장 5V 벅 컨버터를 단일 `7×7 mm VQFN-48` 패키지에 통합한 **Option B (`DRV8323RSRGZR`)** 를 최종 채택했습니다.

### 2.2 전원 트리 및 레귤레이션

```mermaid
flowchart LR
    VIN["CN1 / CN2 (XT30 2+2)<br/>24V VM / GND"] --> TVS["D1 SMBJ33A<br/>(33V 단방향 TVS)"]
    VIN --> FET["3상 브리지 Q1~Q6<br/>(AON6262E 60V 6.2mΩ)"]
    VIN --> BUCK["U2 DRV8323RS 내장 벅<br/>SW(Pin45) + L1(22uH) + D2(SS36)"]
    BUCK -->|"+5.05V (R4 56k / R3 10k)"| OR5V["+5V 레일"]
    USBC["USBC1 VBUS (5V)<br/>CC1/CC2 각 5.1kΩ"] -->|"D3 SS36 역전류 방지"| OR5V
    OR5V --> LDO["U1 AP2112K-3.3TRG1<br/>(SOT-23-5 LDO)"]
    LDO -->|"+3.3V"| LOGIC["U3 ESP32-S3 / U4 MT6701<br/>U5 SN65HVD230 / U2 VREF"]
    U2DVDD["U2 Pin 36 DVDD"] -->|"독립 1uF (C13, +3V3 비연결)"| GND["Inner1 GND"]
```

* **내장 5V 벅 (`U2 DRV8323RS`)**: 피드백 분압 `R4 = 56 kΩ`, `R3 = 10 kΩ`, 내부 기준 $V_{\text{FB}} = 0.765\text{ V}$:
  $$V_{\text{+5V}} = 0.765 \times \left(1 + \frac{56}{10}\right) = 5.049\text{ V}$$
* **`U2` 디지털 전원(`DVDD`, Pin 36) 격리**: 데이터시트 규정대로 외부 `+3V3` 레일과 쇼트시키지 않고 전용 `1 µF` 바이패스 커패시터(`C13`)만 단독 연결했습니다.
* **USB-C VBUS OR-ing (`D3 SS36`)**: USB-C 단독 연결 시 `D3`를 통해 `+5V → U1 → +3V3`로 전원을 공급하여 24V 전원 없이 펌웨어 플래싱 및 디버깅이 가능하며, 24V 인가 중에는 `D3`가 PC USB 포트로 역류가 흐르는 것을 차단합니다.
* **다이오드 극성 검증 (`-RD` 풋프린트: `Pad 1 = Cathode`, `Pad 2 = Anode`)**:
  * `D1 (SMBJ33A)`: `K=VM`, `A=GND`
  * `D2 (SS36)`: `K=BUCK_SW`, `A=GND`
  * `D3 (SS36)`: `K=+5V`, `A=USB_VBUS ($1N194)`
  * `LED1 (KT-0603G)`: `K=GND`, `A → R13(1kΩ) → STAT_LED`

### 2.3 아날로그 센싱 계산식 (펌웨어 상수 기준)
1. **버스 전압 (`VBUS_SENSE`)**: `R1 = 100 kΩ` (`VM`), `R2 = 10 kΩ` (`GND`), `C4 = 100 nF`
   $$V_{\text{ADC}} = V_{\text{VM}} \times \frac{10}{100 + 10} = \frac{V_{\text{VM}}}{11}$$
   * `24.0 V` 입력 시 `2.182 V`, `25.2 V`(6S 완충) 시 `2.291 V`, `30.0 V` 시 `2.727 V`로 `ESP32-S3` `ADC1` 허용 범위(`≤ 3.1 V`) 내에 있습니다.
2. **3상 로우사이드 전류 센싱 (`SOA, SOB, SOC`)**:
   * 션트: `R7, R8, R9 = 5 mΩ 3W` (`PA2512FKE7T0R005E`, `C728298`), `U2 Pin 26 VREF = +3V3` → 무부하 중점 `1.65 V` (양방향).
   * 출력 전압: $V_{\text{SOx}} = 1.65\text{ V} \pm I_{\text{phase}} \cdot R_{\text{shunt}} \cdot G_{\text{CSA}}$
   * SPI 게인 `10 V/V` 설정 시 **`50 mV/A`** (선형 범위 `±33 A`), `20 V/V` 설정 시 **`100 mV/A`** (선형 범위 `±16.5 A`).
   * *펌웨어 주의*: `SNA/SNB/SNC`(`U2 Pins 12, 13, 22`)는 `U2` 측 `Inner1 GND` 플레인을 공통 참조하므로, 스위칭 $dI/dt$ 노이즈가 없는 **PWM 센터 시점에 ADC를 샘플링**하고 기동 시 `CAL` 영점 보정 + 초기 게인 `10 V/V`를 권장합니다.
3. **MOSFET 온도 (`NTC_TEMP`)**: `R14 = 10 kΩ` (`+3V3`) + `R15 = NCP18XH103F03RB` (`10 kΩ @ 25°C`, $B_{25/50}=3380\text{ K}$, `GND`) + `C23 = 100 nF`. A상(`Q1/Q2`)과 B상(`Q3/Q4`) 사이 열 경로에 배치되어 있습니다.

---

## 3. 실물 보드 확정 핀맵 (펌웨어 직결 기준)

> [!IMPORTANT]
> PCB 라우팅 과정에서 초안(`PINMAP_DRAFT.md`) 대비 `ENC_CS`와 `STAT_LED` 핀이 2개 변경되었습니다. 펌웨어(`SimpleFOC` / `PlatformIO`)는 반드시 아래 **실물 보드(`Board1`) 확정 핀맵**을 기준으로 작성해야 합니다.

### 3.1 `U3 (ESP32-S3-WROOM-1-N8, C2913198)` 연결표

| 물리 Pad | GPIO | 기능 분류 | 연결 네트 | 비고 |
| :---: | :---: | :--- | :--- | :--- |
| `1, 40, 41(EPAD)` | – | 전원/접지 | `GND` | EPAD 3×3+3 써멀 비아 연결 |
| `2` | – | 전원 | `+3V3` | `C20(10µF)`, `C21(100nF)` 디커플링 |
| `3` | `EN` | 리셋 | `EN` | `R10(10kΩ)+C22(1µF)+SW1` |
| `4` | `GPIO4` (`ADC1_CH3`) | 아날로그 | `SOC` | C상 전류 |
| `5` | `GPIO5` (`ADC1_CH4`) | 아날로그 | `VBUS_SENSE` | `1/11` 전압 분압 |
| `6` | `GPIO6` (`ADC1_CH5`) | 아날로그 | `NTC_TEMP` | MOSFET 온도 |
| `7` | `GPIO7` | 6-PWM | `INHA` | A상 하이사이드 |
| `8` | `GPIO15` | 6-PWM | `INLC` | C상 로우사이드 |
| `9` | `GPIO16` | 제어/인터럽트 | `DRV_NFAULT` | `R6(10kΩ)` 풀업, Active Low |
| `10` | `GPIO17` | CAN (TWAI) | `CAN_TX` | `U5 Pin 1 (D)` |
| `11` | `GPIO18` | CAN (TWAI) | `CAN_RX` | `U5 Pin 4 (R)` |
| `12` | `GPIO8` | 6-PWM | `INLA` | A상 로우사이드 |
| `13` | `GPIO19` | USB OTG | `USB_D-` | `USBC1 A7/B7` |
| `14` | `GPIO20` | USB OTG | `USB_D+` | `USBC1 A6/B6` |
| `17` | `GPIO9` | 6-PWM | `INHB` | B상 하이사이드 |
| `18` | `GPIO10` | 6-PWM | `INLB` | B상 로우사이드 |
| `19` | `GPIO11` | 6-PWM | `INHC` | C상 하이사이드 |
| `20` | `GPIO12` | 엔코더 SPI | `ENC_CLK` | `U4 Pin 7 (CLK)` |
| `21` | `GPIO13` | 엔코더 SPI | `ENC_MISO` | `U4 Pin 6 (DO)` |
| **`22`** | **`GPIO21`** | 엔코더 SPI | **`ENC_CS`** | `U4 Pin 8 (CSN)` *(초안 14→실물 21)* |
| **`23`** | **`GPIO14`** | 상태 LED | **`STAT_LED`** | `R13(1kΩ) → LED1` *(초안 21→실물 14)* |
| `27` | `GPIO0` | 부팅 | `BOOT` | `SW2` (GND 풀다운), 스트래핑 핀 |
| `31` | `GPIO38` | DRV SPI | `DRV_MOSI` | `U2 Pin 30 (SDI)` |
| `32` | `GPIO39` | DRV SPI | `DRV_MISO` | `U2 Pin 29 (SDO)`, `R5(10kΩ)` 풀업 |
| `33` | `GPIO40` | DRV SPI | `DRV_SCLK` | `U2 Pin 31 (SCLK)` |
| `34` | `GPIO41` | DRV SPI | `DRV_CS` | `U2 Pin 32 (nSCS)` |
| `35` | `GPIO42` | DRV 제어 | `DRV_ENABLE` | `U2 Pin 33 (ENABLE)` |
| `38` | `GPIO2` (`ADC1_CH1`) | 아날로그 | `SOB` | B상 전류 |
| `39` | `GPIO1` (`ADC1_CH0`) | 아날로그 | `SOA` | A상 전류 |

* 스트래핑 핀(`GPIO0, 3, 45, 46`) 및 Octal PSRAM/플래시 예약 핀(`GPIO26~37`)과의 충돌은 **0건**입니다.

### 3.2 `CN1, CN2 (XT30APB(2+2)-M, C53065086)` 및 주변 IC 핀맵
* **`CN1 (-24.765, 0 mm, Top)` / `CN2 (+24.765, 0 mm, Top)`** (`rot = 90°`, 양쪽 동일):
  * `Pad 1` (`Ø0.70 mm` 소신호 홀): **`CAN_H`**
  * `Pad 2` (`Ø0.70 mm` 소신호 홀): **`CAN_L`**
  * `Pad 3` (`Ø1.80 mm` 대전류 홀, 중앙 `-`): **`GND`** (`Inner1 GND` 직결)
  * `Pad 4` (`Ø1.80 mm` 대전류 홀, 외곽 평면 `+`): **`VM`** (`Inner2 VM` 직결)
* **`U4 (MT6701CT-ACD-R, C3202694)`** (`Bottom (0, 0) mm`, `rot = 180°`):
  * `1(VDD)=+3V3`, `2(MODE)=+3V3` (SSI/SPI 3-wire 모드), `3(OUT)=NC`, `4(GND)=GND`, `5(PUSH)=NC`, `6(DO)=ENC_MISO`, `7(CLK)=ENC_CLK`, `8(CSN)=ENC_CS`.
* **`U5 (SN65HVD230DR, C12084)`**:
  * `1(D)=CAN_TX`, `2(GND)=GND`, `3(VCC)=+3V3`, `4(R)=CAN_RX`, `5(VREF)=NC`, `6(CANL)=CAN_L`, `7(CANH)=CAN_H`, `8(RS)=GND` (고속 `1 Mbps` 모드).
  * CAN 종단: `R16 (120 Ω)` + `R17 (0 Ω)` 직렬 연결(데이지체인 중간 노드는 `R17`만 제거).
* **`U2 (DRV8323RSRGZR, C545497)`** (`Top (0, 1.20) mm`):
  * `1(FB)=BUCK_FB`, `3/4(CPL/CPH)=C11(47nF)`, `5(VCP)=C12(1µF to VM)`, `6/7/47=VM`, `8~22=3상 게이트/스위치/션트`, `23~25=SOC/SOB/SOA`, `26(VREF)=+3V3`, `28~33=SPI/nFAULT/ENABLE`, `34(CAL)=GND`, `36(DVDD)=C13(1µF)`, `37~42=6-PWM`, `44(CB)/45(SW)=C5(100nF)`, `48(nSHDN)=NC` (내부 풀업 활성화), `49(EPAD)=GND`.

---

## 4. 4층 스택업 · 기구 좌표 · 배치/라우팅 설계

### 4.1 4층 스택업 및 킵아웃(Keepout)
* **Layer 1 (`Top`)**: 주요 IC, MOSFET, 션트, 6-PWM/게이트/켈빈 센싱/신호 배선.
* **Layer 15 (`Inner1`)**: `POUR_GND_IN1` 솔리드 `GND` 플레인 (`[-1200..1200, -1200..972] mil`).
* **Layer 16 (`Inner2`)**: `POUR_VM_IN2` 솔리드 `24V VM` 플레인 (`[-1200..1200, -1200..972] mil`).
* **Layer 2 (`Bottom`)**: `U4 (MT6701)` + `C24`, 모터 3상 `2.50 mm` 대전류 출력 버스, CAN 데이지체인 트렁크(`CAN_H/L`).
* **안테나 킵아웃 (`U3` 12시 방향)**: `|x| <= 9.27 mm, y >= 24.51 mm` (`[-365..365, y >= 965] mil`) 구간은 `ANTENNA_KEEPOUT_U3` 다층 금지 영역으로 설정해 모든 구리·비아·플레인을 배제했습니다.
* **홀센서 킵아웃 (`U4` 정중앙 `(0, 0)`)**: `|x| < 2.41 mm, |y| < 3.68 mm` (`[-95..95, -145..145] mil`) 구간에 비아 0개를 유지하여 자속 왜곡을 방지했습니다. (내층 `0.5 oz` `17.5 µm` 구리 플레인은 `< 1 kHz` 회전 자속을 감쇠시키지 않음)

### 4.2 기구 홀 및 3상 모터 패드 좌표
* **M3 마운팅 홀 4개** (`Multi-Layer`, 구멍 `Ø3.2 mm`, 패드 `Ø6.0 mm`): `(±16.263, ±16.263) mm` (`R = 23.0 mm`, `45°/135°/225°/315°`).
* **모터 3상 납땜 패드 3개** (`Multi-Layer`, 구멍 `Ø2.0 mm`, 패드 `Ø3.8 mm`):
  * `SHA`: `(-11.750, -20.352) mm` (`240°`)
  * `SHB`: `(0.000, -23.500) mm` (`270°`)
  * `SHC`: `(+11.750, -20.352) mm` (`300°`)

---

## 5. 설계 검증 및 트러블슈팅 이력

1. **비아 무추가금 규격 일괄 변환**
   * 초기 라우팅에 섞여 있던 소형 비아(`0.20/0.38 mm` 등) `163`개를 JLCPCB 4층 무추가금 기준인 `0.305 / 0.457 mm`(`12 / 18 mil`) 이상으로 일괄 업그레이드했습니다.
2. **`6-PWM` 교차 · 게이트 구동 · `USBC1` 슬롯 우회 배선**
   * `U2` 북쪽과 `U3` 사이의 `6-PWM` 역순 교차를 `L1/L2` 층 분리로 해소하고, `USBC1` 쉴드 슬롯 및 플라스틱 위치결정 핀(`(-530, 146)`, `(-759, 146) mil`) 주변 `DRV_NFAULT, CAN_RX, NTC_TEMP` 3가닥을 우회 재배선했습니다.
3. **발주 직전 전기적 전수 감사 및 치명 오류 수정**
   * **`CN1/CN2` 전원↔CAN 핀 역결선 수정**: `XT30APB(2+2)-M` 실제 홀 치수 대조 결과 `Ø1.80 mm` 대전류 핀(`Pad 3, 4`)에 `CAN_H/L`이, `Ø0.70 mm` 소신호 핀(`Pad 1, 2`)에 `VM/GND`가 연결되어 있던 치명 오류를 발견해 회로도(`P1`)·PCB(`Board1`) 동시 수정(`1:CAN_H, 2:CAN_L, 3:GND, 4:VM`). 미수정 시 24V 인가 즉시 종단저항 `R16 (120Ω)`에 `4.8 W`가 걸려 소손되고 `U5`가 파손될 수 있었던 문제를 차단했습니다.
   * **`CN1` 실장면 통일**: 뒷면(`Bottom`)으로 뒤집혀 있던 `CN1`을 `Top Layer`로 통일해 5010 모터 하우징 간섭을 제거했습니다.
   * **`Q3` (B상 하이사이드 MOSFET) `VM` 드레인 병목 해소**: `0.254 mm` 선 3가닥뿐이던 `Q3` 드레인에 `VM` via-in-pad `6`개를 추가(총 `9`개)하고 우측 연결 목을 `36~40 mil` (`0.91~1.02 mm`)로 확장했습니다.
   * **3상 출력(`SHA/SHB/SHC`) 및 션트 `GND`(`R7~R9`) 보강**: 상당 전환 비아를 `SHA 10개`, `SHB 9개`, `SHC 7개`로 늘리고, `R7~R9` `GND` 패드에 `36 mil` 스포크 + 비아를 각 `6개`로 보강했습니다.
4. **신호 무결성 실측치**
   * `USB_D+ = 18.71 mm`, `USB_D- = 18.70 mm` (**편차 `0.01 mm`**)
   * `CAN_TX = 33.73 mm`, `CAN_RX = 33.58 mm` (**편차 `0.15 mm`**, 왕복 지연 `~0.44 ns`)
   * `CAN_H = 98.67 mm`, `CAN_L = 114.35 mm` (`1 Mbps` CAN 기준 스큐 `~80 ps`)

---

## 6. 산출물 인덱스

* **JLCPCB 제조/조립 패키지** ([ORDER_GUIDE_JLCPCB.md](../hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md)):
  * [Gerber_Noah_QDD_FOC_v1.0.zip](../hardware/jlcpcb/Gerber_Noah_QDD_FOC_v1.0.zip)
  * [BOM_Noah_QDD_FOC_v1.0.csv](../hardware/jlcpcb/BOM_Noah_QDD_FOC_v1.0.csv)
  * [CPL_Noah_QDD_FOC_v1.0.csv](../hardware/jlcpcb/CPL_Noah_QDD_FOC_v1.0.csv) / [CPL_TopOnly_SMT_v1.0.csv](../hardware/jlcpcb/CPL_TopOnly_SMT_v1.0.csv)
  * [Noah_QDD_FOC_v1.0.obj](../hardware/jlcpcb/Noah_QDD_FOC_v1.0.obj)
* **EasyEDA Pro AI 자동화 · Direct Bridge** ([EASYEDA_AI_AUTOMATION.md](EASYEDA_AI_AUTOMATION.md)):
  * [hardware/easyeda/direct-bridge/README_DIRECT_BRIDGE.md](../hardware/easyeda/direct-bridge/README_DIRECT_BRIDGE.md) — 커스텀 `.eext` 확장(`noah-direct-control.eext`), 로컬 데몬 & CLI

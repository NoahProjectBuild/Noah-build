# 레고 설명서 1A-3: MCU (ESP32-S3) · USB-C · 버튼 · LED · 온도센서

목표: ESP32-S3를 놓고 1A-2에서 만든 넷 라벨과 이름을 맞춰 연결하고, 업로드용 USB-C, 리셋/부트 버튼, 상태 LED, 온도센서를 붙입니다.
단축키는 [GUIDE_1A1_POWER.md](GUIDE_1A1_POWER.md)의 표와 같습니다. 미연결 핀은 도구 모음의 `X`(No-Connect) 표시를 붙입니다.

> [!IMPORTANT]
> 핀 번호는 ESP32-S3-WROOM-1 데이터시트 기준입니다. 심볼을 놓은 뒤 **핀 이름(IOxx)**을 기준으로 연결하고, 번호는 데이터시트와 대조하세요.
> 4층 PCB 라우팅 최적화 과정에서 초기 초안(`PINMAP_DRAFT`) 대비 **`STAT_LED = IO14`**, **`ENC_CS = IO21`** 로 두 핀이 교차 확정되었으니(`AGENTS.md` §4.1) 반드시 아래 확정 표를 따르세요.

## 1. 부품 상자

| 부품 | LCSC | 수량 | 용도 |
| :--- | :--- | :---: | :--- |
| ESP32-S3-WROOM-1-N8 | C2913198 | 1 | MCU |
| USB-C 커넥터 TYPE-C-31-M-12 | C165948 | 1 | 업로드/통신 |
| SS36 쇼트키 (1A-1 `D2`와 같은 부품) | 회로도의 D2와 동일 부품 | 1 | USB 5V 역류 방지 |
| 5.1kΩ 0603 | C23186 | 2 | USB-C CC1, CC2 |
| 택트 스위치 TS-1187A-B-A-B | C318884 | 2 | RST, BOOT |
| 초록 LED KT-0603G | C12624 | 1 | 상태 표시 |
| 1kΩ 0603 | C21190 | 1 | LED 전류 제한 |
| NTC 10kΩ NCP18XH103F03RB | C13564 | 1 | MOSFET 과열 감지 |
| 10kΩ 0603 | C25804 | 2 | EN 풀업, NTC 분압 |
| 10uF 25V 0805 | C15850 | 1 | 3.3V 버퍼 |
| 1uF 50V 0603 | C15849 | 1 | EN 지연 |
| 100nF 50V 0603 | C14663 | 2 | MCU 바이패스, NTC 필터 |

## 2. 조립 순서

### Step 1. ESP32-S3 놓고 전원·신호 연결
`Shift+F` → `C2913198` → 배치.

- 전원: `3V3` → `+3V3`, `GND`(그리고 하단 EPAD) → `GND`. `+3V3`↔`GND`에 10uF(C15850)와 100nF(C14663)를 **병렬(사다리)**로.
- 신호 핀은 **핀 이름(IOxx)** 옆에 넷 라벨(`N`)을 붙입니다.

| IO | 라벨 | IO | 라벨 |
| :--- | :--- | :--- | :--- |
| IO1 | `SOA` | IO15 | `INLC` |
| IO2 | `SOB` | IO16 | `DRV_NFAULT` (**대문자 N, 1A-2와 동일**) |
| IO4 | `SOC` | IO17 | `CAN_TX` |
| IO5 | `VBUS_SENSE` | IO18 | `CAN_RX` |
| IO6 | `NTC_TEMP` | IO19 | `USB_D-` |
| IO7 | `INHA` | IO20 | `USB_D+` |
| IO8 | `INLA` | IO21 | `ENC_CS` |
| IO9 | `INHB` | IO0 | `BOOT` |
| IO10 | `INLB` | IO38 | `DRV_MOSI` |
| IO11 | `INHC` | IO39 | `DRV_MISO` |
| IO12 | `ENC_CLK` | IO40 | `DRV_SCLK` |
| IO13 | `ENC_MISO` | IO41 | `DRV_CS` |
| IO14 | `STAT_LED` | IO42 | `DRV_ENABLE` |

- 쓰지 않는 핀에는 `X`: IO3, IO45, IO46, IO47, IO48, IO35, IO36, IO37, RXD0(IO44), TXD0(IO43).
- `ENC_*`, `CAN_*`는 다음 블록(1A-4)에서 엔코더와 CAN 트랜시버에 연결됩니다.

### Step 2. 리셋과 부트 버튼
- `+3V3` — 10kΩ(C25804) — `EN` — 1uF(C15849) — `GND`
- `SW_RST`: 한쪽 `EN`, 반대쪽 `GND`
- `SW_BOOT`: 한쪽 `BOOT`, 반대쪽 `GND`
- 택트 스위치는 4핀입니다. 심볼에서 서로 반대편에 있는 핀이 스위치 양단이니 심볼 모양을 확인하세요.

### Step 3. USB-C
`Shift+F` → `C165948`. **핀 이름 기준**으로 연결합니다.
- `VBUS` 핀들(여러 개면 묶기) → SS36의 **Anode(삼각형 쪽)**, SS36의 **Cathode(줄무늬 쪽)** → `+5V`. 전류가 USB에서 `+5V`로 들어가므로 줄무늬가 `+5V`를 향해야 합니다.
- `CC1` — 5.1kΩ(C23186) — `GND`, `CC2` — 5.1kΩ(C23186) — `GND`. **저항 2개를 각각 따로** 달아야 합니다.
- `D-` 핀들(DN1, DN2) → `USB_D-`, `D+` 핀들(DP1, DP2) → `USB_D+`
- `SBU1`, `SBU2` → `X`
- `GND` 핀들과 쉘(SHELL) 핀 → `GND`

> USB 단독으로 켜지면 24V 없이도 MCU가 동작하며 DRV8323은 꺼져 있습니다. 데이터선 ESD 보호 소자는 PCB 단계에서 추가를 검토합니다.

### Step 4. 상태 LED와 온도센서
- LED: `STAT_LED` — 1kΩ(C21190) — LED Anode — LED Cathode — `GND`
- NTC: `+3V3` — 10kΩ(C25804) — `NTC_TEMP` — NTC(C13564) — `GND`, 그리고 `NTC_TEMP`↔`GND`에 100nF(C14663)

> 초록 LED는 순방향 전압이 약 3.1 V라 3.3 V에서는 전류가 매우 작아 **어둡게** 켜집니다. 고휘도 제품이라 상태 표시용으로는 보일 수 있지만, 밝기가 부족하면 저항을 낮추거나 다른 색 LED로 바꾸세요.
> NTC는 PCB에서 MOSFET 가까이 배치해야 의미가 있습니다.

## 3. 끝나면
`확인해줘`라고 알려 주세요. 넷리스트와 ERC로 검수합니다.

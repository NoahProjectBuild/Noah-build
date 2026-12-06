# 드라이버 확정 구성 (Option B) & ESP32-S3 핀맵

- EasyEDA Pro 프로젝트: `Noah` (`projectId`: `4ce6ab23e2a14a8593717abf3dcc4836`) — **회로도(`P1`) 및 4층 PCB(`Board1 v1.0`) 설계·검증 완료(DRC 0건)**
- 전체 상세 레퍼런스(전원 수식, 4층 스택업, 트러블슈팅, 제조 파일): [HARDWARE_1A_ACTUATOR_PCB.md](../../docs/HARDWARE_1A_ACTUATOR_PCB.md)

## 확정 부품

| 기능 | 부품 | LCSC |
| :--- | :--- | :--- |
| 게이트 드라이버+CSA+벅 | DRV8323RSRGZR | C545497 |
| 60V MOSFET (저가형) ×6 | AON6262E (PDFN-8, 60V, 6.2 mΩ) | C431185 |
| 전류 션트 ×3 | PA2512FKE7T0R005E (5 mΩ, 3 W) | C728298 |
| 전원+CAN 커넥터 ×2 (데이지체인) | XT30APB(2+2)-M (`1:CAN_H, 2:CAN_L, 3:GND, 4:VM`) | C53065086 |
| MCU | ESP32-S3-WROOM-1-N8 | C2913198 |
| 엔코더 (STD 재고 0이라 교체) | MT6701CT-ACD-R | C3202694 |
| CAN 트랜시버 | SN65HVD230DR (TI) | C12084 |
| 3.3V LDO | AP2112K-3.3TRG1 | C51118 |

> 전체 63개 부품(27종) 최종 BOM: [BOM_Noah_QDD_FOC_v1.0.csv](../jlcpcb/BOM_Noah_QDD_FOC_v1.0.csv)

## ESP32-S3-WROOM-1-N8 핀맵 (실물 PCB `Board1` 검증 완료)

> [!NOTE]
> 모든 아날로그 5채널은 `ADC1 (GPIO1, 2, 4, 5, 6)`에 배치되어 Wi-Fi 사용 여부와 무관하게 안정적으로 동작하며, 스트래핑 핀(`GPIO0/3/45/46`)·PSRAM 예약 핀(`GPIO35~37`) 간섭이 없습니다. (초안 대비 `ENC_CS=GPIO21`, `STAT_LED=GPIO14`로 확정)

| 블록 | 신호 | GPIO (물리 Pad) |
| :--- | :--- | :--- |
| 아날로그 (ADC1) | SOA, SOB, SOC | 1 (`Pad 39`), 2 (`Pad 38`), 4 (`Pad 4`) |
| | VBUS_SENSE | 5 (`Pad 5`) |
| | NTC_TEMP | 6 (`Pad 6`) |
| 6-PWM | INHA, INLA | 7 (`Pad 7`), 8 (`Pad 12`) |
| | INHB, INLB | 9 (`Pad 17`), 10 (`Pad 18`) |
| | INHC, INLC | 11 (`Pad 19`), 15 (`Pad 8`) |
| 엔코더 MT6701 (SPI2) | ENC_CLK, ENC_MISO, ENC_CS | 12 (`Pad 20`), 13 (`Pad 21`), 21 (`Pad 22`) |
| DRV8323RS 제어 (SPI3) | DRV_MOSI, DRV_MISO, DRV_SCLK, DRV_CS | 38 (`Pad 31`), 39 (`Pad 32`), 40 (`Pad 33`), 41 (`Pad 34`) |
| | DRV_ENABLE, DRV_nFAULT | 42 (`Pad 35`), 16 (`Pad 9`) |
| CAN (TWAI) | CAN_TX, CAN_RX | 17 (`Pad 10`), 18 (`Pad 11`) |
| USB 네이티브 | USB_D-, USB_D+ | 19 (`Pad 13`), 20 (`Pad 14`) |
| 기타 | STAT_LED | 14 (`Pad 23`) |
| | BOOT 버튼 | 0 (`Pad 27`) |
| | EN | RC 리셋 (10kΩ + 1µF + `SW1`) |

## DRV8323RS 내장 벅 핀 (48-VQFN, `Board1 v1.0` 검증 완료)

| 핀 | 번호 | 역할 |
| :--- | :---: | :--- |
| FB | 1 | 피드백 (기준 0.765 V) |
| BGND | 43 | 벅 접지 |
| CB | 44 | 부트스트랩 (SW와 사이에 100 nF) |
| SW | 45 | 스위칭 노드 |
| VIN | 47 | 벅 입력 전원 (`VM`) |
| nSHDN | 48 | 벅 활성화 (내부 풀업, 미연결 `NC`) |

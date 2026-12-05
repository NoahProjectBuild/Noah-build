# JLCPCB 발주 및 테스트 가이드 (`Noah QDD FOC v1.0`)

## 1. 생성된 제조 파일 목록 (`hardware/jlcpcb/`)
| 파일 | 용도 | 비고 |
| :--- | :--- | :--- |
| [Gerber_Noah_QDD_FOC_v1.0.zip](Gerber_Noah_QDD_FOC_v1.0.zip) | 4층 PCB 거버 + 드릴 | Top/Inner1/Inner2/Bottom, GKO 외곽, PTH/NPTH 드릴 포함 |
| [BOM_Noah_QDD_FOC_v1.0.csv](BOM_Noah_QDD_FOC_v1.0.csv) | 전체 BOM (63개 부품, 27종) | LCSC 코드 100% 포함 (`Basic 40 + Extended 23`) |
| [CPL_Noah_QDD_FOC_v1.0.csv](CPL_Noah_QDD_FOC_v1.0.csv) | 전체 Pick & Place (63개) | 양면 SMT + THT 주문 시 사용 |
| [CPL_TopOnly_SMT_v1.0.csv](CPL_TopOnly_SMT_v1.0.csv) | **단면 Top SMT 전용 CPL (59개)** | **비용 절감 추천**: `U4, C24`(뒷면) 및 `CN1, CN2`(수납땜) 제외 |
| [Noah_QDD_FOC_v1.0.obj](Noah_QDD_FOC_v1.0.obj) | 3D 형상 모델 (OBJ) | Fusion 360 기구 간섭 확인용 (`3.2 MB`) |

---

## 2. JLCPCB 주문 권장 설정

### A. PCB Fabrication (4-Layer)
* **Layers**: `4`
* **Dimensions**: `54 mm × 54 mm` (원형 외곽)
* **PCB Thickness**: `1.6 mm`
* **Outer Copper Weight**: `1 oz` (권장; 고토크 연속 구동 시 `2 oz` 선택 가능)
* **Inner Copper Weight**: `0.5 oz` (`JLC04161H-7628` 표준 스택업)
* **Surface Finish**: `LeadFree HASL` 또는 `ENIG` (`DRV8323RS` 0.5mm 피치 QFN 실장 안정성은 `ENIG`가 유리, 가성비는 `HASL`)
* **Via Covering**: `Tenting Vias` (또는 `Plugged` — 3상/드레인 비아 납 빠짐 방지)
* **Min Via Hole/Dia**: 배선 비아 전체 `≥ 0.305 / 0.452 mm`, `U3` EPAD 내장 비아 `0.25 / 0.40 mm` → **4층 표준 추가금 없음**

### B. PCB Assembly (SMT 조립 비용 절감 팁)
* **단면 Top SMT 권장**: 전체 63개 부품 중 **59개가 Top(앞면)** 에 있고, Bottom(뒷면)에는 **`U4 (MT6701)`** 와 **`C24 (100nF)`** 딱 2개만 있습니다.
  * `CPL_TopOnly_SMT_v1.0.csv`로 Top SMT만 맡기면 **양면 SMT 셋업비 + THT 수납땜비(`CN1, CN2`)를 크게 절약**할 수 있고, `U4, C24, CN1, CN2`만 직접 납땜하면 됩니다.
  * 편의를 원하면 `CPL_Noah_QDD_FOC_v1.0.csv`로 전체 조립도 가능합니다.
* **CAN 종단 저항 (`R16 = 120Ω`, `R17 = 0Ω`)**:
  * 데이지체인 **끝단 노드(1번 또는 마지막 보드)** 는 `R17 (0Ω)`을 유지해 `120Ω` 종단 활성화.
  * **중간 노드**로 쓸 보드는 `R17 (0Ω)`만 인두기로 제거(디솔더링)하면 됩니다.

---

## 3. 초기 전원 인가(Bring-Up) 안전 절차
1. **육안·테스터기 점검**: `VM ↔ GND`, `+5V ↔ GND`, `+3V3 ↔ GND`, `SHA/SHB/SHC` 간 쇼트 여부 확인.
2. **USB-C 단독 테스트**: 24V 연결 전 `USB-C`만 PC에 연결해 `+5V`, `+3V3` 정상 출력, `LED1` 동작 및 `ESP32-S3` USB 인식/펌웨어 업로드 확인.
3. **24V 전원 인가**:
   * **필수**: `XT30` 입력 배선(또는 파워 허브)에 **저-ESR 전해 커패시터 (`100~220 µF, 35~50V`)** 를 반드시 병렬 장착하세요.
   * 초기 테스트는 **전류 제한 파워서플라이(`24V, 0.3~0.5A` 리밋)** 로 인가 후 `VBUS_SENSE` 및 `DRV8323RS` SPI 통신(`CAL` 영점 보정, 초기 CSA 게인 `10 V/V`)을 확인하세요.
   * FOC 실시간 CAN 제어 중에는 LDO/인덕터 발열 여유를 위해 `ESP32-S3` Wi-Fi/BLE 송신을 끄는 것을 권장합니다.

# BOM — Phase 1 (액추에이터 1호기) & 첫 다리 (3-DOF)

수량: **1호기** = 벤치 테스트용 액추에이터 1개, **다리** = 3개 + 예비. 가격은 발주 전 재확인 필요(대략치).

## A. 기구 / 모터 (AliExpress·국내)

| 부품 | 규격 | 1호기 | 다리 | 비고 |
| :--- | :--- | :---: | :---: | :--- |
| BLDC 모터 | 5010 360KV (저저항 팬케이크) | 1 | 4 (예비 1) | **도착 후 스테이터 홀 패턴(16×19 / 19×25)·로터 상면 홀 먼저 실측한 뒤 모델링** |
| 출력 베어링 | 6808-2RS(40×52×7) 또는 6708-2RS(40×50×6) | 1~2 | 3~6 | 모델링 전 확정 |
| 유성기어 베어링 | 625ZZ(5×16×5) 또는 MR105ZZ(5×10×4) | 3 | 9 | |
| 평행핀 | ISO 2338 Ø5×14~16 | 3 | 9 | |
| 자석 | Ø6×2.5 **직경착자(diametric)** 네오디뮴 | 3 | 5 | 축방향 착자 불가 |
| 타이밍 벨트/풀리 | HTD-3M 9 mm, 20T/30T | – | 1세트 | 길이는 허벅지 길이 확정 후 |
| 체결류 | M3 황동 열압 인서트, M3 소켓볼트 6~20 mm | 세트 | 세트 | |
| 전원 | 24V 10A+ 전류제한 가능 PSU, XT60 | 1 | 1 | |
| 입력 서지 보호용 전해캡 | 100~220 µF, 35~50 V Low-ESR | 1 | 3 | **필수**: XT30 전원선 병렬 장착(회생제동 스파이크 흡수) |
| USB-CAN | CANable 2.0 계열 | 1 | 1 | |
| 지그 | 2020 알루미늄 500 mm, MGN12H 400 mm | – | 1 | Phase 2 |

## B. FOC 드라이버 PCB 핵심 부품 (EasyEDA 라이브러리 조회로 확인한 LCSC ID)

| 기능 | 부품 | LCSC | 패키지 | 구분 |
| :--- | :--- | :--- | :--- | :--- |
| MCU | ESP32-S3-WROOM-1-N8 | C2913198 | 모듈 | Extended |
| (대안) | ESP32-S3-WROOM-1-N4 | C2913197 | 모듈 | Extended |
| 게이트 드라이버 (안 A) | FD6288T | C97683 | TSSOP-20 | Extended |
| 전류 앰프 (안 A) | INA240A1PW / INA240A1DR | C1346518 / C2060769 | TSSOP-8 / SOIC-8 | Extended |
| 통합 드라이버 (안 B) | DRV8323RSRGZR | C545497 | VQFN-48 | Extended |
| MOSFET 후보 | HYG025N04LQ1D | C2857457 | TO-252 | Extended |
| MOSFET 후보 | NCE40H12K | C148243 | TO-252 | Extended |
| 엔코더 | MT6701CT-STD | C5451785 | SOP-8 | Extended |
| CAN 트랜시버 | SN65HVD230DR | C5342107 | SOIC-8 | Extended |
| 벅 컨버터 후보 | TPS54302DDCR | C316459 | TSOT-23-6 | Extended |
| 벅 컨버터 후보(고내압) | LMR33630AQRNXTQ1 | C2073293 | VQFN-12 | Extended |
| **확정**: 게이트 드라이버+CSA+벅 | DRV8323RSRGZR | C545497 | VQFN-48 | Extended |
| **확정**: 60V MOSFET ×6 | AON6262E | C431185 | PDFN-8 | Extended |
| **확정**: 전류 션트 ×3 | PA2512FKE7T0R005E (5 mΩ, 3 W) — 3 mΩ `C5706817`은 재고 0이라 교체 | C728298 | 2512 | Extended |
| 션트 대체 | LR2512-23R005F4 (5 mΩ, 3 W) | C154688 | 2512 | Extended |
| **확정**: 엔코더 | MT6701CT-ACD-R (STD 재고 0이라 교체) | C3202694 | SOP-8 | Extended |
| **확정**: CAN 트랜시버 | SN65HVD230DR (TI) | C12084 | SOIC-8 | Extended |
| **확정**: 전원+CAN 커넥터 ×2 | XT30APB(2+2)-M | C53065086 | TH | Extended |
| **확정**: 3.3V LDO | AP2112K-3.3TRG1 | C51118 | SOT-23-5 | Extended |

> 위 "확정" 행은 회로도(`P1`) 및 PCB(`Board1 v1.0`)에 실제 배치·검증된 부품입니다. 전체 63개 부품(27종) 발주용 CSV는 [BOM_Noah_QDD_FOC_v1.0.csv](../hardware/jlcpcb/BOM_Noah_QDD_FOC_v1.0.csv)를 참조하세요. 이전 단계의 FD6288T/INA240/NCE40H12K 등은 안 A 후보였고, 안 B 확정으로 사용하지 않습니다.

> [!WARNING]
> - TPS54302는 Vin 최대 28V: 6S 완충(25.2V)+스파이크 마진이 부족할 수 있어 LMR33630 등 더 높은 내압이 안전합니다.
> - FD6288T 게이트 구동 공급은 20V 이하(약 12V 권장)이므로 별도 12V 레일이 필요합니다.
> - 위 ID는 라이브러리 검색 결과입니다. **재고/가격/Basic·Extended 구분은 주문 직전 JLCPCB에서 재확인**하세요(Extended 부품은 부품당 추가 수수료).
> - 션트 저항(2512 5 mΩ), 3.3V LDO, USB-C 커넥터, 수동소자는 회로 설계 단계에서 확정합니다.

## C. 필라멘트 (H2D AMS)

| 용도 | 소재 |
| :--- | :--- |
| 구조/기어/모터 마운트 | PA6-CF / PETG-CF / ASA (내열 80°C 이상) |
| 서포트 | PA/PET용 서포트 또는 Breakaway |
| 발끝 패드 | TPU 95A |

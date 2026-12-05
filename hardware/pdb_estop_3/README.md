# Track 3-HW — 6S Safety PDB · Active Brake Chopper · Dual 5V (`pdb_estop_3`)

* **담당 트랙**: `Track 3-HW` (단독 소유)
* **참조 경계 계약**: [../../contracts/icd_electrical_can.md](../../contracts/icd_electrical_can.md), [../../SECURITY.md](../../SECURITY.md)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 설계 요구사항

1. **입력 / 과전류 보호**: `XT60` 6S 입력(`21.0~25.2 V`) + 안티스파크 프리차지 메인 스위치 + **`45 A Slow-Blow` 메인 퓨즈**.
2. **물리 E-Stop & 회생 과전압 클램프 (`> 28.5 V` Brake Chopper)**:
   * E-Stop 작동 시 5개 모터 브랜치(`FL, FR, RL, RR, AUX`)의 `24V VM`만 차단하고 듀얼 `5V` 레일은 유지합니다.
   * E-Stop 개방 직후 모터 회생 전류가 버스를 과충전하지 않도록 **`VBUS > 28.5 V` 능동 브레이크 저항 덤프 회로**를 내장해 피크 전압을 `< 30.5 V`로 억제합니다.
3. **듀얼 동기식 5V 벅**: `5.1 V / 5.0 A` (`RPi 5` 전용) + `5.0 V / 3.0 A` (전원형 USB 3.0 허브·CAN·팬·`AUX_USB ≤ 500 mA`).
4. **`AUX` 확장 보호**: 상판 `XT30APB(2+2)-F`용 `15 A` 독립 퓨즈 + `can4` `PESD1CAN` ESD 보호 + 모듈 미장착 시 `120 Ω` 종단 스위치(또는 더미 캡).

## 선행 하드웨어 없이 단독 검증하는 방법 (Standalone DoD)

* `24 V` 전류제한 PSU + 전자부하 및 커패시터 펄스 주입 지그로 테스트:
  * 듀얼 `5.1V/5A` + `5.0V/3A` 동시 만부하 시 전압 강하 `< 2%` 및 발열 안정.
  * E-Stop 차단과 동시에 회생 전류 주입 시 브레이크 초퍼 동작으로 **`VBUS < 30.5 V`** 클램핑 확인.
  * EasyEDA Pro 라이브 DRC 에러 `0건` 및 Gerber/BOM/CPL 패키징.

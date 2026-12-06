# Track 1B — QDD Actuator Mechanical CAD (`phase1b_actuator`)

* **담당 트랙**: `Track 1B` (단독 소유)
* **참조 경계 계약**: [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md) (`§1 ICD-ACT-1B`), [../../docs/HARDWARE_1A_ACTUATOR_PCB.md](../../docs/HARDWARE_1A_ACTUATOR_PCB.md)
* **입력 참조 파일**: `Board1 v1.0` 3D 모델 (`hardware/jlcpcb/Noah_QDD_FOC_v1.0.obj`), 후방 샤프트형 `5010 360KV` 실측 치수
* **Tier 1 상세 설계 레퍼런스**: [../../docs/MECHANICAL_1B_ACTUATOR.md](../../docs/MECHANICAL_1B_ACTUATOR.md)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)
* **초보자용 인터랙티브 오버레이 레시피 (`CadPilot Overlay`)**: [cadpilot/README.md](cadpilot/README.md) (`1B-1` ~ `1B-4` 모듈별 8스텝 + `[시범]` 스크립트)
* **Fusion 360 치형 생성·검증 스크립트**: [scripts/generate_noah_herringbone_gears.py](scripts/generate_noah_herringbone_gears.py) (`Shift+S` 실행 / `--verify` CLI)

## 핵심 설계 사양

* **감속기**: `7.0:1` 헤링본 1단 유성감속기 (`12 / 30 / 72`, 축직각 모듈 $m_t = 0.90\text{ mm}$, $\beta = 22^\circ$, 치폭 `5+5 mm`, 법선 전위 $x_{n,s}=+0.28, x_{n,p}=0, x_{n,r}=+0.28$), **상/하 2분할 링기어 하우징**.
* **베어링**: 유성기어 `MR105ZZ (5×10×4) ×2` + 중앙 `2.0 mm` 단턱 립, 출력부 `6708-2RS (40×50×6) ×2` 예압 스페이서 및 축방향 구속.
* **외곽 경계 (`ICD-ACT-1B` 엄수)**: `Ø85.0 × 68.0 mm`, 스테이터 `6× M3 @ PCD Ø76.0 mm` (링 이뿌리 `Ø67.52 mm` 무간섭), 출력 `6× M3 @ PCD Ø32.0 mm` (`30°+60°k` 위상) + `Ø20×2 mm` 파일럿 보스.

## 단독 완료 기준 (Standalone DoD)

* Fusion 360 / FreeCAD 간섭 검사 `0건` 및 원본 + `STEP` 제출 (`1B-1` 공차 쿠폰 포함).
* H2D `PA6-CF` 출력·조립 후 단품 총중량 **`≤ 305 g`**, 무전원 역구동 기동 마찰 **`≤ 0.25 Nm`**, 출력 백래시 **`≤ 0.5°`**, `MT6701` 에어갭 `0.8 ± 0.3 mm` 달성.

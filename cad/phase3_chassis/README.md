# Track 3-CAD — 12-DOF Chassis · Sliding Battery Rail · ModPort (`phase3_chassis`)

* **담당 트랙**: `Track 3-CAD` (단독 소유)
* **참조 경계 계약**: [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md) (`§2 ICD-LEG-2`, `§3 ICD-MODPORT`), [../../contracts/icd_electrical_can.md](../../contracts/icd_electrical_can.md)
* **선행 단계 대체 스텁**: 액추에이터 더미 실린더(`Ø85×50 mm`, `PCD Ø76 mm`) ×4 + `RPi 5`·6S 배터리·`OAK-D Lite` 치수 블록만으로 독립 설계 가능
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)
* **초보자용 `CadLearning` 인터랙티브 레시피 (`3B-1~3`)**: [cadpilot/README.md](cadpilot/README.md) · [전 트랙 14모듈 허브](../cadpilot/README.md) (Fusion 360 화면 위 코칭·`[시범]`으로 쉽고 빠르게 학습)

## 핵심 설계 사양

* **스켈레톤 본체 & 완전 외장 `Hip_AA` (`COTS-A` + `P1-Int-B`)**: **`4× 200.0 mm` 블랙 아노다이징 `1515` (`15×15 mm`) T-슬롯 알루미늄 프로파일**(`Y=±70.0, Z=±38.0 mm`, `PCD Ø76.0` 동축) + `125 mm` 횡방향 크로스바 ×4 + `8.0 mm PA6-CF` 전단 포켓(`Ø85.4×2.5 mm`) 격벽(`|X|=100.0 mm`) + `3.0 mm` 3K 카본 백킹 플레이트. 완전 외장 `Hip_AA @ (±204.0, ±70.0, 0.0) mm` (`L_body = 408.0 mm, W_body = 140.0 mm`), `6808-2RS` 롤 서포트 칼라 + L-크래들 (`1515` 케이지+트레이 `~619 g`, 4다리 포함 구조계 `≤ 1,520 g`).
* **하부 `-12 mm` 유니버설 드롭 벨리 & 슬라이딩 배터리 레일**: `6S LiPo` / `21700 6S1P` 공용 크래들(`Z_bot = -57.5 mm`) 전후 **`±32.0 mm`** 위치 고정 레일(`44.6%` 정적 모멘트 상쇄).
* **상판 `ModPort-B v1.0` & 전방 `Cam-B` 붐**: `mount_top_front = (+30.0, 0.0, +52.0) mm` 기준 `80×80 mm` 도킹면(`X=+10/+50 mm` `1515` 크로스바 위 직접 볼팅, `40×40 mm M4 ≤ 6.0 mm`, `2× Ø5.0 mm` 핀홀) + 후방 서비스 브리지(`Ø22 E-Stop`, `AUX_XT30`, `AUX_USB`) + 절단 없는 **`150.0 mm` `1515` 전방 `Cam-B` 붐**(`front_camera_link @ +270.0, 0.0, +18.0 mm`, `TPU 95A` 범퍼) `OAK-D Lite` FOV 킵아웃 보장.

## 단독 완료 기준 (Standalone DoD)

* `Hip_AA`·내부 전장(`RPi 5`, 전원형 허브, PDB)·상판 `ModPort` 볼트 간섭 `0건` 및 `STEP` 제출.

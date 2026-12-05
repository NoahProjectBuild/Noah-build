# Track 3-CAD — 12-DOF Chassis · Sliding Battery Rail · ModPort (`phase3_chassis`)

* **담당 트랙**: `Track 3-CAD` (단독 소유)
* **참조 경계 계약**: [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md) (`§2 ICD-LEG-2`, `§3 ICD-MODPORT`), [../../contracts/icd_electrical_can.md](../../contracts/icd_electrical_can.md)
* **선행 단계 대체 스텁**: 액추에이터 더미 실린더(`Ø85×68 mm`, `PCD Ø76 mm`) ×4 + `RPi 5`·6S 배터리·`OAK-D Lite` 치수 블록만으로 독립 설계 가능
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 설계 사양

* **몸통 프레임**: 고관절 중심 간격 `350.0 × 140.0 mm` (`±175.0, ±70.0 mm`), `PCD Ø76.0 mm` 코너 격벽 직결, 프레임+4다리 구조 합산 중량 예산 내 설계.
* **하부 슬라이딩 배터리 레일**: `6S LiPo` / `21700 6S1P` 공용 크래들 전후 **`±45.0 mm`** 위치 고정 레일.
* **상판 `Noah-ModPort v1.0`**: `mount_top_front = (+95.0, 0.0, +52.0) mm` 기준 `80×80 mm` 도킹면 (`40×40 mm` `M4` 인서트, 볼트 깊이 `≤ 6.0 mm`, `2× Ø5.0 mm` 핀홀) + `AUX_XT30`·`AUX_USB` 매립 홀 + 전방 노즈(`+175 mm`) `OAK-D Lite` FOV 킵아웃 보장.

## 단독 완료 기준 (Standalone DoD)

* `Hip_AA`·내부 전장(`RPi 5`, 전원형 허브, PDB)·상판 `ModPort` 볼트 간섭 `0건` 및 `STEP` 제출.

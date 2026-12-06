# Track 2-CAD — 3-DOF Leg & Vertical Test Jig (`phase2_leg_jig`)

* **담당 트랙**: `Track 2-CAD` (단독 소유)
* **참조 경계 계약**: [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md) (`§1 ICD-ACT-1B`, `§2 ICD-LEG-2`), [../../contracts/system_params.yaml](../../contracts/system_params.yaml)
* **선행 단계 대체 스텁**: `1B` 내부 기어 완성 전에도 [../envelopes/README.md](../envelopes/README.md)의 외곽 더미(`Ø85×50 mm`, `PCD Ø76 / Ø32 mm`)만으로 즉시 설계·출력 가능
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)
* **초보자용 `CadLearning` 인터랙티브 레시피 (`2A-1~3`)**: [cadpilot/README.md](cadpilot/README.md) · [전 트랙 14모듈 허브](../cadpilot/README.md) (Fusion 360 화면 위 코칭·`[시범]`으로 쉽고 빠르게 학습)

## 핵심 설계 사양

* **기구학 치수**: `Hip_AA` ↔ 허벅지 평면 오프셋 `d1 = 39.0 mm` (`Core-A` `28 mm` 코어 + `S-A` 마주보기), 허벅지 `L1 = 160.0 mm` (`Shape-2`), 정강이 `L2 = 160.0 mm` (`Calf-2`: `46 mm` 포크 + `Ø14×12×100 mm` 3K 카본관), `TPU 95A` 발 패드 반경 `R_foot = 14.0 mm`, 좌/우 다리 미러링 지원.
* **무릎 벨트계**: `HTD-3M` 폭 `9 mm` 기성 `405-3M` (`135T`) 벨트 + **알루미늄 풀리(`20T : 30T`, `1.5:1` → 총 `10.5:1`)** + 베어링 텐셔너 필수.
* **하드스톱 & 수직 지그**: `Hip_AA (±45°)`, `Hip_FE (-60°)`, `Knee_FE (-155°)` `TPU` 완충 스토퍼 + **`2020 (≥600 mm)` + `MGN12H (500 mm)`** 캐리지 어댑터 브래킷.

## 단독 완료 기준 (Standalone DoD)

* 전 가동 범위(ROM) 3D 간섭 `0건`, 벨트 텐셔너 조절 범위 확보, `STEP` 모델 포함 제출.

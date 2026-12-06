# Track 6-CAD — Modular Top-Deck Payloads & Robotic Arm (`cad/modules/`)

* **담당 트랙**: `Track 6-CAD` (단독 소유)
* **참조 경계 계약**: [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md) (`§3 ICD-MODPORT`), [../../contracts/icd_electrical_can.md](../../contracts/icd_electrical_can.md) (`§3.2`)
* **선행 단계 대체 스텁**: 4족 본체 없이도 책상 클램프용 `80×80 mm` `ModPort` 테스트 플레이트(`40×40 mm M4` + `2× Ø5 핀`)만 출력하면 즉시 조립·실험 가능
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)
* **초보자용 `CadLearning` 인터랙티브 레시피 (`6A-1~3`)**: [cadpilot/README.md](cadpilot/README.md) · [전 트랙 14모듈 허브](../cadpilot/README.md) (Fusion 360 화면 위 코칭·`[시범]`으로 쉽고 빠르게 학습)

## 하위 모듈 디렉터리 구성안

* `arm_5dof/` — **`Noah-Arm` 레퍼런스 경량 로봇팔 (자중 `≤ 1.05 kg`, 가반하중 `≥ 300 g`)**:
  * `J1~J3` (어깨·팔꿈치): 본체 QDD 액추에이터(`ICD-ACT-1B`, `can4` 연결) 재사용
  * `J4~J5 + Gripper`: 경량 시리얼 서보(`STS3215` / `Dynamixel`) + 베이스 내부 `24V → 7.4V/12V` 로컬 벅 컨버터 내장
* `adapter_so101/` — 오픈소스 `SO-101` 로봇팔 등을 `Noah-ModPort` 그리드에 바로 올리기 위한 볼트온 어댑터 플레이트
* `sensor_turret/` — 3D LiDAR / 팬틸트 짐벌 등 경량 센서 모듈

## 단독 완료 기준 (Standalone DoD)

* `ModPort` 체결 볼트 돌출 `≤ 6.0 mm` 준수, 모듈 총중량 **`≤ 1.15 kg`** (어댑터 포함), 수납 자세 시 전방 카메라 시야 및 다리 가동 범위 간섭 `0건`, `STEP` 포함 제출.

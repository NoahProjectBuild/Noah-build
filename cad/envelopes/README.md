# Dummy Mechanical Envelopes (`cad/envelopes/`)

* **용도**: `Track 1B`(액추에이터 내부 기어) 또는 `Track 3-CAD`(몸통)가 완성되기 전에 `Track 2-CAD`(다리·지그), `Track 3-CAD`, `Track 6-CAD`(상판 모듈) 작업자가 참조하는 **경계 외곽 더미 모델(`STEP`)** 보관소입니다.
* **기준 규격**: [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md), [../../contracts/system_params.yaml](../../contracts/system_params.yaml) · **CadLearning (`CadPilot Overlay`) 입문 레시피**: [cadpilot/README.md](cadpilot/README.md) (`env1` · 16분) / [전 트랙 14모듈 허브](../cadpilot/README.md)

## 표준 더미 모델 목록

1. **`actuator_qdd_envelope_v24.step`** (`ICD-ACT-1B` 기준):
   * 외곽 실린더 `Ø85.0 × 50.0 mm` (`Z=0` 후면 기준) + 출력 중앙 파일럿 보스 `Ø20.0 × 2.0 mm`
   * 후면 스테이터 볼트원 `6× M3 @ PCD Ø76.0 mm` (`0°, 60°, ...`)
   * 전면 출력 플랜지 볼트원 `6× M3 @ PCD Ø32.0 mm` (`30°, 90°, ...` 위상)
   * 후면 좌/우(`±X`) `XT30` 90° 피그테일 포켓 및 `-X` `USB-C` 슬롯 킵아웃 표시
2. **`modport_top_deck_v10.step`** (`ICD-MODPORT` 기준):
   * `80.0 × 80.0 mm` 도킹 플레이트 (`mount_top_front`: `base_link` 대비 `+30.0, 0.0, +52.0 mm`)
   * `40.0 × 40.0 mm` 격자 `M4` 홀(최대 체결 깊이 `6.0 mm`) + `2× Ø5.0 mm` 위치결정 핀홀 (`(0, ±25.0) mm`)
   * `AUX_XT30` 및 `AUX_USB` 소켓 위치 표시

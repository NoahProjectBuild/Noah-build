# 레고 설명서 6A (`Track 6-CAD`): 상판 `Noah-ModPort` 경량 로봇팔(`Noah-Arm`) & `SO-101` 어댑터 가이드

목표: 몸통 상판의 **`Noah-ModPort v1.0`**(`40×40 mm M4` + `2× Ø5` 핀 + `AUX_XT30` + `AUX_USB`) 규격에 맞춰 자중 **`≤ 1.05 kg`**(`어댑터 포함 ≤ 1.15 kg`)의 **`Noah-Arm` 5/6-DOF 경량 로봇팔**과 오픈소스 **`SO-101` 볼트온 어댑터**를 설계·조립합니다.

> 상위 경계 계약: [../../../contracts/icd_mechanical.md](../../../contracts/icd_mechanical.md) (`§3 ICD-MODPORT`) · [../../../contracts/icd_electrical_can.md](../../../contracts/icd_electrical_can.md) (`§3.2`) · 트랙 개요: [../README.md](../README.md) · 통합 허브: [../../docs/GUIDES_INDEX.md](../../../docs/GUIDES_INDEX.md)
> **초보자 추천 — `CadPilot Overlay` 인터랙티브 가이드**: Fusion 360 화면 위에 1줄씩 떠서 코치해 주는 3개 모듈(`6A-1`~`6A-3`)은 [../cadpilot/README.md](../cadpilot/README.md)에서 바로 실행할 수 있습니다.

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **책상 테스트 플레이트 스텁**: 4족 본체(`Phase 3`)가 없더라도 [../../../cad/envelopes/README.md](../../../cad/envelopes/README.md)의 `modport_top_deck_v10.step`(`80×80 mm`, `40×40 M4`, `2× Ø5` 핀) 기준 **책상 클램프용 테스트 플레이트**만 출력하면 로봇팔을 즉시 조립·전원 인가·테스트할 수 있습니다.
2. **하이브리드 액추에이터 구성**: 어깨·팔꿈치(`J1~J3`)는 본체와 동일한 **`ICD-ACT-1B` QDD 액추에이터(`can4`)** 를 재사용하고, 손목·그리퍼(`J4~J5+G`)는 경량 시리얼 서보(`STS3215` / `Dynamixel`, `AUX_USB`)로 질량을 줄입니다.
3. **자가 검증**: 모듈 총중량 `≤ 1.15 kg`, 상판 볼트 관통 `≤ 6.0 mm`, 수납 자세 시 전방 카메라(`OAK-D`) 시야·다리 간섭 `0건`, `STEP` 제출.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 산출물 (`cad/modules/`) | 이번 단계에서 익히는 핵심 기술 / 규칙 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **6A-1** | [GUIDE_6A1_NOAH_ARM_5DOF_CAD.md](GUIDE_6A1_NOAH_ARM_5DOF_CAD.md) | `arm_5dof/` (`STEP` 어셈블리) | `Noah-Arm` 자중 **`≤ 1.05 kg`**, 가반하중 **`≥ 300 g`**, `J1~J3`(`can4` QDD) + `J4~J5+Gripper`(서보) 링크 배치 및 수납 자세 설계 | `ModPort` 체결부 호환, 수납 시 `OAK-D` `±38°` FOV & 다리 가동 간섭 `0건` |
| **6A-2** | [GUIDE_6A2_LOCAL_BUCK_AND_COLDSWAP.md](GUIDE_6A2_LOCAL_BUCK_AND_COLDSWAP.md) | `arm_5dof/base_power_tray.step` | 베이스 내부 **`AUX_XT30 (24V 15A)` → `7.4 V / 12 V` 로컬 벅 컨버터** 배치, **`PESD1CAN`** ESD & `can4` 끝단 `120 Ω` 종단, **Cold-Swap** 절연 하니스 | **`AUX_USB ≤ 500 mA` 서보 전력 미사용 확인**, `15 A` 퓨즈 여유·발열 안정 |
| **6A-3** | [GUIDE_6A3_SO101_MODPORT_ADAPTER.md](GUIDE_6A3_SO101_MODPORT_ADAPTER.md) | `adapter_so101/` · `sensor_turret/` | 오픈소스 `SO-101` 로봇팔 및 LiDAR/짐벌 터렛용 `80×80 mm` `Noah-ModPort` 볼트온 어댑터 플레이트 & 책상 클램프 지그 | `M4` 볼트 상판 관통 깊이 **`≤ 6.0 mm`** 준수, 반복 탈부착 정밀도 `≤ ±0.1 mm` |

---

## 3. 절대 불변 안전 및 전장 규칙

> [!CAUTION]
> * **서보 전력 분리**: `STS3215 (7.4 V)` / `Dynamixel (12 V)` 서보 전원은 절대 `AUX_USB (5 V ≤ 500 mA)`에서 끌어 쓰지 말고, 모듈 베이스 내부에서 **`AUX_XT30 (24 V VM)`을 스텝다운**해 공급합니다.
> * **Cold-Swap 원칙**: 상판 `AUX_XT30` 탈부착은 반드시 물리 E-Stop 활성 또는 메인 전원 OFF 상태에서 수행하고, 모듈 미장착 시 **`120 Ω` 더미 종단 보호캡**을 꽂습니다.

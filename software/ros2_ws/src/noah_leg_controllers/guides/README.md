# 레고 설명서 2C (`Track 2C`): 하드스톱 호밍 · 3-DOF FK/IK · 수직 지그 드롭/점프 가이드

목표: **절대 엔코더 오프셋 없이도** 기계적 하드스톱으로 3개 관절 영점을 자동 정렬하고, 3-DOF 해석적 기구학·야코비안 임피던스로 **`MGN12H` 수직 지그 스쿼트·`10 cm` 자유낙하 착지·점프 이륙**을 구현·검증합니다.

> 상위 경계 계약: [../../../../../contracts/system_params.yaml](../../../../../contracts/system_params.yaml) · [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) · 패키지 개요: [../README.md](../README.md) · 통합 허브: [../../../../../docs/GUIDES_INDEX.md](../../../../../docs/GUIDES_INDEX.md)

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **시뮬레이션 우선 검증**: `Phase 2-CAD` 다리나 `Board1` 실물이 없더라도 [../../../../../sim/mujoco/guides/README.md](../../../../../sim/mujoco/guides/README.md)의 `noah_mujoco_sim` 또는 `noah_hardware` `vcan0` 더미를 연결해 컨트롤러 플러그인을 100% 검증할 수 있습니다.
2. **좌표계 (`REP-103`) 준수**: 상위 컨트롤러는 항상 **`10.5:1` 최종 무릎 조인트 공간(`rad`, `Nm`)** 을 기준으로 계산합니다.
3. **자가 검증**: `colcon test --packages-select noah_leg_controllers` 단위 테스트 통과 후 MuJoCo/실물 지그에서 정량 게이트를 확인합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 모듈 (`noah_leg_controllers`) | 이번 단계에서 익히는 핵심 기술 / 수식 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **2C-1** | [GUIDE_2C1_HARDSTOP_HOMING.md](GUIDE_2C1_HARDSTOP_HOMING.md) | `src/hardstop_homing_controller.cpp` | 무부하 순차 호밍(`Knee_FE → Hip_FE → Hip_AA`), 토크 제한 `\|τ\| ≤ 0.80 Nm`, `0.50 rad/s` 크리프, `20 Hz` LPF 속도 `\|dq_filt\| < 0.05 rad/s` `300 ms` 유지 시 원점(`-155° / -60° / L +45°·R -45°`) 확정 | 호밍 반복 정밀도 **`≤ ±0.5°`**, 충돌 시 과전류 트립 `0건` |
| **2C-2** | [GUIDE_2C2_ANALYTICAL_FK_IK_JACOBIAN.md](GUIDE_2C2_ANALYTICAL_FK_IK_JACOBIAN.md) | `include/noah_leg_kinematics.hpp` | `d1=39.0 mm`, `L1=L2=160 mm`, `R_foot=14 mm` 반영 3-DOF 해석적 FK/IK, 발끝 가상 스프링-댐퍼 임피던스 $\tau = J^T(K_{\text{cart}}(p_d - p) + D_{\text{cart}}(\dot{p}_d - \dot{p})) + \tau_{\text{ff}}$ | FK↔IK 왕복 오차 `< 1e-5 m`, 특이점 클램핑 `gtest` PASS |
| **2C-3** | [GUIDE_2C3_SQUAT_DROP_AND_JUMP.md](GUIDE_2C3_SQUAT_DROP_AND_JUMP.md) | `src/jig_jump_controller.cpp` | 지그 스쿼트 피로 제어, 낙하 감지 → 충격 흡수 임피던스 착지(`10 cm`), 3단계 점프 이륙(`Preload → Push → Tuck`) 상태머신 | **`2.5 kg` 스쿼트 50회** 벨트/기어 무손상, **`10 cm` 자유낙하 안정 착지** 및 지그 점프 이륙 성공 |

---

## 3. 절대 불변 안전 수칙

* 호밍 중 사용자가 발이나 손으로 다리를 잡지 않은 **완전 무부하 상태**에서만 실행하며, `|τ| ≤ 0.80 Nm` 토크 클램프를 초과하면 즉시 `DISARM` 합니다.
* `Knee_FE`는 `-155° ~ -25°` 범위 밖(과신전 `0°` 방향)으로 명령하지 않도록 소프트웨어 리미트를 항상 활성화합니다.

# 레고 설명서 4-Sim (`Track 4`): 파라메트릭 URDF/Xacro · MuJoCo 3.x · 5-파라미터 트윈 가이드

목표: CAD 메쉬가 완성되기 전에도 `contracts/system_params.yaml` 수치로 **모듈형 Xacro/URDF(`noah_description`)** 와 **MuJoCo 3.x MJCF(`sim/mujoco/`)** 를 자동 동기화하고, 실물(`noah_hardware`)과 100% 호환되는 **5-파라미터 `noah_mujoco_sim` 플러그인**을 구축합니다.

> 상위 경계 계약: [../../../contracts/icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md) (`§1~3`) · [../../../contracts/system_params.yaml](../../../contracts/system_params.yaml) · 단일 소유 패키지: [noah_description](../../../software/ros2_ws/src/noah_description/README.md) · [noah_mujoco_sim](../../../software/ros2_ws/src/noah_mujoco_sim/README.md) · 통합 허브: [../../../docs/GUIDES_INDEX.md](../../../docs/GUIDES_INDEX.md)
> Tier 1 상세 레퍼런스: [../../../docs/SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md) *(완료)*

---

## 1. 단일 소유권 & 무대기(`Zero-CAD-Wait`) 운영 원칙

1. **`Track 4` 단일 소유**: `noah_description`, `sim/mujoco/`, `noah_mujoco_sim`은 `Track 4`가 단일 소유해 `URDF ↔ MJCF` 불일치를 원천 차단합니다.
2. **파라메트릭 기하 우선**: `Phase 1B/2/3/6` CAD 완성 전에는 캡슐/실린더/박스 원시 도형으로 먼저 학습·검증하고, 이후 메쉬(`STL/OBJ`)만 드롭인 교체합니다(관절명·축·부호 불변).
3. **물리 등가성**: MJCF `<joint armature="..."/>`에 `0.00137` (`Hip`) / `0.00309 kg·m²` (`Knee`) 반사 관성을 반드시 반영하고 5-파라미터 임피던스 수식을 물리 스텝(`dt = 0.0005~0.001 s`)마다 직접 연산합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 패키지 / 경로 | 이번 단계에서 익히는 핵심 기술 / 수식 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **4S-1** | [GUIDE_4S1_PARAMETRIC_XACRO.md](GUIDE_4S1_PARAMETRIC_XACRO.md) | [../../../software/ros2_ws/src/noah_description/](../../../software/ros2_ws/src/noah_description/README.md) | `system_params.yaml` 연동 Xacro(`L1=L2=0.160`, `d1=0.075`, `R_foot=0.014`, `mount_top_front`), `payload:=none \| arm_5dof \| turret` 동적 조립, `REP-103` 부호 일치 | `check_urdf` 및 `RViz2` 전 `payload` 변형 검증 오류 `0건`, 총질량 `≤ 5.65 kg` (`none`) 일치 |
| **4S-2** | [GUIDE_4S2_URDF_TO_MJCF_SYNC.md](GUIDE_4S2_URDF_TO_MJCF_SYNC.md) | `sim/mujoco/` 변환 스크립트 & MJCF | `URDF → MJCF` 자동 변환, 반사 관성(`armature="0.00137 / 0.00309"`), 구형 발 접촉/마찰 파라미터, CAD 메쉬 드롭인 파이프라인 | MuJoCo XML 로드 에러 `0건`, 자유낙하/정적 지지 질량·CoM URDF와 일치 |
| **4S-3** | [GUIDE_4S3_MUJOCO_5PARAM_PLUGIN.md](GUIDE_4S3_MUJOCO_5PARAM_PLUGIN.md) | [../../../software/ros2_ws/src/noah_mujoco_sim/](../../../software/ros2_ws/src/noah_mujoco_sim/README.md) | 커스텀 `mujoco_ros2_control` 5-파라미터(`position, velocity, effort, stiffness, damping`) 노출 및 $\tau = \text{clamp}(K_p(q_d-q)+K_d(\dot{q}_d-\dot{q})+\tau_{\text{ff}}, \pm\tau_{\max})$ 연산 | `noah_hardware`와 토픽/인터페이스 100% 동일, 12축 정적 기립 테스트 PASS |

---

## 3. 절대 불변 시뮬레이션 정합 규칙

* `noah_mujoco_sim`은 상위 컨트롤러가 `noah_hardware`용 코드를 단 한 줄도 고치지 않고 바로 실차로 넘어갈 수 있도록 동일한 `<joint>/stiffness`·`<joint>/damping` 인터페이스 이름을 노출해야 합니다.
* 12축 관절명(`fl_hip_aa_joint` ~ `rr_knee_fe_joint`) 및 영점(`0 rad` = 다리 수직 일직선 하향)은 [../../../contracts/icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md)를 그대로 따릅니다.

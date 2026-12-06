# `SIM_4` — MuJoCo 3.x 디지털 트윈: 파라메트릭 Xacro · `URDF → MJCF` 동기화 · 5-파라미터 플러그인 (Tier 1 레퍼런스)

이 문서는 Phase 4 디지털 트윈의 **확정 사양 단일 기준선**입니다. 단계별 절차는 [../sim/mujoco/guides/README.md](../sim/mujoco/guides/README.md)(Tier 2)를 따르고, 수치는 [contracts/icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md)와 [contracts/system_params.yaml](../contracts/system_params.yaml)에서 가져옵니다.

---

## 1. 트윈 아키텍처 (`Xacro → URDF → MJCF` 일원화)

```mermaid
flowchart TB
    YAML["contracts/system_params.yaml (기하·질량·게인 단일 진실)"] --> XACRO["noah_description: 파라메트릭 Xacro (payload:=none | arm_5dof | turret)"]
    XACRO --> URDF["URDF 출력 (check_urdf / RViz2 검증)"]
    URDF --> MJCF["변환 스크립트 -> sim/mujoco/noah_twin.xml (armature 0.00137/0.00309, R_foot=0.014)"]
    MJCF --> PLUGIN["noah_mujoco_sim: 5-파라미터 임피던스 플러그인 (dt=0.0005~0.001 s)"]
```

* **단일 소유권**: `noah_description`·`sim/mujoco/`·`noah_mujoco_sim`은 `Track 4`가 단독 소유 — `URDF ↔ MJCF` 불일치를 원천 차단합니다. 타 트랙은 CAD 메쉬(`STL/OBJ`)와 실측 질량/관성만 PR로 전달합니다.
* **무대기 원칙**: CAD 완성 전에는 캡슐/실린더/박스 원시 도형으로 검증하고, 메쉬는 나중 드롭인 교체(관절명·축·부호 불변).

## 2. 확정 물리·인터페이스 사양

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 기하 | `L1 = L2 = 0.160 m`, `d1 = 0.039 m`, `R_foot = 0.014 m` | `system_params.yaml` |
| 상부 루트 | `mount_top_front @ (+0.030, 0, +0.052) m` | `icd_ros2_interfaces.md` |
| 페이로드 옵션 | `payload:=none \| arm_5dof \| turret` | Xacro 동적 조립 |
| 반사 관성 | `armature = 0.00137 kg·m²` (Hip) / `0.00309 kg·m²` (Knee) | 물리 등가성 |
| 물리 스텝 | `dt = 0.0005 ~ 0.001 s` | 임피던스 직접 연산 주기 |
| 임피던스 법칙 | $\tau = \text{clamp}(K_p(q_d-q) + K_d(\dot{q}_d-\dot{q}) + \tau_{ff}, \pm\tau_{max})$ | 5-파라미터 인터페이스 |
| 관절명·영점 | `fl_hip_aa_joint ~ rr_knee_fe_joint`, `0 rad` = 수직 하향 | ICD §2 |
| 총질량 한도 | `payload:=none` 상태에서 `≤ 5.75 kg` | `curb_weight` |

## 3. 불변 정합 규칙 (Non-Negotiable)

1. **인터페이스 동일성**: `noah_mujoco_sim`은 `<joint>/stiffness`·`<joint>/damping` 등 인터페이스 이름을 `noah_hardware`와 완전히 동일하게 노출 — 컨트롤러 코드를 한 줄도 고치지 않고 실차 전이가 목표입니다.
2. **반사 관성 필수 누락 금지**: `armature` 미설정 시 고관절 축에서 수치 발산이 발생하므로 변환 스크립트가 자동 주입해야 합니다.
3. **질량 등가성**: 정적 지지·자유낙하 시험에서 URDF 질량 합과 MJCF 총질량이 일치해야 합니다.
4. **영점 규약**: 모든 관절 영점은 `0 rad` = 다리 수직 일직선 하향 (REP-103 부호 일치).

> [!CAUTION]
> **수작업 MJCF 편집 및 인터페이스 임의 변경 금지**: `noah_mujoco_sim`의 5-파라미터 인터페이스 이름과 `armature` (`0.00137 / 0.00309`), 토크 한계(`±3.85 / ±5.49 Nm`)는 [contracts/icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md) §2.3 및 [contracts/system_params.yaml](../contracts/system_params.yaml)에 고정되어 있습니다. 임의 변경 시 Sim-to-Real 등가성이 깨집니다.

## 4. 검증 절차

1. `check_urdf` + RViz2 — 전 `payload` 변형 오류 `0건`
2. MuJoCo XML 로드 에러 `0건` — 변환 스크립트 회귀 테스트
3. 정적 지지: 발바닥 반력 합 = 중력 (`g × 5.75 kg`), CoM 위치 URDF와 일치
4. 자유낙하: `dt`절반으로 축소 시 낙하 거리 수렴 확인
5. 12축 정적 기립 테스트 (`noah_mujoco_sim` 5-파라미터)
# 레고 설명서 4S-1: 파라메트릭 Xacro/URDF (`noah_description`) — `payload` 동적 조립

목표: `contracts/system_params.yaml` 기하로 **`noah_description`** Xacro를 구성해 `L1=L2=0.160 m`, `d1=0.039 m`, `R_foot=0.014 m`, `mount_top_front`를 연동하고, `payload:=none | arm_5dof | turret` 3변형 모두 `check_urdf`·RViz2 오류 `0건`과 총질량 `≤ 5.75 kg`을 달성합니다.

> 상위 레퍼런스: [../../../docs/SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md) (`§1~2`) · [../../../contracts/system_params.yaml](../../../contracts/system_params.yaml) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 CAD 메쉬(`STL/OBJ`)가 없어도 캡슐/실린더/박스 원시 도형 Xacro로 `check_urdf`·RViz2·총질량 검증을 즉시 완료할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md)** `§2` — 기하·페이로드·질량 한도 표
2. 👉 **[icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md)** `§2` — 12축 관절명(`fl_hip_aa_joint ~ rr_knee_fe_joint`)·영점 규약
3. 대상: `software/ros2_ws/src/noah_description/` — Xacro 트리

---

## 1단계: 핵심 원리 3가지 — 파라메트릭 기하 · 페이로드 분기 · 부호 규약

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 기하 상수 | `L1 = L2 = 0.160`, `d1 = 0.039`, `R_foot = 0.014` (m) | `system_params.yaml` |
| 상부 루트 | `mount_top_front @ (+0.030, 0, +0.052) m` | ICD |
| 페이로드 분기 | `${payload}` ∈ `none / arm_5dof / turret` — xacro `if/unless` | 동적 조립 |
| 관절 영점 | `0 rad` = 다리 수직 일직선 하향 (REP-103 부호) | ICD §2 |
| 질량 한도 | `payload:=none` 총질량 `≤ 5.75 kg` | `curb_weight` |

1. **파라메트릭 원리**: 모든 치수를 xacro 프로퍼티(`L1`, `d1`, ...)로 분리하면 YAML 갱신 한 번으로 URDF 전체가 갱신됩니다 — 하드코딩 수치는 `check_urdf`와 YAML 간 불일치의 최대 원인입니다.
2. **페이로드 분기 원리**: 상부 모듈은 루트 프레임(`mount_top_front`) 하나만 공유하고 하위 링크 트리만 갈아끼웁니다 — 보행 컨트롤러는 페이로드와 무관하게 같은 12축 인터페이스를 봅니다.
3. **원시 도형 우선 원리**: CAD 메쉬 전에는 캡슐/실린더/박스로 구성해 질량·관성만 맞추고, 메쉬는 나중 `<visual>`만 드롭인 교체합니다(`<collision>`·관절 정의 불변).

---

## 2단계: 순서대로 직접 따라 해보기

### ① Xacro 프로퍼티 블록

1. `system_params.yaml`에서 기하 값을 읽어 xacro `<xacro:property>`로 선언 (또는 로더 스크립트로 치환)
2. 본체 프레임: `408 × 140 mm` 박스 + 코너 `(±0.204, ±0.070)`에 Hip 마운트
3. 다리 링크: Hip → Thigh(`L1=0.160`) → Knee → Shank(`L2=0.160`) → 발(`R_foot=0.014` 구형)

### ② 페이로드 분기 작성

1. `${payload} == 'none'`: 상부 도킹면 플레이트만
2. `${payload} == 'arm_5dof'`: `Noah-Arm ≤ 1.05 kg` 트리
3. `${payload} == 'turret'`: 터렛 모듈 트리

### ③ 검증

```bash
check_urdf noah.urdf            # 3변형 모두 PASS
ros2 launch ... rviz2           # 조인트 슬라이더로 ROM 확인
python3 - <<'PY'                # 총질량 합산 (none 변형)
# xacro inertial mass 합이 5.75 kg 이하인지 출력
PY
```

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): `check_urdf` 및 RViz2 전 `payload` 변형 검증 오류 **`0건`**, 총질량 `≤ 5.75 kg` (`none`) 일치.
2. 검산 문제: 다리가 `0 rad` 수직 하향 자세일 때 발 구심 및 지면 접지점의 초기 Z·Y 좌표는? → 본체 원점 아래 수직 `Z`: 구심 `-(L1 + L2) = -0.320 m`, 발 패드 하단 `-(L1 + L2 + R_foot) = -(0.160 + 0.160 + 0.014) = -0.334 m` (수평 측방 `Y`는 `±(0.070 + 0.039) = ±0.109 m`) — 이 값이 초기 스폰 높이 설정의 기준입니다.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | RViz에서 다리가 위로 향함 | 회전축 부호 반전 | ICD 영점 규약(`0 rad` = 수직 하향) 재확인 |
> | 페이로드 전환 시 루트 어긋남 | `mount_top_front` 재정의 | 프로퍼티 1곳에서만 선언 |
> | 총질량 초과 | inertial 중복 선언 | 링크당 1회만, 드롭인 메쉬는 mass만 교체 |
> | `check_urdf` 실패 | xacro 미전개 | `xacro file.xacro > file.urdf` 후 검사 |
# ROS 2 Jazzy Software & Simulation Interface Contract (`icd_ros2_interfaces.md`)

본 문서는 `software/ros2_ws/src/` 아래에서 동시에 개발되는 8개 ROS 2 패키지(`Track 2B/3C-SW`, `Track 2C`, `Track 4`, `Track 5`, `Track 6-SW`)가 실물 로봇 없이도 각각 독립 빌드·검증되고 수정 없이 통합되기 위한 **소프트웨어 경계 계약**입니다.

> **환경 기준**: Ubuntu 24.04 LTS + **ROS 2 Jazzy Jalisco** + `ros2_control` + **MuJoCo 3.x** (`rmw_cyclonedds_cpp` 권장, Raspberry Pi 5 탑재 시 커스텀 `PREEMPT_RT` 커널 적용).
> **스타터 키트 분리**: `software/leg_controller/`는 Phase 1C 학습자용 자가 채점 영역이므로 ROS 2 패키지는 절대 이에 런타임 의존하지 않습니다.

---

## 1. 좌표계 (`REP-103`) · 표준 관절명 · 영점(`0 rad`) 정의

* **기준 좌표계**: `+X` 전방(Forward), `+Y` 좌측(Left), `+Z` 상방(Up), 오른손 법칙(Right-Hand Rule).
* **12축 표준 관절명**:
  * `FL`: `fl_hip_aa_joint`, `fl_hip_fe_joint`, `fl_knee_fe_joint`
  * `FR`: `fr_hip_aa_joint`, `fr_hip_fe_joint`, `fr_knee_fe_joint`
  * `RL`: `rl_hip_aa_joint`, `rl_hip_fe_joint`, `rl_knee_fe_joint`
  * `RR`: `rr_hip_aa_joint`, `rr_hip_fe_joint`, `rr_knee_fe_joint`
* **관절 축 및 `0 rad` 정의** (`contracts/system_params.yaml` 동기화):
  * `*_hip_aa_joint`: 회전축 `+X`, `0 rad` = 다리 평면 수직 하향(`-Z`). 오른손 법칙에 따라 좌측 다리 외전은 `+`, 우측 다리 외전은 `-`입니다.
  * `*_hip_fe_joint`: 회전축 `+Y`, `0 rad` = 허벅지가 `-Z` 수직 하향.
  * `*_knee_fe_joint`: 회전축 `+Y`, `0 rad` = 정강이가 허벅지와 일직선(`-Z`), 무릎 굽힘 방향이 음수(`-155° ~ -25°`). **모든 상위 컨트롤러는 `10.5:1` 최종 무릎 조인트 공간(`rad`, `Nm`)만 사용**하며 `1.5:1` 벨트 스케일링은 `noah_hardware` 내부에서 처리합니다.

---

## 2. 커스텀 5-파라미터 `ros2_control` & MuJoCo 플러그인 계약

표준 `ros2_control`은 `kp, kd` 게인 인터페이스를 기본 제공하지 않으므로, 실물(`noah_hardware`)과 시뮬레이터(`noah_mujoco_sim`) 모두 아래 **동일한 5-파라미터 인터페이스 이름**을 노출해야 합니다.

### 2.1 Command Interfaces (per QDD joint)
| 인터페이스 이름 | 단위 | 기본 안전 초기화값 | 설명 |
| :--- | :---: | :---: | :--- |
| `<joint>/position` | `rad` | 현재 측정 위치 (`Bumpless`) | 목표 위치 $q_{\text{des}}$ |
| `<joint>/velocity` | `rad/s` | `0.0` | 목표 각속도 $\dot{q}_{\text{des}}$ |
| `<joint>/effort` | `Nm` | `0.0` | 피드포워드 토크 $\tau_{\text{ff}}$ |
| `<joint>/stiffness` | `Nm/rad` | `0.0` | 임피던스 비례 게인 $K_p$ |
| `<joint>/damping` | `Nm·s/rad` | `0.35` *(패시브 댐핑)* | 임피던스 미분 게인 $K_d$ |

### 2.2 State Interfaces (per QDD joint)
* `<joint>/position` (`rad`), `<joint>/velocity` (`rad/s`), `<joint>/effort` (`Nm`)
* 헬스 텔레메트리: `<joint>/vbus_voltage` (`V`), `<joint>/mosfet_temp` (`°C`), `<joint>/fault_code` (`uint8` → `double` 캐스팅)

### 2.3 `noah_mujoco_sim` 물리 연산 일치 조건
* `noah_mujoco_sim` 플러그인은 매 물리 스텝(`dt = 0.0005 s` 또는 `0.001 s`)마다 다음 임피던스 법칙과 토크 클램프를 직접 계산하여 MuJoCo 액추에이터 `ctrl`에 인가하고, MJCF `<joint armature="..."/>`에 `system_params.yaml`의 반사 관성(`0.00137` / `0.00309 kg·m²`)을 반영합니다:
  $$\tau = \text{clamp}\big(K_p (q_{\text{des}} - q) + K_d (\dot{q}_{\text{des}} - \dot{q}) + \tau_{\text{ff}},\; -\tau_{\max},\; +\tau_{\max}\big)$$

---

## 3. 표준 TF 트리 · 토픽 · 패키지 단일 소유권

### 3.1 표준 TF 트리
`map` → `odom` (`noah_state_estimator` 발행) → `base_link` (몸통 기하 중심) →
* 4개 다리 체인 (`fl_hip_aa_link` → `fl_thigh_link` → `fl_calf_link` → `fl_foot_link`, 구심 기준)
* `imu_link` (`ICM-42688-P` 장착 위치)
* `front_camera_link` (`xyz = +0.270, 0.0, +0.018 m` 전방 `150 mm` `1515` 붐 `OAK-D Lite` 뎁스 카메라)
* **`mount_top_front`** (`xyz = +0.030, 0.0, +0.052 m` — `ModPort-B`, `payload:=arm_5dof` 등 상부 모듈 루트 프레임)

### 3.2 상위 제어 표준 토픽
* `/cmd_vel` (`geometry_msgs/msg/TwistStamped`, `50 Hz`, `RELIABLE`): `noah_perception_nav` 또는 텔레옵 → `noah_locomotion`
* `/body_pose_cmd` (`geometry_msgs/msg/PoseStamped`, `50 Hz`): 기립 높이·Roll/Pitch/Yaw 명령 및 `noah_manipulation`의 전신 피치 역보상 오프셋 입력
* `/imu/data_raw` (`sensor_msgs/msg/Imu`, `1000 Hz`, `BEST_EFFORT`): SPI IMU 드라이버 → `noah_state_estimator`

### 3.3 병렬 충돌 방지를 위한 패키지 단일 소유권 규칙
1. **`noah_description` 및 `sim/mujoco/`**: **Track 4**가 단일 소유하며, `Xacro → URDF → MJCF` 변환 스크립트로 일원화합니다. 타 트랙(`1B, 2-CAD, 3-CAD, 6-CAD`)은 완성된 `STL/OBJ` 메쉬와 실측 질량/관성값만 PR로 전달합니다.
2. **`noah_hardware` 내장 `vcan` 데몬**: **Track 2B/3C-SW**는 `software/leg_controller/virtual_actuator.py`를 참조하지 않고 `noah_hardware/test/` 내부에 독립 멀티노드 `vcan0~vcan4` 응답기를 두어 단독 CI를 수행합니다.
3. **상부 모듈 서보 분리**: `can4` QDD 관절은 `noah_hardware`(`NoahCanHardware`)가 담당하고, `AUX_USB` 시리얼 손목 서보(`STS3215`/`Dynamixel`)는 **Track 6**의 `noah_manipulation`(`NoahWristServoHardware`)이 독립 `SystemInterface`로 소유합니다.

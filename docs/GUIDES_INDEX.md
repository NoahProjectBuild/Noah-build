# Noah 전 Phase (0~6) 통합 가이드 허브 (`GUIDES_INDEX`)

이 문서는 **Noah 12-DOF QDD 4족보행 로봇 & 상판 모듈러 매니퓰레이션 플랫폼**의 **Phase 0(사양/ICD)부터 Phase 6(로봇팔)까지** 전 단계를 관통하는 **2계층(2-Tier) 가이드 통합 목차**입니다.

> 기준 사양서: [MASTER_PLAN.md](MASTER_PLAN.md) · [ROADMAP.md](ROADMAP.md) · [../contracts/system_params.yaml](../contracts/system_params.yaml) · 집필 표준: [GUIDE_AUTHORING_TEMPLATE.md](GUIDE_AUTHORING_TEMPLATE.md)

---

## 1. 2계층 가이드 아키텍처 & 무대기 병렬 개발 구조

기존 `Phase 1A`와 `Phase 1C`에서 검증된 구조를 전 Phase에 동일하게 적용합니다.

| 계층 | 위치 | 역할 | 주요 독자 |
| :--- | :--- | :--- | :--- |
| **Tier 1 (기술 레퍼런스 · ICD)** | [docs/](ROADMAP.md) · [contracts/](../contracts/README.md) | 시스템 사양, 물리 수식, 핀맵/볼트원 불변식, 안전 정책, 전체 아키텍처 | 설계 리뷰어, 트랙 간 인터페이스 조율자 |
| **Tier 2 (`레고 설명서` · 트랙 허브)** | `<track>/guides/README.md` + `GUIDE_*.md` | 준비물/스텁 → 핵심 수식·원리 → 단계별 실습(`___` 빈칸 / CAD / PCB / ROS 2) → 정량 자가 검증(DoD) | 직접 설계·제작·코딩에 참여하는 공동 개발자 및 기여자 |
| **Tier 2 Interactive (`CadLearning` 오버레이)** | [cad/cadpilot/README.md](../cad/cadpilot/README.md) + `<track>/cadpilot/*.json` | Fusion 360 화면 위 `≤ 55자` 코칭·툴바/3D 마커·`Alt+G` 실루엣·`[시범]` 1클릭 생성(14모듈 112스텝, 16~22분/모듈) | Fusion 360 입문자 및 빠르게 기구 파트를 완주하려는 작업자 |

### 선행 하드웨어 대기 없는 병렬 착수 (`Zero-Wait` 스텁)

모든 트랙은 [contracts/README.md](../contracts/README.md)의 경계 계약과 독립 스텁을 기준으로 **선행 Phase 완성 전에도 즉시 시작**할 수 있습니다.

* **기구 CAD (`Track 1B/2-CAD/3-CAD/6-CAD`)**: [cad/envelopes/](../cad/envelopes/README.md)의 `Ø85×50 mm` 액추에이터 더미·`80×80 mm` `ModPort` 더미 및 H2D 공차 쿠폰 기준 사용 · **전 트랙 CadPilot Overlay (14모듈)**: [cad/cadpilot/README.md](../cad/cadpilot/README.md)
* **ROS 2 하드웨어 브릿지 (`Track 2B/3C-SW`)**: [noah_hardware](../software/ros2_ws/src/noah_hardware/README.md) 내부 독립 `vcan0~vcan4` 멀티노드 응답 데몬 사용 *(스타터 키트 `software/leg_controller/` 비의존)*
* **시뮬레이션·보행·상태추정 (`Track 2C/3C/4`)**: [sim/mujoco/](../sim/mujoco/README.md) 파라메트릭 캡슐/박스 Xacro·MJCF 및 5-파라미터 `noah_mujoco_sim` 플러그인 사용
* **비전 자율주행 (`Track 5`)**: [noah_perception_nav](../software/ros2_ws/src/noah_perception_nav/README.md) 내장 Mock `odom → base_link` 퍼블리셔 및 가상 뎁스 카메라 사용
* **상판 로봇팔 (`Track 6`)**: 책상 클램프용 `80×80 mm` `Noah-ModPort` 테스트 플레이트(`40×40 mm M4`, `2× Ø5` 핀) + `AUX_XT30` 24V 벤치 전원 사용

---

## 2. Phase 0 ~ Phase 6 전 단계 가이드 매트릭스

| Phase / 트랙 | Tier 1 기준 문서 (`docs/` · `contracts/`) | Tier 2 레고 설명서 허브 (`guides/`) | 현재 상태 | 핵심 정량 합격 게이트 (DoD) |
| :--- | :--- | :--- | :---: | :--- |
| **Phase 0**<br>사양 · ICD · 개발환경 | [MASTER_PLAN.md](MASTER_PLAN.md)<br>[ROADMAP.md](ROADMAP.md)<br>[BOM_PHASE1_LEG.md](BOM_PHASE1_LEG.md)<br>[contracts/](../contracts/README.md) | [docs/guides_phase0/README.md](guides_phase0/README.md) | **가이드 완료 (0A~0C)** | 2-레포(`Template/Org Fork`) 및 `Public-First` PR 루틴 검증, 4종 ICD 간섭 `0건`, 개발툴 체인 설치 |
| **Phase 1A**<br>`Ø54 mm` 4층 FOC PCB | [HARDWARE_1A_ACTUATOR_PCB.md](HARDWARE_1A_ACTUATOR_PCB.md)<br>[EASYEDA_AI_AUTOMATION.md](EASYEDA_AI_AUTOMATION.md)<br>[ORDER_GUIDE_JLCPCB.md](../hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md) | [hardware/easyeda/README.md](../hardware/easyeda/README.md)<br>*(1A1~1A5 본문 완비)* | **완료** | 라이브 DRC `0건`, LCSC 누락 `0건`, `VREF_DIV=1`(`0x0243`), Gerber/BOM/CPL 패키징 |
| **Phase 1B**<br>`7.0:1` 헤링본 QDD 기구 | [icd_mechanical.md](../contracts/icd_mechanical.md) (`§1`)<br>[cad/phase1b_actuator/](../cad/phase1b_actuator/README.md)<br>[MECHANICAL_1B_ACTUATOR.md](MECHANICAL_1B_ACTUATOR.md) | [cad/phase1b_actuator/guides/README.md](../cad/phase1b_actuator/guides/README.md)<br>[CadPilot Overlay 4모듈](../cad/phase1b_actuator/cadpilot/README.md) *(초보자 추천)* | **완료 (1B1~1B4)** | 단품 `≤ 275 g`, 외곽 `Ø85.0×50.0 mm`, 역구동 마찰 `≤ 0.25 Nm`, 백래시 `≤ 0.5°`, `MT6701` 에어갭 `0.8±0.3 mm` |
| **Phase 1C**<br>ESP32-S3 펌웨어 · 벤치 | [FIRMWARE_1C_ACTUATOR.md](FIRMWARE_1C_ACTUATOR.md)<br>[icd_electrical_can.md](../contracts/icd_electrical_can.md) (`§4`) | [firmware/actuator_esp32s3/guides/README.md](../firmware/actuator_esp32s3/guides/README.md)<br>*(1C-0~1C-7 전권 완비)* | **가이드 완료** | `grade.ps1 0/all/pio` & `pytest` PASS, `1 kHz` CAN 손실 `< 0.05%`, `10 A` 5분 `< 75 °C`, 워치독 `200 ms` |
| **Phase 2-CAD**<br>3-DOF 다리 · 수직 지그 | [icd_mechanical.md](../contracts/icd_mechanical.md) (`§2`)<br>[cad/phase2_leg_jig/](../cad/phase2_leg_jig/README.md) | [cad/phase2_leg_jig/guides/README.md](../cad/phase2_leg_jig/guides/README.md)<br>[CadPilot Overlay 3모듈](../cad/phase2_leg_jig/cadpilot/README.md) | **가이드 완료 (2A1~2A3)** | `d1=39.0`, `L1=L2=160 mm` (`Calf-2`), `HTD-3M 405-3M` + `20T:30T`(`10.5:1`), `MGN12H 500 mm` 지그 전 ROM 간섭 `0건` |
| **Phase 2B/3C-SW**<br>`noah_hardware` CAN | [icd_electrical_can.md](../contracts/icd_electrical_can.md)<br>[icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md) | [noah_hardware/guides/README.md](../software/ros2_ws/src/noah_hardware/guides/README.md) | **가이드 완료 (2B1~2B3)** | 5-파라미터 `ros2_control`, 무릎 `1.5:1` 호스트 스케일링, `vcan0~4` `1 kHz` 지터 `< 0.25 ms` |
| **Phase 2C**<br>`noah_leg_controllers` | [icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md)<br>[noah_leg_controllers/](../software/ros2_ws/src/noah_leg_controllers/README.md) | [noah_leg_controllers/guides/README.md](../software/ros2_ws/src/noah_leg_controllers/guides/README.md) | **가이드 완료 (2C1~2C3)** | 하드스톱 호밍 `≤ ±0.5°`, `2.5 kg` 스쿼트 50회 무손상, `10 cm` 낙하 착지 & 지그 점프 이륙 |
| **Phase 3-HW**<br>6S 안전 PDB · 브레이크 초퍼 | [icd_electrical_can.md](../contracts/icd_electrical_can.md) (`§2`)<br>[SECURITY.md](../SECURITY.md)<br>[HARDWARE_3_SAFETY_PDB.md](HARDWARE_3_SAFETY_PDB.md) | [hardware/pdb_estop_3/guides/README.md](../hardware/pdb_estop_3/guides/README.md) | **가이드 완료** | `45 A` 퓨즈, 듀얼 `5.1V/5A + 5.0V/3A` 강하 `< 2%`, E-Stop 시 `>28.5V` 초퍼 작동 `VBUS < 30.5 V`, DRC `0건` |
| **Phase 3-CAD**<br>12-DOF 몸통 · `ModPort` | [icd_mechanical.md](../contracts/icd_mechanical.md) (`§2~3`)<br>[cad/phase3_chassis/](../cad/phase3_chassis/README.md) | [cad/phase3_chassis/guides/README.md](../cad/phase3_chassis/guides/README.md)<br>[CadPilot Overlay 3모듈](../cad/phase3_chassis/cadpilot/README.md) | **가이드 완료** | `408×140 mm` (`1515` 케이지), 배터리 레일 `±32 mm`, `ModPort-B` `40×40 M4 ≤6 mm`, `OAK-D` 시야각·내부 전장 간섭 `0건` |
| **Phase 3C/4A**<br>RPi 5 `RT` · 상태추정 · 본체통합 | [icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md)<br>[noah_state_estimator/](../software/ros2_ws/src/noah_state_estimator/README.md) | [noah_state_estimator/guides/README.md](../software/ros2_ws/src/noah_state_estimator/guides/README.md) | **가이드 완료** | 본체 총중량 `≤ 5.75 kg`, 12축 `can0~3` `1 kHz` 지터 `< 0.25 ms`, `1 kHz` IMU 융합 `odom`, 실차 E-Stop `< 30.5 V` |
| **Phase 4-Sim**<br>URDF/Xacro · MuJoCo 트윈 | [icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md) (`§2.3`)<br>[sim/mujoco/](../sim/mujoco/README.md)<br>[SIM_4_MUJOCO_TWIN.md](SIM_4_MUJOCO_TWIN.md) | [sim/mujoco/guides/README.md](../sim/mujoco/guides/README.md) | **가이드 완료** | `payload:=none\|arm_5dof\|turret` Xacro, `URDF→MJCF` 반사관성(`0.00137/0.00309`), 5-파라미터 플러그인 등가성 |
| **Phase 4A~4C**<br>자세 · VMC Trot · ONNX RL | [icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md)<br>[noah_locomotion/](../software/ros2_ws/src/noah_locomotion/README.md) | [noah_locomotion/guides/README.md](../software/ros2_ws/src/noah_locomotion/guides/README.md) | **가이드 완료** | 평지 `≥ 0.6 m/s`, `1.0 kg` 탑재 `≥ 0.35 m/s`, 측면 푸시 복원, `21700 4500 mAh` 15분 열 디레이팅 미진입 |
| **Phase 5**<br>비전 자율주행 (`OAK-D`) | [icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md) (`§3`)<br>[noah_perception_nav/](../software/ros2_ws/src/noah_perception_nav/README.md) | [noah_perception_nav/guides/README.md](../software/ros2_ws/src/noah_perception_nav/guides/README.md) | **가이드 완료** | `≥ 15 FPS` 지형 높이맵 + `1 kHz` 제어 동시 구동(스로틀링 `0회`), 전방 `≥ 0.4 m` 정지/우회, 실내 `20 m` 무충돌 완주 |
| **Phase 6-CAD**<br>`Noah-Arm` · `SO-101` 어댑터 | [icd_mechanical.md](../contracts/icd_mechanical.md) (`§3`)<br>[cad/modules/](../cad/modules/README.md) | [cad/modules/guides/README.md](../cad/modules/guides/README.md)<br>[CadPilot Overlay 3모듈](../cad/modules/cadpilot/README.md) | **가이드 완료** | `Noah-Arm ≤ 1.05 kg`(상부 총계 `≤ 1.15 kg`), `24V→7.4/12V` 로컬 벅, `AUX_XT30` Cold-Swap, `M4 ≤ 6.0 mm` |
| **Phase 6-SW**<br>`MoveIt 2` · 전신 피치 협조 | [icd_ros2_interfaces.md](../contracts/icd_ros2_interfaces.md)<br>[noah_manipulation/](../software/ros2_ws/src/noah_manipulation/README.md) | [noah_manipulation/guides/README.md](../software/ros2_ws/src/noah_manipulation/guides/README.md) | **가이드 완료** | `NoahWristServoHardware`(`AUX_USB`), 수납 보행 `≤ 6.90 kg`, 4발 지지 최대 신전 `300 g` 파지 피치 오차 `≤ ±3°` |

---

## 3. 전 단계 개별 가이드 수록 목록 (`Wave 1 ~ Wave 5` 완비)

모든 본문 가이드는 [GUIDE_AUTHORING_TEMPLATE.md](GUIDE_AUTHORING_TEMPLATE.md)와 [../contracts/system_params.yaml](../contracts/system_params.yaml) (`v2.4.0`)을 기준으로 작성되었으며, 실물·시뮬레이션 검증 피드백을 반영해 상시 보완합니다.

### Wave 1 — 기초 워크플로우 · 액추에이터 기구 · 1C 브링업 보완 *(완료)*
* **Phase 0**: [GUIDE_0A_REPO_WORKFLOW.md](guides_phase0/GUIDE_0A_REPO_WORKFLOW.md), [GUIDE_0B_ICD_CONTRACTS.md](guides_phase0/GUIDE_0B_ICD_CONTRACTS.md), [GUIDE_0C_DEV_ENV_AND_BOM.md](guides_phase0/GUIDE_0C_DEV_ENV_AND_BOM.md)
* **Phase 1B**: Tier 1 [MECHANICAL_1B_ACTUATOR.md](MECHANICAL_1B_ACTUATOR.md) · Tier 2 [GUIDE_1B1_MOTOR_AND_COUPON.md](../cad/phase1b_actuator/guides/GUIDE_1B1_MOTOR_AND_COUPON.md), [GUIDE_1B2_HERRINGBONE_GEAR.md](../cad/phase1b_actuator/guides/GUIDE_1B2_HERRINGBONE_GEAR.md), [GUIDE_1B3_CARRIER_AND_HUB.md](../cad/phase1b_actuator/guides/GUIDE_1B3_CARRIER_AND_HUB.md), [GUIDE_1B4_PCB_COVER_AND_QA.md](../cad/phase1b_actuator/guides/GUIDE_1B4_PCB_COVER_AND_QA.md) · [CadPilot Overlay 4모듈](../cad/phase1b_actuator/cadpilot/README.md) · [Fusion 360 기어 스크립트](../cad/phase1b_actuator/scripts/generate_noah_herringbone_gears.py)
* **Phase 1C 확장**: [GUIDE_1C0_INFRA_PATCH.md](../firmware/actuator_esp32s3/guides/GUIDE_1C0_INFRA_PATCH.md), [GUIDE_1C7_HARDWARE_BRINGUP.md](../firmware/actuator_esp32s3/guides/GUIDE_1C7_HARDWARE_BRINGUP.md)

### Wave 2 — Phase 2 (3-DOF 다리 · 수직 지그 · SocketCAN · 호밍/점프) *(완료)*
* **Track 2-CAD**: [GUIDE_2A1_HIP_AND_LINKS.md](../cad/phase2_leg_jig/guides/GUIDE_2A1_HIP_AND_LINKS.md), [GUIDE_2A2_KNEE_BELT_AND_STOPS.md](../cad/phase2_leg_jig/guides/GUIDE_2A2_KNEE_BELT_AND_STOPS.md), [GUIDE_2A3_VERTICAL_JIG.md](../cad/phase2_leg_jig/guides/GUIDE_2A3_VERTICAL_JIG.md)
* **Track 2B/3C-SW**: [GUIDE_2B1_VCAN_MOCK_DAEMON.md](../software/ros2_ws/src/noah_hardware/guides/GUIDE_2B1_VCAN_MOCK_DAEMON.md), [GUIDE_2B2_SYSTEM_INTERFACE_5PARAM.md](../software/ros2_ws/src/noah_hardware/guides/GUIDE_2B2_SYSTEM_INTERFACE_5PARAM.md), [GUIDE_2B3_1KHZ_PIPELINE_AND_SAFETY.md](../software/ros2_ws/src/noah_hardware/guides/GUIDE_2B3_1KHZ_PIPELINE_AND_SAFETY.md)
* **Track 2C**: [GUIDE_2C1_HARDSTOP_HOMING.md](../software/ros2_ws/src/noah_leg_controllers/guides/GUIDE_2C1_HARDSTOP_HOMING.md), [GUIDE_2C2_ANALYTICAL_FK_IK_JACOBIAN.md](../software/ros2_ws/src/noah_leg_controllers/guides/GUIDE_2C2_ANALYTICAL_FK_IK_JACOBIAN.md), [GUIDE_2C3_SQUAT_DROP_AND_JUMP.md](../software/ros2_ws/src/noah_leg_controllers/guides/GUIDE_2C3_SQUAT_DROP_AND_JUMP.md)

### Wave 3 — Phase 3 (안전 PDB · 12-DOF 섀시 · RPi 5 `PREEMPT_RT` · 상태추정) *(완료)*
* **Track 3-HW**: Tier 1 [HARDWARE_3_SAFETY_PDB.md](HARDWARE_3_SAFETY_PDB.md) · Tier 2 [GUIDE_3A1_INPUT_PRECHARGE_FUSE.md](../hardware/pdb_estop_3/guides/GUIDE_3A1_INPUT_PRECHARGE_FUSE.md), [GUIDE_3A2_ESTOP_BRAKE_CHOPPER.md](../hardware/pdb_estop_3/guides/GUIDE_3A2_ESTOP_BRAKE_CHOPPER.md), [GUIDE_3A3_DUAL_5V_BUCK.md](../hardware/pdb_estop_3/guides/GUIDE_3A3_DUAL_5V_BUCK.md), [GUIDE_3A4_BRANCHES_MODPORT_AND_TEST.md](../hardware/pdb_estop_3/guides/GUIDE_3A4_BRANCHES_MODPORT_AND_TEST.md)
* **Track 3-CAD**: [GUIDE_3B1_CHASSIS_BULKHEADS.md](../cad/phase3_chassis/guides/GUIDE_3B1_CHASSIS_BULKHEADS.md), [GUIDE_3B2_BATTERY_RAIL_AND_AVIONICS.md](../cad/phase3_chassis/guides/GUIDE_3B2_BATTERY_RAIL_AND_AVIONICS.md), [GUIDE_3B3_MODPORT_AND_CAMERA_MOUNT.md](../cad/phase3_chassis/guides/GUIDE_3B3_MODPORT_AND_CAMERA_MOUNT.md)
* **Track 3C/4A**: [GUIDE_3C1_RPI5_RT_AND_5CAN.md](../software/ros2_ws/src/noah_state_estimator/guides/GUIDE_3C1_RPI5_RT_AND_5CAN.md), [GUIDE_3C2_IMU_CONTACT_ESTIMATOR.md](../software/ros2_ws/src/noah_state_estimator/guides/GUIDE_3C2_IMU_CONTACT_ESTIMATOR.md), [GUIDE_3C3_FULL_BODY_INTEGRATION_TEST.md](../software/ros2_ws/src/noah_state_estimator/guides/GUIDE_3C3_FULL_BODY_INTEGRATION_TEST.md)

### Wave 4 — Phase 4 (MuJoCo 3.x 디지털 트윈 · 보행 제어 · ONNX RL) *(완료)*
* **Track 4-Sim**: Tier 1 [SIM_4_MUJOCO_TWIN.md](SIM_4_MUJOCO_TWIN.md) · Tier 2 [GUIDE_4S1_PARAMETRIC_XACRO.md](../sim/mujoco/guides/GUIDE_4S1_PARAMETRIC_XACRO.md), [GUIDE_4S2_URDF_TO_MJCF_SYNC.md](../sim/mujoco/guides/GUIDE_4S2_URDF_TO_MJCF_SYNC.md), [GUIDE_4S3_MUJOCO_5PARAM_PLUGIN.md](../sim/mujoco/guides/GUIDE_4S3_MUJOCO_5PARAM_PLUGIN.md)
* **Track 4A~4C**: [GUIDE_4A_STAND_AND_POSE_CONTROL.md](../software/ros2_ws/src/noah_locomotion/guides/GUIDE_4A_STAND_AND_POSE_CONTROL.md), [GUIDE_4B_RAIBERT_VMC_TROT.md](../software/ros2_ws/src/noah_locomotion/guides/GUIDE_4B_RAIBERT_VMC_TROT.md), [GUIDE_4C_ONNX_RL_SIM2REAL.md](../software/ros2_ws/src/noah_locomotion/guides/GUIDE_4C_ONNX_RL_SIM2REAL.md)

### Wave 5 — Phase 5 & Phase 6 (비전 자율주행 · `Noah-ModPort` 매니퓰레이션) *(완료)*
* **Track 5**: [GUIDE_5A_DEPTH_CAMERA_AND_CALIB.md](../software/ros2_ws/src/noah_perception_nav/guides/GUIDE_5A_DEPTH_CAMERA_AND_CALIB.md), [GUIDE_5B_ELEVATION_AND_COSTMAP.md](../software/ros2_ws/src/noah_perception_nav/guides/GUIDE_5B_ELEVATION_AND_COSTMAP.md), [GUIDE_5C_OBSTACLE_AVOIDANCE_AND_NAV.md](../software/ros2_ws/src/noah_perception_nav/guides/GUIDE_5C_OBSTACLE_AVOIDANCE_AND_NAV.md)
* **Track 6-CAD**: [GUIDE_6A1_NOAH_ARM_5DOF_CAD.md](../cad/modules/guides/GUIDE_6A1_NOAH_ARM_5DOF_CAD.md), [GUIDE_6A2_LOCAL_BUCK_AND_COLDSWAP.md](../cad/modules/guides/GUIDE_6A2_LOCAL_BUCK_AND_COLDSWAP.md), [GUIDE_6A3_SO101_MODPORT_ADAPTER.md](../cad/modules/guides/GUIDE_6A3_SO101_MODPORT_ADAPTER.md)
* **Track 6-SW**: [GUIDE_6B1_WRIST_SERVO_HARDWARE.md](../software/ros2_ws/src/noah_manipulation/guides/GUIDE_6B1_WRIST_SERVO_HARDWARE.md), [GUIDE_6B2_MOVEIT2_MODPORT_INTEGRATION.md](../software/ros2_ws/src/noah_manipulation/guides/GUIDE_6B2_MOVEIT2_MODPORT_INTEGRATION.md), [GUIDE_6B3_WHOLE_BODY_PITCH_SYNC.md](../software/ros2_ws/src/noah_manipulation/guides/GUIDE_6B3_WHOLE_BODY_PITCH_SYNC.md)

---

## 4. 가이드 기여 및 업스트림 PR 규칙

* 포크/템플릿 제작 레포에서 Phase 0~6+ 가이드를 새로 작성하거나 트러블슈팅을 보완하면, [../AGENTS.md](../AGENTS.md) §2 및 [../CONTRIBUTING.md](../CONTRIBUTING.md) §2에 따라 **학습용 `TODO`/`___` 빈칸 풀이 답안을 제외하고 메인 레포(`srain0626/Noah` `main`)에 PR을 올려 공동 프로젝트에 기여**합니다.
* 가이드 작성 전 반드시 [GUIDE_AUTHORING_TEMPLATE.md](GUIDE_AUTHORING_TEMPLATE.md)의 상대 경로 링크 검증 및 수치 일치 체크리스트를 통과해야 합니다.

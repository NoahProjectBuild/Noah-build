# Noah ROS 2 Jazzy Workspace (`software/ros2_ws/`)

Phase 2(3-DOF 다리)부터 Phase 6(모듈형 로봇팔 모바일 매니퓰레이션)까지의 모든 호스트 제어, 시뮬레이션, 상태 추정, 비전 자율주행 소프트웨어를 수용하는 **ROS 2 Jazzy Jalisco (`Ubuntu 24.04 LTS`)** 표준 워크스페이스입니다.

* **경계 계약**: [../../contracts/icd_ros2_interfaces.md](../../contracts/icd_ros2_interfaces.md), [../../contracts/system_params.yaml](../../contracts/system_params.yaml)
* **스타터 키트 분리**: 단품 액추에이터 학습용 [../leg_controller/bench_cli.py](../leg_controller/bench_cli.py) (`Phase 1C-6`)와는 독립적으로 운영됩니다.
* **전 Phase 가이드 허브**: [../../docs/GUIDES_INDEX.md](../../docs/GUIDES_INDEX.md)

## 패키지 구성 및 병렬 트랙 소유권

| 패키지 | 소유 트랙 | 역할 요약 | 레고 설명서 목차 |
| :--- | :---: | :--- | :--- |
| [src/noah_description/](src/noah_description/README.md) | `Track 4` | 모듈형 Xacro/URDF(`payload:=none \| arm_5dof`) 및 `URDF → MJCF` 동기화 | [sim/mujoco/guides/](../../sim/mujoco/guides/README.md) |
| [src/noah_hardware/](src/noah_hardware/README.md) | `Track 2B/3C-SW` | `can0~can4` `1 kHz` 5-파라미터 `ros2_control` 드라이버 + 독립 `vcan` 데몬 | [guides/](src/noah_hardware/guides/README.md) |
| [src/noah_mujoco_sim/](src/noah_mujoco_sim/README.md) | `Track 4` | MuJoCo 3.x 커스텀 5-파라미터 MIT 임피던스 `ros2_control` 브릿지 | [sim/mujoco/guides/](../../sim/mujoco/guides/README.md) |
| [src/noah_leg_controllers/](src/noah_leg_controllers/README.md) | `Track 2C` | LPF 하드스톱 호밍, 3-DOF 해석적 FK/IK, 수직 지그 임피던스·점프 제어 | [guides/](src/noah_leg_controllers/guides/README.md) |
| [src/noah_state_estimator/](src/noah_state_estimator/README.md) | `Track 3C/4A` | `1 kHz` SPI IMU + 다리 운동학/접촉 확률 융합 상태 추정기 | [guides/](src/noah_state_estimator/guides/README.md) |
| [src/noah_locomotion/](src/noah_locomotion/README.md) | `Track 4A~4C` | 기립/6-DOF 자세 제어, Raibert/VMC Trot, `ONNX Runtime` RL 보행 제어 | [guides/](src/noah_locomotion/guides/README.md) |
| [src/noah_perception_nav/](src/noah_perception_nav/README.md) | `Track 5` | `OAK-D Lite`/`D435i` 지형 높이맵, 장애물 회피, 웨이포인트/사람 추종 | [guides/](src/noah_perception_nav/guides/README.md) |
| [src/noah_manipulation/](src/noah_manipulation/README.md) | `Track 6-SW` | `AUX_USB` 손목 서보 드라이버, `MoveIt 2`, 몸통-팔 전신 피치 협조 제어 | [guides/](src/noah_manipulation/guides/README.md) |

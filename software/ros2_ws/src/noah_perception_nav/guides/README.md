# 레고 설명서 5 (`Track 5`): 스테레오 뎁스 지형 높이맵 & 실내 자율주행 가이드

목표: 전방 `Cam-B` `150 mm 1515` 붐(`front_camera_link`, `(+0.270, 0.0, +0.018) m`)의 **`OAK-D Lite` / `RealSense D435i`** 로부터 `≥ 15 FPS` 지형 높이맵·장애물 코스트맵을 생성하고, RPi 5 온보드 `1 kHz` 보행 제어와 공존하면서 **전방 `≥ 0.4 m` 정지/우회 및 실내 `20 m` 무충돌 자율주행**을 구현합니다.

> 상위 경계 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§3`) · [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) (`§2.3`) · 패키지 개요: [../README.md](../README.md) · 통합 허브: [../../../../../docs/GUIDES_INDEX.md](../../../../../docs/GUIDES_INDEX.md)

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **독립 Mock 스텁**: 실물 본체나 `noah_state_estimator`가 없더라도 패키지 내장 **Mock `odom → base_link` 퍼블리셔** 또는 MuJoCo 가상 뎁스 카메라 토픽만으로 높이맵과 회피 플래너(`/cmd_vel`)를 단독 테스트할 수 있습니다.
2. **전원·시야각 확인**: 카메라는 `pdb_estop_3` **`Rail B (5.0 V / 3.0 A)` 외부 전원형 USB 3.0 허브**에 연결하며, 상판 `ModPort` 모듈 장착 시에도 전방 `±38°` 시야각이 가리지 않는지 확인합니다.
3. **CPU 코어 격리**: RPi 5에서 비전 추론이 `1 kHz` 실시간 제어 루프에 지터를 주지 않도록 CPU affinity/우선순위를 분리합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 모듈 (`noah_perception_nav`) | 이번 단계에서 익히는 핵심 기술 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **5A** | [GUIDE_5A_DEPTH_CAMERA_AND_CALIB.md](GUIDE_5A_DEPTH_CAMERA_AND_CALIB.md) | `launch/camera.launch.py` · `config/` | 전원형 USB 3.0 허브 연결(`OAK-D Lite` / `D435i`), `front_camera_link` 정적/동적 TF 캘리브레이션, MuJoCo 가상 카메라 전환 | 포인트클라우드 `≥ 15 FPS` 안정 수신, `RPi 5` USB 과전류 경고 `0건` |
| **5B** | [GUIDE_5B_ELEVATION_AND_COSTMAP.md](GUIDE_5B_ELEVATION_AND_COSTMAP.md) | `src/elevation_map_node.cpp` | 다운샘플링·지면 법선 분리, 로컬 2.5D 지형 높이맵(계단/단차) 및 동적 장애물 2D 코스트맵 생성 | `≥ 15 FPS` 실시간 갱신, 정적 장애물 거리 오차 허용 범위 내 수렴 |
| **5C** | [GUIDE_5C_OBSTACLE_AVOIDANCE_AND_NAV.md](GUIDE_5C_OBSTACLE_AVOIDANCE_AND_NAV.md) | `src/local_planner_node.cpp` | 장애물 정지/우회·웨이포인트·사람 추종(`/cmd_vel` `50 Hz` `RELIABLE`), `taskset`/RT 코어 분리 | 전방 장애물 **`≥ 0.4 m` 전 정지/우회**, 온보드 **`≥ 15 FPS` + `1 kHz` 제어** 스로틀링 `0회`, 실내 **`20 m` 무충돌 완주** |

---

## 3. 절대 불변 전장 및 인터페이스 규칙

* `/cmd_vel`은 반드시 `geometry_msgs/msg/TwistStamped` (`50 Hz`, `RELIABLE`) 형식으로 발행합니다.
* `OAK-D Lite` / `D435i`를 `RPi 5` 온보드 USB 포트(`1.6 A` 한계)에 직결하지 않고 외부 전원형 USB 3.0 허브(`Rail B 5.0 V / 3.0 A`)를 통해 연결합니다.

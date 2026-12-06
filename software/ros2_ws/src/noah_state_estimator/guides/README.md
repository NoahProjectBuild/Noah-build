# 레고 설명서 3C (`Track 3C/4A`): RPi 5 `PREEMPT_RT` · `1 kHz` IMU 상태추정기 · 12축 본체 통합 가이드

목표: **Raspberry Pi 5 (`Ubuntu 24.04` + `PREEMPT_RT`)** 에 `4+1` 채널 `1 Mbps` CAN 버스를 구성하고, `1 kHz` SPI IMU(`/imu/data_raw`)와 12축 다리 운동학/접촉 확률을 융합하는 **`noah_state_estimator`**(`odom → base_link`)를 구현해 12-DOF 완성차를 안전하게 통합 검증합니다.

> 상위 경계 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§3`) · [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) · 패키지 개요: [../README.md](../README.md) · 통합 허브: [../../../../../docs/GUIDES_INDEX.md](../../../../../docs/GUIDES_INDEX.md)

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **가상 트윈 검증**: 실물 12-DOF 본체 조립 전에도 [../../../../../sim/mujoco/guides/README.md](../../../../../sim/mujoco/guides/README.md)의 `noah_mujoco_sim` 가상 `/imu/data_raw` 및 12축 상태 토픽만으로 상태추정기(`odom → base_link`)와 드리프트 오차를 단독 검증할 수 있습니다.
2. **채널 매핑 엄수**: `can0(FL: 0x01~03)`, `can1(FR: 0x04~06)`, `can2(RL: 0x07~09)`, `can3(RR: 0x0A~0C)`, `can4(AUX: 1..15)` 및 말단 무릎 보드(`0x03, 0x06, 0x09, 0x0C`)만 `R17` `120 Ω` 종단 ON 규칙을 확인합니다.
3. **자가 검증**: `colcon test --packages-select noah_state_estimator`, RT 지터 측정(`cyclictest` / ROS 2 루프), 그리고 실차 안전 체크리스트를 통과합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 영역 (`noah_state_estimator` · RPi 5) | 이번 단계에서 익히는 핵심 기술 / 계약 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **3C-1** | [GUIDE_3C1_RPI5_RT_AND_5CAN.md](GUIDE_3C1_RPI5_RT_AND_5CAN.md) | RPi 5 OS & CAN 버스 설정 | `Ubuntu 24.04` + 커스텀 `PREEMPT_RT` 커널, `rmw_cyclonedds_cpp`, `MCP2518FD` SPI/PCIe HAT 또는 USB 2.0 HS `can0~can4` `1 Mbps` udev 고정 | `can0~can3` 12축 동시 `1 kHz` 지터 **`< 0.25 ms`**, `can4` 종단/루프백 정상 |
| **3C-2** | [GUIDE_3C2_IMU_CONTACT_ESTIMATOR.md](GUIDE_3C2_IMU_CONTACT_ESTIMATOR.md) | `src/state_estimator_node.cpp` | `ICM-42688-P` / `BMI088` `1 kHz` SPI(`/imu/data_raw`) + 12축 위치·속도·토크 기반 발끝 접촉 확률 융합 Linear Kalman / Invariant EKF → `odom → base_link` TF | MuJoCo 트윈 기준 보행 선속도·고도 추정 오차 수렴 및 드리프트 기준 통과 |
| **3C-3** | [GUIDE_3C3_FULL_BODY_INTEGRATION_TEST.md](GUIDE_3C3_FULL_BODY_INTEGRATION_TEST.md) | 12-DOF 본체 통합 체크리스트 | 기본 본체 총중량 **`≤ 5.65 kg`** 계측, 다리 데이지체인 `220 µF` 전해캡·`R17` 종단 검수, 스탠드 위 12축 호밍 & 실차 **E-Stop 차단 시험** | E-Stop 작동 시 회생 스파이크 **`VBUS < 30.5 V`** 및 `RPi 5` 전원·통신 무중단 유지 |

---

## 3. 절대 불변 안전 및 통합 주의사항

* RPi 5 온보드 USB 3.0(`1.6 A` 한계)에 카메라·CAN·팬을 직결하지 말고 반드시 `pdb_estop_3`의 **`Rail B (5.0 V / 3.0 A)` 외부 전원형 USB 3.0 허브**를 통해 연결합니다.
* `payload:=none` 상태로 운용할 때는 상판 `AUX_XT30` 소켓에 **`120 Ω` 더미 종단 보호캡**을 꽂아 `can4` 오픈 스터브를 방지합니다.

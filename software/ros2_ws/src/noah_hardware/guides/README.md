# 레고 설명서 2B (`Track 2B/3C-SW`): 멀티채널 SocketCAN 5-파라미터 `ros2_control` 드라이버 가이드

목표: `can0~can3`(4개 다리 12축)과 `can4`(상판 `ModPort`)를 **`1 kHz` 파이프라인으로 구동**하고, 표준 `ros2_control`에 없는 **5-파라미터 MIT 임피던스(`position, velocity, effort, stiffness, damping`)** 및 무릎 `1.5:1` 벨트 스케일링을 제공하는 `noah_hardware` 패키지를 구현·검증합니다.

> 상위 경계 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) · [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) · 패키지 개요: [../README.md](../README.md) · 통합 허브: [../../../../../docs/GUIDES_INDEX.md](../../../../../docs/GUIDES_INDEX.md)

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **독립 `vcan` 스텁**: 학습용 [../../../../leg_controller/virtual_actuator.py](../../../../leg_controller/virtual_actuator.py)에 의존하지 않고, 본 패키지 `test/` 내부에 독립 **`vcan0~vcan4` 멀티노드 가상 응답 데몬**을 띄워 실물 `Board1` 없이도 CI 검증을 통과할 수 있습니다.
2. **무릎 단위 책임 단일화**: 12개 액추에이터 보드는 NVS `gear_ratio = 7.0`으로 통일해 교체 호환성을 유지하고, 무릎 `1.5:1` 벨트 변환은 **`noah_hardware` 호스트 측에서만 처리**합니다(`pos / 1.5`, `vel / 1.5`, `τ × 1.5`, `kp / 2.25`, `kd / 2.25`).
3. **자가 검증**: `colcon build --packages-select noah_hardware && colcon test --packages-select noah_hardware`로 `vcan` 5-파라미터 루프와 지터 `< 0.25 ms`를 검증합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 모듈 (`noah_hardware`) | 이번 단계에서 익히는 핵심 기술 / 계약 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **2B-1** | [GUIDE_2B1_VCAN_MOCK_DAEMON.md](GUIDE_2B1_VCAN_MOCK_DAEMON.md) | `test/vcan_multi_node_daemon` | Linux SocketCAN `vcan0~vcan4` 셋업, MIT 8-Byte CAN 프레임 응답 시뮬레이션(`0x001~0x00C` ↔ `0x101~0x10C`) | 실물 보드 없이 `vcan0~4` 동시 12+축 왕복 테스트 가능 |
| **2B-2** | [GUIDE_2B2_SYSTEM_INTERFACE_5PARAM.md](GUIDE_2B2_SYSTEM_INTERFACE_5PARAM.md) | `src/noah_can_hardware.cpp` | `NoahCanHardware` `SystemInterface`, Command 5종(`position, velocity, effort, stiffness, damping`), State + 헬스(`vbus_voltage, mosfet_temp, fault_code`), 무릎 `1.5:1` 스케일링(`kp/2.25`, `kd/2.25`) | 기본 안전 초기화(`kd=0.35`, `kp=0`, `Bumpless` `q_des=q_meas`) 및 단위 변환 단위 테스트 PASS |
| **2B-3** | [GUIDE_2B3_1KHZ_PIPELINE_AND_SAFETY.md](GUIDE_2B3_1KHZ_PIPELINE_AND_SAFETY.md) | `src/socketcan_bus.cpp` | 3축 TX 연속 파이프라인 전송 후 RX 수거(`0.68~0.83 ms`), `0xFC/0xFD/0xFE/0xFB` 상태 전환, `200 ms` 워치독·폴트 핸들링 | `1 kHz` 루프 지터 `< 0.25 ms`, 프레임 손실 `< 0.05%`, 폴트 전파 테스트 통과 |

---

## 3. 절대 불변 안전 및 인터페이스 규칙

* `on_activate()` 시 반드시 현재 측정 위치로 `position` 명령을 초기화(`Bumpless Arm`)하고, 초기 `stiffness = 0.0`, `damping = 0.35` 패시브 댐핑 상태를 유지해야 합니다.
* `software/leg_controller/` 스타터 키트 코드를 ROS 2 패키지에서 `import`하거나 런타임 의존하지 않습니다.

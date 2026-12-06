# 레고 설명서 6B (`Track 6-SW`): 손목 서보 드라이버 · `MoveIt 2` · 전신 피치 협조 제어 가이드

목표: 상판 `AUX_USB` 손목/그리퍼 서보용 **`NoahWristServoHardware`** 와 `can4` QDD(`noah_hardware`)를 **`MoveIt 2`** 로 통합하고, 정적 4발 지지 매니퓰레이션 중 팔 신전에 따른 무게중심 이동을 `/body_pose_cmd`로 역보상해 **피치 오차 `≤ ±3°`** 를 유지하며 `300 g` 대상물을 파지·전달합니다.

> 상위 경계 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§3`) · [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) (`§3.2`) · 패키지 개요: [../README.md](../README.md) · 통합 허브: [../../../../../docs/GUIDES_INDEX.md](../../../../../docs/GUIDES_INDEX.md)

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **단독 시뮬레이션 & 벤치 테스트**: 본체 없이도 `noah_description` (`payload:=arm_5dof`) + `noah_mujoco_sim` 또는 책상 위 `Noah-ModPort` 테스트 플레이트에 `can4` + `AUX_USB`만 연결해 `MoveIt 2` 궤적과 그리퍼 동작을 검증할 수 있습니다.
2. **드라이버 소유권 분리**: `can4` QDD 관절(`J1~J3`)은 `noah_hardware`가, `AUX_USB` 시리얼 서보(`J4~J5 + Gripper`)는 본 패키지 **`NoahWristServoHardware`** 가 독립 `SystemInterface`로 소유합니다.
3. **운용 모드 구분**: 동적 보행 시에는 팔을 **수납 자세(`Gross ≤ 6.80 kg`)** 로 잠그고, 대상물 파지·최대 신전은 **정적 4발 지지 모드(`Gross ≤ 7.25 kg`)** 에서 실행합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 모듈 (`noah_manipulation`) | 이번 단계에서 익히는 핵심 기술 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **6B-1** | [GUIDE_6B1_WRIST_SERVO_HARDWARE.md](GUIDE_6B1_WRIST_SERVO_HARDWARE.md) | `src/noah_wrist_servo_hardware.cpp` | `STS3215` / `Dynamixel` 시리얼 패킷용 `NoahWristServoHardware` `ros2_control` `SystemInterface`, 통신 타임아웃 및 토크 제한 | 실물/시리얼 목(Mock) 서보 조인트 상태 읽기 & 그리퍼 개폐 테스트 PASS |
| **6B-2** | [GUIDE_6B2_MOVEIT2_MODPORT_INTEGRATION.md](GUIDE_6B2_MOVEIT2_MODPORT_INTEGRATION.md) | `config/moveit2/` · `launch/` | `can4`(`NoahCanHardware`) + `AUX_USB`(`NoahWristServoHardware`) 결합 SRDF/OMPL `MoveIt 2` 플래닝, 수납(`stow`) ↔ 작업(`ready`) 자세 전환 | 수납 보행 총중량 **`≤ 6.80 kg`**, 자기 충돌 검사(`ACM`) 통과 |
| **6B-3** | [GUIDE_6B3_WHOLE_BODY_PITCH_SYNC.md](GUIDE_6B3_WHOLE_BODY_PITCH_SYNC.md) | `src/whole_body_pitch_compensator.cpp` | 팔 링크 자중·`300 g` 파지 모멘트를 실시간 FK로 계산해 `/body_pose_cmd`(`50 Hz`)로 몸통 CoM·피치 역보상 오프셋 발행 | 정적 4발 지지 팔 최대 신전 + **`300 g` 파지 시 피치 오차 `≤ ±3°`** 유지 및 전달 성공 |

---

## 3. 절대 불변 안전 및 운용 규칙

* `MoveIt 2` 실행 전 `noah_locomotion`이 보행(`Trot`) 중이 아닌 **정적 4발 지지(`Stance`) 상태**인지 인터록을 확인한 뒤 팔 신전을 허용합니다.
* 비상 정지(E-Stop) 시 `can4` QDD는 `24V VM` 차단과 동시에 회생 클램프로 보호되며, `NoahWristServoHardware`도 즉시 토크 오프(`torque_enable = 0`) 상태로 전이해야 합니다.

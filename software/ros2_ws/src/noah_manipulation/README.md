# `noah_manipulation` — Top-Deck Robotic Arm · MoveIt 2 · Whole-Body Pitch Sync

* **담당 트랙**: `Track 6-SW` (단독 소유)
* **참조 계약**: [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md), [../../../../contracts/icd_electrical_can.md](../../../../contracts/icd_electrical_can.md) (`§3.2`)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 요구사항 및 단독 검증 (Standalone DoD)

* 상판 `AUX_USB`에 연결되는 손목/그리퍼 시리얼 서보(`STS3215` / `Dynamixel`)용 `NoahWristServoHardware`(`ros2_control` `SystemInterface`)를 단독 소유하며, `can4` QDD 어깨·팔꿈치(`noah_hardware`)와 결합해 `MoveIt 2` 작업공간 제어를 수행합니다.
* 정적 4발 지지 매니퓰레이션 시 팔 신전 모멘트에 맞춰 `/body_pose_cmd`로 몸통 피치·CoM 역보상 오프셋을 발행해 피치 오차를 `≤ ±3°` 이내로 유지합니다.

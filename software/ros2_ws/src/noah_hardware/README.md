# `noah_hardware` — Multi-Bus SocketCAN `ros2_control` SystemInterface

* **담당 트랙**: `Track 2B/3C-SW` (단독 소유)
* **참조 계약**: [../../../../contracts/icd_electrical_can.md](../../../../contracts/icd_electrical_can.md), [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 요구사항 및 무대기 검증 (Standalone DoD)

* 다리용(`can0~can3`, 12축)과 상판 QDD용(`can4`, `NoahCanHardware`)을 독립 `SystemInterface`로 제공하며, 무릎 벨트비(`1.5:1`) 스케일링과 5-파라미터(`position, velocity, effort, stiffness, damping`) 및 헬스 상태(`vbus_voltage, mosfet_temp, fault_code`)를 노출합니다.
* **독립 스텁**: 학습용 `software/leg_controller/virtual_actuator.py`에 의존하지 않고 본 패키지 `test/` 아래에 독립 **`vcan0~vcan4` 멀티노드 가상 응답 데몬**을 내장해 실물 보드 없이 `1 kHz` 루프 지터·워치독 테스트를 통과합니다.

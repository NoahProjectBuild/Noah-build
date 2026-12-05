# `noah_description` — Modular URDF/Xacro & MJCF Sync

* **담당 트랙**: `Track 4` (**단일 소유**)
* **참조 계약**: [../../../../contracts/system_params.yaml](../../../../contracts/system_params.yaml), [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md)
* **단계별 구현 가이드 (레고 설명서)**: [../../../../sim/mujoco/guides/README.md](../../../../sim/mujoco/guides/README.md)

## 핵심 요구사항 및 단독 검증 (Standalone DoD)

* `payload:=none | arm_5dof | turret` Xacro 인자로 상판 `mount_top_front` (`+0.095, 0.0, +0.052 m`)에 확장 모듈을 동적 결합합니다.
* CAD 메쉬 입고 전에는 `system_params.yaml` 수치 기반 파라메트릭 캡슐/박스 형상으로 즉시 배포하고, `URDF → MuJoCo MJCF`(`../../../../sim/mujoco/`) 자동 동기화 스크립트 및 `check_urdf` 테스트를 통과합니다.

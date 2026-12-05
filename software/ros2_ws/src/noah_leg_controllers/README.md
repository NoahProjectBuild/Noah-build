# `noah_leg_controllers` — Homing · 3-DOF FK/IK · Jig Jump Controllers

* **담당 트랙**: `Track 2C` (단독 소유)
* **참조 계약**: [../../../../contracts/system_params.yaml](../../../../contracts/system_params.yaml), [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 요구사항 및 단독 검증 (Standalone DoD)

* `20 Hz` LPF 속도 기반 무부하 순차 하드스톱 호밍(`Knee_FE → Hip_FE → Hip_AA`, `|\tau| ≤ 0.8 Nm`), `R_foot = 14 mm`를 반영한 3-DOF 해석적 FK/IK 및 야코비안(`τ = Jᵀ F`), 수직 지그 스쿼트·`10 cm` 드롭 착지·점프 컨트롤러를 구현하고 `noah_mujoco_sim` 및 `gtest`에서 단독 검증합니다.

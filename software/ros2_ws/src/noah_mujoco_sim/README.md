# `noah_mujoco_sim` — 5-Parameter MIT `mujoco_ros2_control` Twin

* **담당 트랙**: `Track 4` (단독 소유)
* **참조 계약**: [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md) (`§2.3`)
* **단계별 구현 가이드 (레고 설명서)**: [../../../../sim/mujoco/guides/README.md](../../../../sim/mujoco/guides/README.md)

## 핵심 요구사항 및 단독 검증 (Standalone DoD)

* MuJoCo 3.x 물리 스텝 내부에서 $\tau = \text{clamp}(K_p(q_d-q) + K_d(\dot{q}_d-\dot{q}) + \tau_{\text{ff}})$ 및 반사 관성(`armature`)을 연산하며, `noah_hardware`와 **100% 동일한 5-파라미터 `ros2_control` 인터페이스**를 노출해 컨트롤러 코드 수정 없는 Sim-to-Real을 보장합니다.

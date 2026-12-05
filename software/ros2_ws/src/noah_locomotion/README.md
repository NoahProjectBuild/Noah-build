# `noah_locomotion` — Stand · Raibert/VMC Trot · ONNX RL Controllers

* **담당 트랙**: `Track 4A~4C` (단독 소유)
* **참조 계약**: [../../../../contracts/system_params.yaml](../../../../contracts/system_params.yaml), [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 요구사항 및 단독 검증 (Standalone DoD)

* **4A**: 기립/크라우치 전환 및 상부 페이로드 질량·피치 피드포워드를 포함한 6-DOF 자세 제어기.
* **4B**: 내전 트림 스탠스(`d_eff = 55 mm`) 기반 Raibert + VMC 해석적 Trot 보행기.
* **4C**: `0 ~ 1.15 kg` 상판 페이로드 도메인 랜덤화를 적용한 MuJoCo RL 정책(`ONNX Runtime C++`, `50~100 Hz` 정책 추론 → `1 kHz` 5-파라미터 임피던스 출력).

# Track 4 — MuJoCo 3.x Digital Twin Models (`sim/mujoco/`)

* **담당 트랙**: `Track 4` (**단일 소유** — [../../software/ros2_ws/src/noah_description/README.md](../../software/ros2_ws/src/noah_description/README.md)와 자동 변환 스크립트로 일원화 관리)
* **참조 경계 계약**: [../../contracts/system_params.yaml](../../contracts/system_params.yaml), [../../contracts/icd_ros2_interfaces.md](../../contracts/icd_ros2_interfaces.md)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 병렬 개발 운영 원칙 (Zero-CAD-Wait)

1. **초기 파라메트릭 모델 우선 제공**: `Phase 1B/2/3/6`의 실물 CAD 메쉬가 완성되기 전에도 `system_params.yaml`의 정확한 링크 길이(`L1=L2=0.160 m`), 오프셋(`d1=0.039 m`), 질량 분포(`≤ 5.75 kg`), 반사 관성(`<joint armature="0.00137 / 0.00309"/>`), 발 반경(`0.014 m`)을 반영한 **캡슐/실린더 기본 형상 MJCF**로 시뮬레이션과 RL 학습을 즉시 수행합니다.
2. **메쉬 드롭인 교체**: CAD 트랙이 완료되면 시각/충돌 메쉬와 실측 관성 텐서만 갱신하며 관절명·부호·액추에이터 순서는 절대 변경하지 않습니다.

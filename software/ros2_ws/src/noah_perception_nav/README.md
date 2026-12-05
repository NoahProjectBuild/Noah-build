# `noah_perception_nav` — Stereo Depth Terrain Map & Obstacle Avoidance

* **담당 트랙**: `Track 5` (단독 소유)
* **참조 계약**: [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md) (`§3.1~3.2`)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 요구사항 및 단독 검증 (Standalone DoD)

* `OAK-D Lite` / `RealSense D435i` 포인트클라우드로부터 로컬 지형 높이맵·장애물 코스트맵을 생성(`≥ 15 FPS`)하고 장애물 정지/우회 및 사람 추종 `/cmd_vel`을 발행합니다.
* **독립 스텁**: `noah_state_estimator`나 본체가 없더라도 내장 Mock `odom → base_link` 퍼블리셔 또는 MuJoCo 가상 카메라만으로 단독 통합 테스트를 수행합니다.

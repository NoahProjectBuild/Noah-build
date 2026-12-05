# `noah_state_estimator` — 1 kHz IMU + Kinematic Contact Estimator

* **담당 트랙**: `Track 3C/4A` (단독 소유)
* **참조 계약**: [../../../../contracts/icd_ros2_interfaces.md](../../../../contracts/icd_ros2_interfaces.md) (`§3.1~3.2`)
* **단계별 구현 가이드 (레고 설명서)**: [guides/README.md](guides/README.md)

## 핵심 요구사항 및 단독 검증 (Standalone DoD)

* `ICM-42688-P` / `BMI088` `1 kHz` SPI 원시 데이터(`/imu/data_raw`)와 12축 관절 위치·속도·토크 기반 발끝 접촉 확률을 융합(Linear Kalman / Invariant EKF)하여 저지연 `odom → base_link` TF와 몸통 선속도를 발행합니다. `noah_mujoco_sim` 가상 IMU/접촉 데이터로 실물 본체 없이 단독 검증합니다.

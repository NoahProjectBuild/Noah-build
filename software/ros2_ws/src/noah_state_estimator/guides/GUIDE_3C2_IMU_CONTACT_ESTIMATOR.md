# 레고 설명서 3C-2: `1 kHz` IMU + 발끝 접촉 확률 융합 상태추정기 (`odom → base_link`)

목표: `ICM-42688-P` / `BMI088` `1 kHz` SPI 원시 데이터(`/imu/data_raw`)와 12축 관절 위치·속도·토크 기반 **발끝 접촉 확률**을 Linear Kalman / Invariant EKF로 융합해 저지연 `odom → base_link` TF와 몸통 선속도를 발행하는 `noah_state_estimator`를 구현합니다.

> 상위 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§3.1~3.2`) · 패키지 개요: [../README.md](../README.md) · 선행: [GUIDE_3C1_RPI5_RT_AND_5CAN.md](GUIDE_3C1_RPI5_RT_AND_5CAN.md)

---

## 0단계: 파일 열기

1. 👉 **[icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md)** `§3.1~3.2` — IMU 원시/융합 토픽·`odom` 계약
2. 👉 **[../README.md](../README.md)** — 단독 검증(Standalone DoD) 정의
3. 대상: `src/state_estimator_node.cpp` · Zero-Wait: [../../../../../sim/mujoco/guides/README.md](../../../../../sim/mujoco/guides/README.md)의 가상 IMU/접촉 데이터

---

## 1단계: 핵심 원리 3가지 — 융합 구조 · 접촉 확률 · 드리프트 관리

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| IMU | `ICM-42688-P` / `BMI088`, `1 kHz` SPI | 저지연 원시 데이터 |
| 입력 | `/imu/data_raw` + 12축 위치·속도·토크 | 운동학 기반 접촉 추론 |
| 필터 | Linear Kalman / Invariant EKF | 저지연·저연산 (`RPi 5` RT 예산) |
| 출력 | `odom → base_link` TF + 몸통 선속도 | ROS 2 네비게이션 표준 |
| 검증 환경 | MuJoCo 트윈 가상 IMU + 접촉 | 실물 없이 단독 검증 |

1. **융합 원리**: IMU 적분은 드리프트(속도 오차가 시간이 제곱으로 누적)가 있지만 대역이 넓고, 관절 운동학 접촉 추론은 드리프트가 없지만 발이 공중일 때 정보가 없습니다. 둘을 칼만 융합하면 **접촉 구간에 IMU가 보정**되고 비접촉 구간에서는 **운동학 예측이 IMU를 대체**합니다.
2. **접촉 확률 원리**: 발끝 관절 토크가 기하학적 지면 반력과 일치하고 수직 속도가 0에 수렴하면 접촉 확률↑ — 이 확률을 필터 측정 잡음 공분산 배열에 반영해 접촉 시에만 IMU 보정 가중치를 높입니다.
3. **Invariant EKF 선택 근거**: 일반 칼만은 회전 오차 상태가 좌표계에 종속되어 발산할 수 있으나, Invariant(좌표계 불변) 구조는 SO(3) 위에서 수렴이 보장됩니다 — 보행 자세 추정에서 안전측 선택.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 노드 스켈레톤 구현

1. 구독: `/imu/data_raw`(`sensor_msgs/Imu`), 12축 `/joint_states`·액추에이터 토크 피드백
2. 예측 단계: IMU 각속도/가속도 → 자세·속도 예측 전파 (`1 kHz`)
3. 보정 단계: 접촉 확률 가중 측정 갱신 → `odom → base_link` TF + `/odometry` 발행

### ② 접촉 확률 로직

1. 발끝 수직 속도 `|v_z| < ε` + 발끝 토크가 기대 반력 범위 → 접촉 후보
2. 후보 지속 시간·힘 방향 정합으로 확률 확정 (채터링 방지 히스테리시스)

### ③ MuJoCo 트윈 단독 검증

1. 가상 IMU + 접촉 플래그 입력 → 보행 선속도·고도 추정 오차 수렴 확인
2. 정지 상태 5분 적분 드리프트 측정 (속도 드리프트 기준 이내)

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): MuJoCo 트윈 기준 보행 선속도·고도 추정 오차 수렴 및 드리프트 기준 통과, `colcon test --packages-select noah_state_estimator` PASS.
2. 검산 문제: IMU 가속도 바이어스 `10 mg`가 60초간 보정 없이 적분되면 속도는 얼마나 어긋나는가? → `0.01 × 9.81 × 60 ≈ 5.9 m/s` — 접촉 기반 보정 없이는 사용 불가, 융합 필수.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 정지 중 속도 드리프트 폭주 | 접촉 보정 미작동 | 접촉 확률 임계·히스테리시스 재튜닝 |
> | 보행 중 고도 발산 | IMU축 방향 오배치 | 마운트 방향·축 정렬 재확인 |
> | TF 지연 경고 | 필터 루프 overrun | `1 kHz` 예산 프로파일링, 연산 경량화 |
> | 접촉 채터링 | 단일 임계 판정 | 확률 + 지속 시간 이중 조건 |
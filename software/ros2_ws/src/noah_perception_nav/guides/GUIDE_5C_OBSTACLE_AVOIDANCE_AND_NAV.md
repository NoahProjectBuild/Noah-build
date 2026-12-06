# 레고 설명서 5C: 장애물 회피 · Waypoint 자율주행 · RT 코어 분리

목표: `noah_perception_nav`의 `local_planner_node`로 장애물 **`≥ 0.4 m` 전 정지/우회**·웨이포인트·사람 추종을 구현하고, `/cmd_vel` (`TwistStamped`, `50 Hz`, `RELIABLE`) 발행과 온보드 **`≥ 15 FPS` 비전 + `1 kHz` 제어** 동시 구동에서 스로틀링 `0회`·실내 **`20 m` 무충돌 완주**를 달성합니다.

> 상위 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§3`) · 트랙 목차: [README.md](README.md) · 선행: [GUIDE_5B_ELEVATION_AND_COSTMAP.md](GUIDE_5B_ELEVATION_AND_COSTMAP.md)
> **Zero-Wait**: 실물 본체 없이도 내장 Mock `odom → base_link` 퍼블리셔와 MuJoCo 트윈 장애물 씬으로 `≥ 0.4 m` 정지·우회·코어 격리를 즉시 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[README.md](README.md)** `§3` — `/cmd_vel`은 `TwistStamped` (`50 Hz`, `RELIABLE`) 불변 규칙
2. 👉 **[icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md)** `§3` — 내비게이션 계층 토픽
3. 대상: `src/local_planner_node.cpp` · launch/config

---

## 1단계: 핵심 원리 3가지 — 회피 규칙 · 명령 인터페이스 · 코어 격리

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 정지 거리 | 전방 장애물 **`≥ 0.4 m`** 전 정지/우회 | ROADMAP Phase 5 DoD |
| 명령 형식 | `/cmd_vel` = `TwistStamped`, `50 Hz`, `RELIABLE` | ICD 불변 규칙 |
| 추종 모드 | 웨이포인트 + 사람 추종 | 운용 시나리오 |
| CPU 격리 | `taskset`/RT 코어 분리 (비전 vs `1 kHz` 제어) | 지터 `< 0.25 ms` 보존 |
| 동시 구동 | 비전 `≥ 15 FPS` + 제어 `1 kHz` 스로틀링 `0회` | DoD |

1. **정지/우회 원리**: 코스트맵 전방 회랑(로봇 폭 + 안전 마진)이 장애물과 만나면 속도를 0으로 수렴시키고, 좌/우 코스트 비율로 우회 방향을 고릅니다 — `0.4 m`는 `0.6 m/s` 보행 시 감속·제동 거리를 수용하는 최소 안전 마진입니다($d_{\text{stop}} = v^2/(2a) \approx 0.6^2/(2\times 1.5) = 0.12\text{ m}$ + 인지 지연 여유).
2. **TwistStamped 원리**: 순수 `Twist`는 헤더(시간/프레임)가 없어 지연 판별이 불가능합니다 — `50 Hz RELIABLE` + 스탬프 조합이 QoS 계약입니다.
3. **코어 격리 원리**: 비전 추론은 burst형 연산, 보행 제어는 `1 kHz` 주기 연산입니다. 같은 코어에 두면 비전 burst가 제어 tick을 밀므로, `taskset`으로 코어를 나누고 RT 우선순위를 제어 측에 둡니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 플래너 스켈레톤

1. 구독: 높이맵(5B) + 코스트맵 + `odom` + 웨이포인트/사람 검출 토픽
2. 국소 경로: 정면 진행 → 코스트 임계 시 우회 호(arc) 생성 → 목표 방향 복귀
3. 발행: `TwistStamped` (`50 Hz`, `RELIABLE`), 정지 조건 = 전방 `0.4 m` 코스트

### ② RT 코어 분리 설정

```bash
# 예: 제어/상태추정은 코어 0~1, 비전은 코어 2~3 격리
taskset -c 0,1 ros2 run noah_locomotion vmc_trot_controller --ros-args ...
taskset -c 2,3 ros2 run noah_perception_nav elevation_map_node --ros-args ...
```

### ③ 검증 시나리오

| 시나리오 | 방법 | 합격 기준 |
| :--- | :--- | :--- |
| 정지 시험 | 전방 박스 접근 | `≥ 0.4 m` 전 정지 |
| 우회 시험 | 고정 장애물 | 충돌 없이 우회 |
| 동시 구동 | 보행 + 비전 동시 10분 | 스로틀링 `0회` |
| 완주 시험 | 실내 웨이포인트 루프 | `20 m` 무충돌 |

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): 전방 장애물 **`≥ 0.4 m`** 전 정지/우회, 온보드 **`≥ 15 FPS` + `1 kHz` 제어** 스로틀링 `0회`, 실내 **`20 m` 무충돌 완주**.
2. 검산 문제: `/cmd_vel`을 `Twist`(스탬프 없음)로 발행하면 어떤 문제가 생기는가? → 수신 측에서 지연 판별이 불가해 오래된 명령을 최신으로 오인 — `TwistStamped` + `50 Hz RELIABLE` 필수.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 장애물 충돌 | 정지 거리 임계 과소 | `0.4 m` 안전 마진 재설정 |
> | 우회 진동 | 좌/우 코스트 채터링 | 우회 방향 히스테리시스 추가 |
> | 보행 지터 증가 | 코어 미분리 | `taskset` + RT 우선순위 분리 |
> | 명령 유실 | QoS 불일치 | `RELIABLE` + `50 Hz` 발행 주기 고정 |
# 레고 설명서 2C-1: 하드스톱 무부하 호밍 — `Knee → Hip_FE → Hip_AA` 순차 영점 정렬

목표: 절대 엔코더 오프셋 없이 **기계적 하드스톱**으로 3개 관절 영점을 자동 정렬하는 `hardstop_homing_controller`를 구현합니다. 무부하 상태에서 `|τ| ≤ 0.80 Nm` 토크 클램프 · `0.50 rad/s` 크리프로 스톱에 닿으면 원점을 확정합니다.

> 상위 레퍼런스: [../../../../../contracts/system_params.yaml](../../../../../contracts/system_params.yaml) (`homing_procedure`) · 패키지 목차: [README.md](README.md)
> **Zero-Wait**: 실물 지그 전에도 `noah_mujoco_sim`/`vcan` 더미로 로직 100% 검증 가능합니다.

---

## 0단계: 파일 열기

1. 👉 **[system_params.yaml](../../../../../contracts/system_params.yaml)** — `homing_procedure`: `sequence: [knee_fe, hip_fe, hip_aa]`, `torque_clamp_nm: 0.80`, `creep_velocity_rad_s: 0.50`, `velocity_lpf_cutoff_hz: 20.0`, `stall_velocity_threshold_rad_s: 0.05`, `stall_dwell_ms: 300`
2. 👉 스톱 위치: `Knee_FE -155°`, `Hip_FE -60°`, `Hip_AA` 좌 `+45°` / 우 `-45°` (`joints_per_leg.*.homing_hardstop_deg`)
3. 대상 모듈: `src/hardstop_homing_controller.cpp` (패키지 단독 소유)

---

## 1단계: 핵심 원리 3가지 — 순차 호밍 · 스톨 감지 · 원점 확정

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 순서 | `Knee_FE` → `Hip_FE` → `Hip_AA` | 무릎이 먼저 `-155°`에 닿아야 허벅지/고관절 스톱 방향이 확정됨 |
| 토크 클램프 | `\|τ\| ≤ 0.80 Nm` 초과 시 즉시 `DISARM` | 기구 파손 방지 (불변식) |
| 크리프 속도 | `0.50 rad/s` (약 `28.6 °/s`) | 저속 접촉으로 충격 최소화 |
| 스톨 판정 | `20 Hz` LPF 통과 속도 `\|dq_filt\| < 0.05 rad/s`가 **`300 ms`** 유지 | 순간 멈춤과 스톨 접촉을 구분 |
| 원점 정의 | 스톨 위치 = `q_hardstop` (`-155°/-60°/±45°`) 기준 오프셋 확정 | `q_offset = q_hardstop - q_raw_stall` → `0 rad` = 수직 하향 |

1. **순차 원리**: 무릎을 먼저 `-155°` 스톨에 붙이면 정강이-허벅지 형상이 고정되어, `Hip_FE -60°`와 `Hip_AA ±45°` 스톨 접촉 판정이 안정적입니다. 역순으로 하면 링크가 겹쳐 스톨에 도달할 수 없습니다.
2. **스톨 감지 원리**: 크리프 중 스톨에 닿으면 속도가 `0`으로 수렴합니다. `20 Hz` LPF로 스파이크를 걸러 `|dq_filt| < 0.05 rad/s`가 `300 ms` 유지될 때만 "도착"으로 판정 — 벨트 탄성 진동으로 인한 오검출을 막습니다.
3. **토크 클램프 원리**: 스톨 도달 전까지 `\|τ\| > 0.80 Nm`이면 **기구가 스톨이 아닌 다른 곳에 걸린 것**이므로 즉시 `DISARM` + 경고. 이 클램프는 사용자가 다리를 잡은 상태에서 실행하지 말라는 안전 규격과 직결됩니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 상태머신 스케치 (스켈레톤 — 빈칸 채우기)

```cpp
enum class HomingState { IDLE, KNEE, HIP_FE, HIP_AA, DONE, FAULT };

HomingState HomingStateMachine::step(const JointState &q, const JointState &dq,
                                     double dt) {
  switch (state_) {
    case HomingState::KNEE: {
      // 1) 크리프: position_ = q_hardstop 방향 (-155°/-60°/±45°) 0.50 rad/s
      // 2) LPF: dq_filt = lpf(dq, 20 Hz)
      // 3) if (|dq_filt| < 0.05 && stalled_for_ms >= 300) -> q_offset = q_hardstop - q_raw; HIP_FE
      // 4) if (|tau_meas| > 0.80) -> FAULT (DISARM)
      break;
    }
    case HomingState::HIP_FE:  // ___ : Hip_FE -60° 스톨 동일 로직
    case HomingState::HIP_AA:  // ___ : 좌 +45° / 우 -45° (다리 방향 분기)
    default: break;
  }
  return state_;
}
```

### ② 시뮬레이션 검증 (`vcan`/MuJoCo)

1. 데몬(`2B-1`)에서 스톨을 `-155°/-60°/±45°`에 물림 모델로 재현 (스톨 위치에서 속도 강제 수렴)
2. 호밍 시작 → 3개 순차 전이 → `DONE`까지 시간 측정 (기대값: 각 축 스톨까지 크리프 시간 + `300 ms` dwell)
3. 토크 클램프 주입 테스트: 스톨 전 `τ = 1.0 Nm` 주입 → `FAULT` 전이 확인

### ③ 정밀도 검증 (실물 지그 조립 후)

호밍 → 재호밍을 **10회 반복**하고 매 회의 스톨 접촉각을 기록해 편차를 계산합니다.

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): 호밍 반복 정밀도 **`≤ ±0.5°`** (10회), 충돌 시 과전류 트립 **`0건`**.
2. 검산 문제: 크리프 `0.50 rad/s`로 `-155°`(=`2.705 rad`)까지 이동하는 데 걸리는 시간은? → `2.705 / 0.50 ≈ 5.41 s` (+`0.3 s` dwell) — 3축 합계 약 `16 s` 내외가 기대값입니다.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 스톨 미도달 판정 무한 반복 | dwell 임계 미달 (진동) | `300 ms` 유지 조건 + LPF 컷오프 재확인 |
> | 호밍 중 과전류 | 다리를 잡은 채 실행 | **완전 무부하**에서만 실행 (안전 수칙) |
> | 순서 오류로 스톨 미도달 | 무릎 먼저 고정 안 됨 | `sequence`를 반드시 `[knee_fe, hip_fe, hip_aa]` 유지 |
> | 우측 다리가 좌측과 같은 방향으로 감 | 미러 부호 반전 | 우측 `hip_aa`는 `-45°` 스톨 (RHR 부호 확인) |
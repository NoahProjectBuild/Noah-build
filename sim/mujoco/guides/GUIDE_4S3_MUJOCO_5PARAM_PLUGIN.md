# 레고 설명서 4S-3: `noah_mujoco_sim` 5-파라미터 임피던스 플러그인

목표: 커스텀 `mujoco_ros2_control` 플러그인으로 5-파라미터(`position, velocity, effort, stiffness, damping`) 인터페이스를 노출하고, 매 물리 스텝(`dt = 0.0005 ~ 0.001 s`)마다 $\tau = \text{clamp}(K_p(q_d-q) + K_d(\dot{q}_d-\dot{q}) + \tau_{ff}, \pm\tau_{max})$를 직접 연산해 `noah_hardware`와 토픽/인터페이스 100% 동일한 트윈을 완성합니다.

> 상위 레퍼런스: [../../../docs/SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md) (`§2~3`) · [../../../contracts/icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md) (`§2`) · 선행: [GUIDE_4S2_URDF_TO_MJCF_SYNC.md](GUIDE_4S2_URDF_TO_MJCF_SYNC.md)
> **Zero-Wait**: 실물 로봇 없이도 `noah_mujoco_sim` 플러그인과 `noah_leg_controllers`를 `ros2_control`로 직결해 12축 정적 기립과 외란 감쇠를 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md)** `§2` — 5-파라미터 인터페이스 표 (`<joint>/stiffness`, `<joint>/damping` 등)
2. 👉 **[SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md)** `§3` — 인터페이스 동일성 불변 규칙
3. 대상: `software/ros2_ws/src/noah_mujoco_sim/` — 플러그인 소스

---

## 1단계: 핵심 원리 3가지 — 임피던스 법칙 · 클램프 · 인터페이스 등가

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 인터페이스 | 5-파라미터: `position, velocity, effort, stiffness, damping` | ICD §2 |
| 임피던스 법칙 | $\tau = \text{clamp}(K_p(q_d-q) + K_d(\dot{q}_d-\dot{q}) + \tau_{ff}, \pm\tau_{max})$ | 매 스텝 직접 연산 |
| 물리 스텝 | `dt = 0.0005 ~ 0.001 s` | 5-파라미터 등가성 |
| 토크 한도 | 축별 `±τ_max` (`Hip ±3.85 Nm`, `Knee ±5.49 Nm`, `10.5:1` 조인트 공간) | `system_params.yaml` |
| 안전 초기값 | `kd = 0.35`, `kp = 0` (Bumpless 전환) | ICD 안전 초기화 |

1. **임피던스 원리**: 위치 오차를 spring(`Kp`), 속도 오차를 damper(`Kd`)로 바꾸고 피드포워드(`τ_ff`)를 더해 토크를 만듭니다 — 지면 충돌 시 발산하지 않고 에너지를 흡수하는 것이 임피던스 제어의 핵심입니다.
2. **클램프 원리**: `clamp`는 포화 비선형입니다 — 게인이 커도 토크는 `±τ_max`를 넘지 않으므로 액추에이터 보호와 수치 안정성을 동시에 확보합니다.
3. **등가성 원리**: 트윈과 실물이 같은 수식을 같은 주기로 돌리면, 컨트롤러 게인은 트윈에서 튜닝한 그대로 실차에 그대로 적용됩니다 —이것이 Sim-to-Real의 전제입니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 플러그인 루프 작성

```cpp
// 매 물리 스텝마다 (12축)
for (int i = 0; i < kNumJoints; ++i) {
  float q = data.qpos[j[ i ]]; float dq = data.qvel[j[i]];
  float tau = kp[i]*(qd[i]-q) + kd[i]*(dqd[i]-dq) + tau_ff[i];
  tau = clamp(tau, -tmax[i], tmax[i]);
  ctrl[ i ] = tau;   // MuJoCo actuator ctrl에 인가
}
```

### ② ROS 2 인터페이스 매핑

1. `<joint>/stiffness`·`<joint>/damping`·`position`·`velocity`·`effort` `CommandInterface` 핸들을 `noah_hardware`와 동일 이름·동일 단위로 노출 (`export_command_interfaces` / `export_state_interfaces`)
2. Bumpless 전환: 시작 시 `kd = 0.35`, `kp = 0`에서 커맨드 수신 후 점진 상승

### ③ 정적 기립 테스트

1. 12축에 체중 보정 `τ_ff` 인가 → 기립 유지 확인
2. 외부 푸시 후 진동 수렴 확인 (`Kd` 기반 감쇠)
3. `noah_leg_controllers` 컨트롤러를 코드 수정 없이 연결해 동작 확인

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): `noah_hardware`와 토픽/인터페이스 **100% 동일**, 12축 정적 기립 테스트 **PASS**.
2. 검산 문제: `Kp = 50`, 위치 오차 `0.02 rad`일 때 스프링 토크는? → `τ = 50 × 0.02 = 1.0 N·m` — `noah_mujoco_sim`의 MJCF 관절은 이미 `10.5:1` 조인트 공간(`armature=0.00309`, `±5.49 Nm`)이므로 플러그인 내부에서 `1.5:1` 스케일링을 중복 적용하지 않습니다.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 트윈↔실물 거동 불일 | 수식/주기 불일치 | 매 스텝 직접 연산 + 동일 `dt` 확인 |
> | 기립 시 발산 | `Kd` 부족·클램프 누락 | 안전 초기값 `kd=0.35` + `±τ_max` 적용 |
> | 인터페이스 이름 불일 | 수작업 토픽 명명 | ICD §1 표 그대로 이식 |
> | 임피던스 전환 시 충격 | Bumpless 미적용 | `kp=0 → 점진 상승` 전환 로직 추가 |
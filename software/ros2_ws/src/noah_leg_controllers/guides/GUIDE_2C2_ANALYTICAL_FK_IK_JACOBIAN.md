# 레고 설명서 2C-2: 3-DOF 해석적 FK/IK · 야코비안 임피던스 (`τ = JᵀF`)

목표: `d1 = 75 mm`, `L1 = L2 = 160 mm`, `R_foot = 14 mm`를 반영한 **3-DOF 해석적 FK/IK**와 발끝 가상 스프링-댐퍼 임피던스 $\tau = J^\top (K_{\text{cart}}(p_d - p) + D_{\text{cart}}(\dot p_d - \dot p)) + \tau_{\text{ff}}$를 구현하고, FK↔IK 왕복 오차 `< 1e-5 m` · 특이점 클램핑 `gtest`를 통과합니다.

> 상위 레퍼런스: [../../../../../contracts/system_params.yaml](../../../../../contracts/system_params.yaml) (`leg_geometry_m`) · 패키지 목차: [README.md](README.md)
> 좌표계: **REP-103** (`+X` 전방, `+Y` 좌측, `+Z` 상향) — [icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) `§1`

---

## 0단계: 파일 열기

1. 👉 **[system_params.yaml](../../../../../contracts/system_params.yaml)** — `d1 = 0.075`, `L1 = L2 = 0.160`, `R_foot = 0.014`
2. 👉 **[icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md)** — 관절명·`0 rad` 정의 (`hip_aa` = `-Z` 하향 수직, `knee_fe` 굽힘 음수)
3. 대상 모듈: `include/noah_leg_kinematics.hpp` (단독 소유, `Eigen` 사용 권장)

---

## 1단계: 핵심 원리 — 3-DOF 기구학 수식

관절 좌표: $q = [q_{aa}, q_{fe}, q_{kf}]$. 허벅지와 정강이, 이 2개 링크가 한 평면에서 움직이는 평면 기구학으로 해석적 해를 씁니다.

1. **FK (정기구학)** — 발 위치 $p = [p_x, p_y, p_z]$ ( hip 축 중심 기준):
   * 무릎 평면 내 반경: $r = L_1\sin(-q_2 - q_3) + L_2\sin(-q_3)$.
     $\phi$ = 수직 하향 기준 각: $\phi = \operatorname{atan2}$ 로부터 수식 유도 — **주석에 유도를 남길 것** (검산용).
   * 발끝 보정: $p \mathrel{+}= R_{\text{foot}} \cdot \hat u_{\text{calf}}$ (발 구심 → 패드 접지점).
2. **IK (악기구학)** — 목표 $p$에서:
   * $\rho = \sqrt{p_x^2 + p_y^2 + p_z^2}$ (고리 길이), 수평각으로 $q_1$ (좌/우 부호 분기)
   * 코사인 법칙으로 $q_3$: $\cos q_3 = \dfrac{\rho^2 - L_1^2 - L_2^2}{2 L_1 L_2}$ → 무릎 굽힘 **음수 가지**만 선택 (ROM `-155°~-25°` 내)
   * $q_2$ = $\rho$ 방향 각 − 무릎 보정각
3. **야코비안** $J \in \mathbb{R}^{3\times 3}$: $J = \partial p / \partial q$ 해석적 편미분 — 수치 미분 대신 **해석식으로** 작성 (지터·속도 정밀도).
4. **임피던스 법칙**: $\tau = J^\top \big(K_{\text{cart}}(p_d - p) + D_{\text{cart}}(\dot p_d - \dot p)\big) + \tau_{\text{ff}}$ — 발끝 가상공간 힘 → 관절 토크 사상.

**검산 예시 (FK)**: $q_2 = q_3 = 0$이면 다리는 `-Z` 직하 — $p = [0, 0, -(L_1 + L_2 + R_{\text{foot}})] = [0, 0, -0.334]$ m. 이 값이 FK 출력과 일치해야 합니다.

**한계(특이점) 원리**: $\rho < |L_1 - L_2|$ (=`0`) 또는 $\rho > L_1 + L_2 + R_{\text{foot}}$ (=`0.334`)이면 해가 없거나 무한대 — IK는 **반경 클램프 + `false` 반환**으로 처리하고, $J$ 특이 영역에서는 damping-minimal($J^\top(JJ^\top + \lambda^2 I)^{-1}$)로 우회합니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① FK → IK → FK 왕복 테스트 (gtest 스켈레톤)

```cpp
// test/test_leg_kinematics.cpp (스켈레톤 — 빈칸 채우기)
TEST(LegKinematics, RoundTrip) {
  Vector3d q = /* ROM 내 랜덤: aa ±45°, fe -60°~+120°, kf -155°~-25° */;
  Vector3d p = FK(q);                       // ___ : 1단계 FK 구현
  Vector3d q2; bool ok = IK(p, q2);        // ___ : IK 구현
  EXPECT_TRUE(ok);
  EXPECT_LT((q - q2).norm(), 1e-5);        // 왕복 오차 게이트
}
TEST(LegKinematics, UnreachableClamp) {
  Vector3d p_far(0, 0, -1.0);              // 도달 불가 (0.334 m 초과)
  Vector3d q; EXPECT_FALSE(IK(p_far, q));  // 클램프/거부 확인
}
```

### ② 임피던스 토크 단위 테스트

정적 평형 검산: 발을 $p_d = [0, 0, -0.334]$에 놓고 $p = p_d$, $\dot p = 0$, $\tau_{\text{ff}} = 0$이면 $\tau = 0$이어야 합니다. 중력 보상 전 기준 — MuJoCo 연동 시 중력 $\tau_g$를 추가 합성합니다.

### ③ `colcon test` 실행

```bash
cd software/ros2_ws
colcon build --packages-select noah_leg_controllers
colcon test --packages-select noah_leg_controllers && colcon test-result --verbose
```

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): FK↔IK 왕복 오차 **`< 1e-5 m`** (ROM 내 랜덤 100점), 특이점/도달 불가 클램핑 `gtest` **PASS**.
2. 검산 문제: $q_2 = q_3 = 0$일 때 FK의 $p_z$는? → `-(0.160 + 0.160 + 0.014) = -0.334 m` — 실수 한 자리만 달라도 실패로 판정.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | IK 해가 두 개 중 반대 가지를 선택 | 무릎 부호 가지 미고정 | ROM(`-155°~-25°`) 내 음수 굽힘 가지로 고정 |
> | 좌/우 다리 IK 부호 반전 | $q_1$ 미러 분기 누락 | 좌 `+` / 우 `-` 분기 (좌표계 `+Y` 좌측) |
> | 발 패드 접지점 오차 | `R_foot` 보정 누락 | FK 마지막에 `R_foot = 14 mm` 벡터 보정 추가 |
> | 특이점에서 토크 발산 | IK 실패 처리 없음 | 반경 클램프 + damping-minimal 우회 |
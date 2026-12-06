# 레고 설명서 1C-4: QDD 기구학 & MIT 임피던스 제어기

목표: 5010 모터 로터 각도와 `7.0:1` 헤링본 유성감속기 출력 관절 각도를 변환하고, MIT 임피던스 법칙과 과열 보호(열 디레이팅)를 구현합니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) (`§1, §3`) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 보드 없이 호스트 자가 채점기(`grade.ps1 4`)로 즉시 검증할 수 있습니다.

---

## 0단계: 파일 열기

👉 **[impedance_controller.h](../include/core/impedance_controller.h#L18-L82)**

* `JointKinematics` 구조체 안의 함수 4개(`18~39번 줄`)와 구조체 바깥 함수 3개(`49~82번 줄`)를 채웁니다.
* `10~14번 줄`의 변수들(`gear_ratio`, `efficiency`, `kt_nm_per_a`, `joint_zero_rotor_rad`, `rotor_sign`)은 이미 준비되어 있습니다.

---

## 1단계: 이번 단계에서 새로 배우는 C++ 문법 4가지

1. **구조체 안의 멤버 함수**:
   * `JointKinematics` 안에 적힌 함수들은 같은 구조체의 변수(`gear_ratio`, `efficiency` 등)를 별도 선언 없이 바로 쓸 수 있습니다.
2. **점(`.`)으로 꺼내 쓰기**:
   * 바깥 함수에서 넘겨받은 객체는 `cmd.kp`, `kin.joint_torque_to_iq(...)`처럼 `.`을 찍어 부릅니다.
3. **유용한 수학 도우미**:
   * `std::fabs(x)` → 실수 `x`의 절댓값 $|x|$
   * `std::max(a, b)` → 둘 중 큰 값 (음수 전류 한계 막을 때 `std::max(0.0f, i_limit_a)`)
   * `std::isnan(x)` → `x`가 `NaN`인지 확인
4. **논리합(`||`)으로 포화 판정하기**:
   * `bool` 변수에 `(조건A) || (조건B)`를 넣으면 둘 중 하나만 참이어도 `true`가 됩니다.

---

## 2단계: 쉬운 순서대로 직접 짜보기 (`___` 빈칸 채우기)

### ① 79~82번 줄: `make_bumpless_hold_command` (워밍업!)
모터 모드를 켜는 순간 `p_des = 0`이면 다리가 0점으로 강하게 튕깁니다. 현재 위치(`current_q_rad`)를 목표 위치로 넣고 게인(`kp`, `kd`, `t_ff`)은 모두 `0`으로 두어 부드럽게 진입합니다.
```cpp
inline MITCommand make_bumpless_hold_command(float current_q_rad) {
    MITCommand cmd{};
    cmd.p_des = ___;
    cmd.v_des = 0.0f;
    cmd.kp = ___;
    cmd.kd = ___;
    cmd.t_ff = 0.0f;
    return cmd;
}
```

### ②~⑤ 18~39번 줄: `JointKinematics` 좌표/토크 변환 4형제
* 스타터 헤더 기본값 `gear_ratio = 6.0f` *(호스트 채점 호환; 프로덕션 `1C-0`은 `kDefaultGearRatio = 7.0f` 주입)*, 효율 `efficiency = 0.88`, 토크 상수 `kt_nm_per_a = 0.025`, 부호 `rotor_sign = ±1.0`.
```cpp
    float rotor_to_joint_pos(float rotor_rad) const {
        return ((rotor_rad - ___) * rotor_sign) / ___;  // 0점 오프셋 빼고 감속비로 나누기
    }

    float rotor_to_joint_vel(float rotor_vel_rad_s) const {
        return (___ * rotor_sign) / gear_ratio;
    }

    float iq_to_joint_torque(float iq_a) const {
        return (iq_a * rotor_sign) * ___ * ___ * ___;   // Kt * gear_ratio * efficiency
    }

    float joint_torque_to_iq(float tau_joint_nm) const {
        const float denom = kt_nm_per_a * gear_ratio * efficiency;
        if (denom <= 0.0f) {
            return 0.0f;
        }
        return (___ / denom) * rotor_sign;
    }
```

### ⑥ 49~57번 줄: `compute_thermal_derate_scale` (과열 보호)
`75°C` 이하에서는 `1.0` (100% 출력), `75~90°C` 사이에서는 선형으로 줄어들다가 `90°C` 이상에서는 `0.0` (출력 차단)이 됩니다. (`NaN`이면 `1.0f` 반환)
```cpp
inline float compute_thermal_derate_scale(float temp_c, float warn_c = 75.0f, float trip_c = 90.0f) {
    if (std::isnan(temp_c)) { return 1.0f; }
    if (temp_c <= warn_c)   { return ___; }
    if (temp_c >= trip_c)   { return ___; }
    return 1.0f - ((temp_c - ___) / (trip_c - warn_c));
}
```

### ⑦ 60~76번 줄: `compute_mit_impedance` (핵심 제어기)
$$\tau_{\text{raw}} = K_p (p_{\text{des}} - q) + K_d (v_{\text{des}} - \dot{q}) + \tau_{\text{ff}}$$
* 현재 각도 `q`가 목표 `p_des`보다 크면 `(p_des - q) < 0`이 되어 **반대 방향 복원 토크**가 걸립니다!
```cpp
inline ImpedanceOutput compute_mit_impedance(
    const MITCommand& cmd,
    float q_joint_rad,
    float q_dot_joint_rad_s,
    const JointKinematics& kin,
    float i_limit_a,
    float tau_limit_nm,
    float thermal_scale = 1.0f) {
    ImpedanceOutput out{};
    const float raw_tau = cmd.kp * (cmd.p_des - ___) +
                          cmd.kd * (cmd.v_des - ___) +
                          cmd.t_ff;

    const float clamped_tau = std::clamp(raw_tau, -tau_limit_nm, tau_limit_nm);
    const float raw_iq = kin.joint_torque_to_iq(___);
    const float eff_i_limit = std::max(0.0f, i_limit_a) * std::clamp(thermal_scale, 0.0f, 1.0f);
    const float clamped_iq = std::clamp(raw_iq, -___, ___);

    out.current_saturated = (std::fabs(raw_iq) > eff_i_limit) || (std::fabs(raw_tau) > tau_limit_nm);
    out.iq_des_a = ___;
    out.tau_joint_nm = kin.iq_to_joint_torque(___);
    return out;
}
```

---

## 3단계: 저장(`Ctrl + S`)하고 확인받기

1. **`Ctrl + S`** 로 저장합니다.
2. 터미널에서 아래 명령을 실행하거나, 채팅창에 **`"1C-4 채점해줘"`** 라고 입력하세요!
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 4
   ```
   *(합격 기준: `[PASS] Stage 1C-4 (17/17)`)*

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 아밍(`0xFC`) 직후 모터가 `0 rad` 원점으로 강하게 튕김 | `make_bumpless_hold_command`에서 `p_des = 0.0f` 또는 `kp > 0` 유지 | `p_des = current_q_rad`, `kp = kd = t_ff = 0.0f` 설정 확인 |
> | `75~90 °C` 열 디레이팅 구간에서 전류 제한이 음수로 뒤집힘 | `std::clamp(thermal_scale, 0.0f, 1.0f)` 또는 `std::isnan` 방어 누락 | `temp_c >= 90.0f` 시 `0.0f`, `NaN` 시 `1.0f` 반환 |
> | `joint_torque_to_iq` 0 나눗셈 발생 | `kt * gear_ratio * efficiency <= 0` 체크 누락 | `denom <= 0.0f` 가드 유지 (`1C-0` 프로덕션 `7.0:1`에서도 동일 적용) |

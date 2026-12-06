# 레고 설명서 1C-5: 안전 감독기 상태머신 (`SafetySupervisor`)

목표: 24V 과전압·저전압, MOSFET 과열, 엔코더 이상, 그리고 CAN 통신 두절 시 로봇 다리가 갑자기 꺾이거나 보드가 타지 않도록 결정론적 안전 상태머신(FSM)을 완성합니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) (`§3`) · [../../../SECURITY.md](../../../SECURITY.md) (`§2`) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 보드 없이 호스트 자가 채점기(`grade.ps1 5`)로 즉시 검증할 수 있습니다.

---

## 0단계: 파일 열기

👉 **[safety_supervisor.h](../include/core/safety_supervisor.h#L70-L105)**

* `8~54번 줄`의 상태/폴트/설정 구조체와 `113~124번 줄`의 내부 저장소(`state_`, `faults_`, `can_armed_`, `last_can_cmd_ms_`, `damp_enter_ms_`, `latch_fault`)는 이미 준비되어 있습니다.
* 우리는 `70~105번 줄`의 메서드 7개 안쪽만 채웁니다.

---

## 1단계: 이번 단계에서 새로 배우는 C++ 문법 4가지

1. **클래스 기억 장치 (`_`가 붙은 멤버 변수)**:
   * `state_`, `faults_`, `can_armed_`, `last_can_cmd_ms_`, `damp_enter_ms_`는 함수가 끝나도 값이 사라지지 않고 계속 기억됩니다.
2. **`enum class` 이름 쓰기**:
   * 상태 이름은 `ActuatorState::kDisarmed`, `ActuatorState::kArmedMit`, `ActuatorState::kPassiveDamp`, `ActuatorState::kFaultLatched`처럼 `::`로 구분해 씁니다.
3. **논리곱(`&&`), 부정(`!`), 폴트 비트 켜기(`|=`)**:
   * `A && B`: 둘 다 참일 때만 참. `!tel.encoder_ok`: 엔코더가 정상이 **아닐** 때 참.
   * `faults_ |= kFaultCanWatchdog;`: 기존 폴트를 지우지 않고 새 폴트 깃발을 추가합니다.
4. **비상 정지 도우미 `latch_fault(폴트플래그)`**:
   * `113번 줄`에 이미 만들어진 함수로, 부르면 `faults_`에 기록하고 `can_armed_ = false`, `state_ = ActuatorState::kFaultLatched`로 즉시 전환합니다.

---

## 2단계: 상태 전이도 & 쉬운 순서대로 직접 짜보기 (`___` 빈칸 채우기)

```mermaid
stateDiagram-v2
    [*] --> kDisarmed
    kDisarmed --> kArmedMit : request_arm() 성공\n(faults==0, cal, enc, kVmOk)
    kArmedMit --> kDisarmed : request_disarm()
    kArmedMit --> kPassiveDamp : CAN 워치독 초과 (>200ms)
    kPassiveDamp --> kArmedMit : notify_can_command()
    kPassiveDamp --> kDisarmed : damp 시간 만료 (>=200ms)\n+ kFaultCanWatchdog
    kArmedMit --> kFaultLatched : OVP / OTP / OCP / nFAULT / UVP / EncErr
    kPassiveDamp --> kFaultLatched : OVP / OTP / OCP / nFAULT / UVP / EncErr
    kDisarmed --> kFaultLatched : OVP / OTP / OCP / nFAULT
    kFaultLatched --> kDisarmed : clear_faults()\n(물리 폴트 해소 시)
```

### ① 103~105번 줄: `outputs_enabled` (워밍업 1줄!)
모터 출력(MOSFET PWM)은 `kArmedMit` 또는 `kPassiveDamp` 상태일 때만 켜져야 합니다.
```cpp
    bool outputs_enabled() const {
        return state_ == ___ || state_ == ___;
    }
```

### ② 70~73번 줄: `classify_power` (전원 상태 4단 분류)
USB-C만 꽂았을 때(`VBUS < 6 V`)는 폴트를 띄우지 않고 무장(`Arm`)만 조용히 막기 위해 구분합니다.
```cpp
    PowerStatus classify_power(float vbus_v) const {
        if (vbus_v < cfg_.vbus_usb_only_max_v) return PowerStatus::kUsbOnly;
        if (vbus_v < cfg_.vbus_arm_min_v)      return ___;
        if (vbus_v > cfg_.vbus_ovp_trip_v)     return ___;
        return PowerStatus::kVmOk;
    }
```

### ③ 83~84번 줄: `request_disarm` & ④ 87~89번 줄: `notify_can_command`
```cpp
    void request_disarm() {
        can_armed_ = false;
        if (state_ != ActuatorState::kFaultLatched) {
            state_ = ___;
        }
    }

    void notify_can_command(uint32_t now_ms) {
        last_can_cmd_ms_ = ___;
        if (state_ == ActuatorState::kPassiveDamp && faults_ == kFaultNone) {
            state_ = ___;
        }
    }
```

### ⑤ 92~95번 줄: `clear_faults` (안전할 때만 폴트 해제!)
`DRV_nFAULT`가 아직 Active거나, 전압이 여전히 OVP(`> 30.5 V`)거나, 온도가 여전히 OTP(`>= 90 °C`, `NaN` 아닐 때)면 `false`를 반환해 해제를 거부합니다!
```cpp
    bool clear_faults(const SafetyTelemetry& tel) {
        if (tel.drv_nfault_active) return false;
        if (tel.vbus_v > cfg_.vbus_ovp_trip_v) return false;
        if (!std::isnan(tel.temp_c) && tel.temp_c >= ___) return false;
        faults_ = kFaultNone;
        can_armed_ = false;
        state_ = ___;
        return true;
    }
```

### ⑥ 76~80번 줄: `request_arm` (무장 요청 검증)
```cpp
    bool request_arm(const SafetyTelemetry& tel, bool from_can) {
        update(tel);
        if (faults_ != kFaultNone) return false;
        if (!tel.calibrated || !___) return false;
        if (classify_power(tel.vbus_v) != ___) return false;
        state_ = ActuatorState::kArmedMit;
        can_armed_ = from_can;
        last_can_cmd_ms_ = ___;
        return true;
    }
```

### ⑦ 98~100번 줄: `update` (상시 감시 + CAN 워치독)
```cpp
    void update(const SafetyTelemetry& tel) {
        if (tel.vbus_v > cfg_.vbus_ovp_trip_v)                              { latch_fault(kFaultOvp); }
        if (!std::isnan(tel.temp_c) && tel.temp_c >= cfg_.temp_otp_trip_c) { latch_fault(kFaultOtp); }
        if (tel.max_phase_abs_a > cfg_.phase_ocp_trip_a)                   { latch_fault(___); }
        if (tel.drv_nfault_active)                                         { latch_fault(___); }
        if (!tel.encoder_ok && outputs_enabled())                          { latch_fault(kFaultEncInvalid); }

        if (state_ == ActuatorState::kArmedMit) {
            if (tel.vbus_v < cfg_.vbus_uvp_trip_v) { latch_fault(kFaultUvp); return; }
            if (can_armed_ && (tel.now_ms - last_can_cmd_ms_) > cfg_.can_watchdog_ms) {
                state_ = ___;
                damp_enter_ms_ = tel.now_ms;
            }
        } else if (state_ == ActuatorState::kPassiveDamp) {
            if (tel.vbus_v < cfg_.vbus_uvp_trip_v) { latch_fault(kFaultUvp); return; }
            if ((tel.now_ms - damp_enter_ms_) >= cfg_.passive_damp_ms) {
                faults_ |= ___;
                can_armed_ = false;
                state_ = ActuatorState::kDisarmed;
            }
        }
    }
```

---

## 3단계: 저장(`Ctrl + S`)하고 확인받기

1. **`Ctrl + S`** 로 저장합니다.
2. 터미널에서 아래 명령을 실행하거나, 채팅창에 **`"1C-5 채점해줘"`** 라고 입력하세요!
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 5
   ```
   *(합격 기준: `[PASS] Stage 1C-5 (17/17)`)*

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | USB-C `5V`만 꽂은 상태에서 아밍(`0xFC`)이 허용됨 | `VBUS < 6 V` 아밍 차단 조건 누락 | `request_arm`에서 `tel.vbus_v < cfg_.vbus_min_v` 시 즉시 거부 ([SECURITY.md](../../../SECURITY.md) §2) |
> | CAN 통신 끊김 후 `kPassiveDamp`에서 `kDisarmed`로 안 넘어감 | `damp_enter_ms_` 타임아웃(`200 ms`) 경과 비교 누락 | `now_ms - damp_enter_ms_ >= cfg_.passive_damp_ms` 조건 확인 |
> | 폴트 해제(`0xFB`) 시 고장 원인이 남았는데도 바로 풀림 | `fault_latched` 원인(`VBUS > 30.5 V`, `temp >= 90 °C`, `nFAULT`) 잔존 확인 누락 | 현재 텔레메트리가 모두 정상 범위일 때만 `kDisarmed` 복귀 허용 |

# 레고 설명서 1C-6: PC 측 MIT-CAN 코덱 & 가상 액추에이터 벤치

목표: C++로 완성한 MIT 8-Byte CAN 프로토콜([GUIDE_1C3](GUIDE_1C3_MIT_CAN.md))과 QDD 1축 동역학을 Python으로 옮겨, 실물 보드 없이 PC에서 폐루프 스텝 응답·백드라이브·워치독 시뮬레이션을 돌립니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) (`§5`) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 보드 없이 `pytest`와 `--interface virtual` 가상 시뮬레이터로 즉시 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[mit_can.py](../../../software/leg_controller/mit_can.py#L48-L77)** (`48~77번 줄` 함수 8개)
2. 👉 **[virtual_actuator.py](../../../software/leg_controller/virtual_actuator.py#L41-L45)** (`handle_can_frame`, `step` 메서드 2개)

---

## 1단계: C++에서 넘어올 때 알아야 할 Python 문법 5가지

1. **중괄호 `{}`와 세미콜론 `;` 없음 → 콜론(`:`) + 스페이스 4칸 들여쓰기!**
2. **논리/참거짓 키워드**: `&&` → `and`, `||` → `or`, `!` → `not`, `true/false` → `True/False`, `nullptr` → `None`.
3. **`raise NotImplementedError(...)` 지우고 작성하기**: 잘못된 길이가 들어오면 `if len(data) != 8: raise ValueError("Expected 8 bytes")`.
4. **범위 가두기 & 바이트 배열**:
   * `std::clamp(x, a, b)` → `max(a, min(b, x))`
   * `uint8_t out[8]` → `bytes([b0, b1, b2, b3, b4, b5, b6, b7])`
5. **클래스 내부 변수에는 항상 `self.` 붙이기**: `self.pos_rad`, `self.armed`, `self.cmd`.

---

## 2단계: `___` 빈칸 채우기

### Part A. `mit_can.py` ([mit_can.py](../../../software/leg_controller/mit_can.py#L48-L77))

```python
def float_to_uint(x: float, x_min: float, x_max: float, bits: int) -> int:
    clamped = max(x_min, min(x_max, x))
    span = x_max - x_min
    max_int = (1 << bits) - 1
    scaled = ((clamped - ___) * max_int) / ___
    return int(scaled + 0.5) & max_int


def uint_to_float(x_int: int, x_min: float, x_max: float, bits: int) -> float:
    max_int = (1 << bits) - 1
    span = x_max - x_min
    return ((x_int & max_int) * ___) / max_int + ___


def pack_special_frame(cmd: MITSpecialFrame) -> bytes:
    return bytes([0xFF] * 7 + [int(___) & 0xFF])


def detect_special_frame(data: bytes) -> MITSpecialFrame | None:
    if len(data) != 8 or any(b != 0xFF for b in data[:7]):
        return None
    try:
        return MITSpecialFrame(data[___])
    except ValueError:
        return None
```

* `pack_mit_cmd` / `unpack_mit_cmd` / `pack_mit_reply` / `unpack_mit_reply`는 **1C-3**에서 짠 C++ 비트 시프트(`>> 8`, `>> 4`, `& 0x0F`, `& 0xFF`)와 완전히 똑같습니다!
  ```python
  def pack_mit_cmd(cmd: MITCommand, lim: MITLimits = MITLimits()) -> bytes:
      p_int = float_to_uint(cmd.p_des, lim.p_min, lim.p_max, 16)
      v_int = float_to_uint(cmd.v_des, lim.v_min, lim.v_max, 12)
      kp_int = float_to_uint(cmd.kp, lim.kp_min, lim.kp_max, 12)
      kd_int = float_to_uint(cmd.kd, lim.kd_min, lim.kd_max, 12)
      t_int = float_to_uint(cmd.t_ff, lim.t_min, lim.t_max, 12)
      return bytes([
          (p_int >> 8) & 0xFF, p_int & 0xFF,
          (v_int >> ___) & 0xFF, ((v_int & 0x0F) << 4) | ((kp_int >> ___) & 0x0F),
          kp_int & 0xFF, (kd_int >> ___) & 0xFF,
          ((kd_int & 0x0F) << 4) | ((t_int >> ___) & 0x0F), t_int & 0xFF,
      ])
  ```
  *(나머지 `unpack_mit_cmd`, `pack_mit_reply`, `unpack_mit_reply`도 같은 패턴으로 채워보세요!)*

---

### Part B. `virtual_actuator.py` ([virtual_actuator.py](../../../software/leg_controller/virtual_actuator.py#L41-L45))

1. **`handle_can_frame(self, arb_id, data)`**:
   * `if arb_id != can_rx_id(self.node_id) or len(data) != 8: return None`
   * `special = detect_special_frame(data)`에 따라 `ENTER_MOTOR_MODE` (`self.armed = True`, `self.cmd = MITCommand(p_des=self.pos_rad)`), `EXIT_MOTOR_MODE`, `ZERO_POSITION`, `CLEAR_FAULTS` 처리.
   * 일반 프레임이면 `self.cmd = unpack_mit_cmd(data)`, `self.last_cmd_time_s = self.sim_time_s` (`self.passive_damp` 중이었다면 `self.armed = True` 복귀).
   * 마지막에 `return can_tx_id(self.node_id), pack_mit_reply(MITReply(...))`.
2. **`step(self, dt_s, external_load_nm=0.0)`**:
   * `self.sim_time_s += dt_s`
   * 워치독: `if self.armed and (self.sim_time_s - self.last_cmd_time_s) > self.watchdog_s:` → `self.armed = False`, `self.passive_damp = True`, `self.fault_nibble |= 0x04`.
   * 토크 계산 후 `self.tau_limit_nm` 및 `self.i_limit_a * self.kt_nm_per_a * self.gear_ratio * self.efficiency`로 클램핑 → `self.torque_nm`.
   * 오일러 물리 적분:
     ```python
     net_tau = self.torque_nm + external_load_nm - self.viscous_damping * self.vel_rad_s
     acc = net_tau / ___
     self.vel_rad_s += acc * ___
     self.pos_rad += self.vel_rad_s * ___
     ```

---

## 3단계: 저장(`Ctrl + S`)하고 확인받기

1. 두 파일을 **`Ctrl + S`** 로 저장합니다.
2. 터미널에서 아래 두 명령을 실행하거나, 채팅창에 **`"1C-6 채점해줘"`** 라고 입력하세요!
   ```powershell
   python -m pytest software/leg_controller/tests -v
   python software/leg_controller/bench_cli.py --interface virtual --mode sine --duration 1.0
   ```
   *(합격 기준: `3 passed` 및 사인파 추종 텔레메트리 출력)*

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `pack_mit_cmd` / `unpack_mit_cmd` 왕복 오차 초과 | Python 비트 시프트 우선순위 또는 `& 0xFF` 마스킹 누락 | C++ `1C-3` 코덱과 동일하게 `(v_int >> 4) & 0xFF` 형태 확인 |
> | `virtual_actuator.py` 워치독 테스트 실패 | `self.last_cmd_time_s` 미갱신 또는 `0x04` fault nibble 누락 | 일반 프레임 수신 시 `last_cmd_time_s` 갱신, `200 ms` 초과 시 `passive_damp = True` + `fault_nibble \|= 0x04` |
> | `step()` 시뮬레이션 수치 발산 | `dt_s` 과대 또는 토크 클램프(`tau_limit_nm`) 누락 | `tau_limit_nm` 및 전류 기반 토크 한계 이중 클램핑 적용 |

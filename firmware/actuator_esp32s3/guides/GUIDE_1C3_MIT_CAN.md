# 레고 설명서 1C-3: MIT Mini Cheetah 8-Byte CAN 프로토콜

목표: 1 Mbps CAN 2.0A 프레임 **8바이트(64비트)** 안에 5개의 실수(`p_des`, `v_des`, `kp`, `kd`, `t_ff`)와 액추에이터 응답을 오차 없이 비트 패킹합니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) (`§3`) · [../../../contracts/icd_electrical_can.md](../../../contracts/icd_electrical_can.md) (`§4`) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 보드 없이 호스트 자가 채점기(`grade.ps1 3`)로 즉시 검증할 수 있습니다.

---

## 0단계: 파일 열기

👉 **[mit_can_codec.h](../include/core/mit_can_codec.h#L49-L122)**

* `8~45번 줄`(`MITLimits`, `MITCommand`, `MITState`)과 `124~130번 줄`(CAN ID 계산)은 이미 완성되어 있으니 `49~122번 줄`만 채웁니다.

---

## 1단계: 이번 단계에서 새로 배우는 C++ 문법 5가지

1. **범위 가두기(`std::clamp`) & 반올림(`+ 0.5f`)**:
   * `std::clamp(x, x_min, x_max)`는 `x`가 최솟값보다 작으면 최솟값, 최댓값보다 크면 최댓값으로 잘라줍니다.
   * 정수로 바꿀 때 `static_cast<uint32_t>(scaled + 0.5f)`처럼 `0.5f`를 더해야 사사오입 반올림이 됩니다 (버림하면 1 LSB 오차 발생!).
2. **삼항 연산자 `(조건) ? 참값 : 거짓값`**:
   * `(bits >= 32) ? 0xFFFFFFFFu : ((1u << bits) - 1u)` → `bits`가 `16`이면 `65535`, `12`이면 `4095`가 됩니다.
3. **배열(`data[0] ~ data[7]`) & `for` 반복문**:
   * `for (int i = 0; i < 7; ++i)`는 `i`를 `0`부터 `6`까지 1씩 늘리며 7번 반복합니다.
4. **`switch` 분기문**:
   * `switch (data[7]) { case 0xFCu: return ...; }`처럼 값에 따라 여러 갈래로 나눕니다.
5. **참조(`&`) 바구니 채우기**:
   * `MITCommand& out`은 호출한 쪽이 건네준 빈 상자이므로 `out.p_des = ...;`로 직접 채웁니다.

---

## 2단계: 쉬운 순서대로 직접 짜보기 (`___` 빈칸 채우기)

### ① 49~55번 줄: `float_to_uint` & ② 58~64번 줄: `uint_to_float`
실수 $[x_{\min}, x_{\max}]$ 구간을 `bits`비트 정수 $[0, 2^{\text{bits}}-1]$로 양자화/복원합니다.
```cpp
inline uint32_t float_to_uint(float x, float x_min, float x_max, int bits) {
    const float clamped = std::clamp(x, x_min, x_max);
    const float span = x_max - x_min;
    const uint32_t max_int = (bits >= 32) ? 0xFFFFFFFFu : ((1u << bits) - 1u);
    const float scaled = ((clamped - ___) * static_cast<float>(max_int)) / ___;
    return static_cast<uint32_t>(scaled + 0.5f) & max_int;
}

inline float uint_to_float(uint32_t x_int, float x_min, float x_max, int bits) {
    const uint32_t max_int = (bits >= 32) ? 0xFFFFFFFFu : ((1u << bits) - 1u);
    const float span = x_max - x_min;
    return (static_cast<float>(x_int & max_int) * ___) / static_cast<float>(max_int) + ___;
}
```

### ③ 73~78번 줄: `encode_mit_special_frame` & ④ 67~70번 줄: `detect_mit_special_frame`
앞 7바이트(`0..6`)가 모두 `0xFFu`이고, 마지막 `out[7]`이 `0xFC`(Enter), `0xFD`(Exit), `0xFE`(Zero), `0xFB`(Clear)입니다.
```cpp
inline void encode_mit_special_frame(MITSpecialFrame cmd, uint8_t out[8]) {
    for (int i = 0; i < 7; ++i) {
        out[i] = ___;
    }
    out[7] = static_cast<uint8_t>(cmd);
}

inline MITSpecialFrame detect_mit_special_frame(const uint8_t data[8]) {
    for (int i = 0; i < 7; ++i) {
        if (data[i] != ___) {
            return MITSpecialFrame::kNone;
        }
    }
    switch (data[7]) {
        case 0xFCu: return MITSpecialFrame::kEnterMotorMode;
        case 0xFDu: return ___;
        case 0xFEu: return ___;
        case 0xFBu: return ___;
        default:    return MITSpecialFrame::kNone;
    }
}
```

### ⑤ 81~90번 줄: `encode_mit_command` & ⑥ 93~100번 줄: `decode_mit_command`
`16 + 12 + 12 + 12 + 12 = 64 bits`입니다. **Byte 3**과 **Byte 6**에서 12비트 값 2개가 반(4비트씩)으로 갈라집니다!
```text
B0: p[15:8] | B1: p[7:0] | B2: v[11:4] | B3: [ v[3:0] | kp[11:8] ]
B4: kp[7:0] | B5: kd[11:4] | B6: [ kd[3:0] | t[11:8] ] | B7: t[7:0]
```
```cpp
inline void encode_mit_command(const MITCommand& cmd, uint8_t out[8], const MITLimits& lim = MITLimits{}) {
    const uint32_t p_int  = float_to_uint(cmd.p_des, lim.p_min,  lim.p_max,  16);
    const uint32_t v_int  = float_to_uint(cmd.v_des, lim.v_min,  lim.v_max,  12);
    const uint32_t kp_int = float_to_uint(cmd.kp,    lim.kp_min, lim.kp_max, 12);
    const uint32_t kd_int = float_to_uint(cmd.kd,    lim.kd_min, lim.kd_max, 12);
    const uint32_t t_int  = float_to_uint(cmd.t_ff,  lim.t_min,  lim.t_max,  12);

    out[0] = static_cast<uint8_t>((p_int >> 8) & 0xFFu);
    out[1] = static_cast<uint8_t>(p_int & 0xFFu);
    out[2] = static_cast<uint8_t>((v_int >> ___) & 0xFFu);
    out[3] = static_cast<uint8_t>(((v_int & 0x0Fu) << 4) | ((kp_int >> ___) & 0x0Fu));
    out[4] = static_cast<uint8_t>(kp_int & 0xFFu);
    out[5] = static_cast<uint8_t>((kd_int >> ___) & 0xFFu);
    out[6] = static_cast<uint8_t>(((kd_int & 0x0Fu) << 4) | ((t_int >> ___) & 0x0Fu));
    out[7] = static_cast<uint8_t>(t_int & 0xFFu);
}

inline void decode_mit_command(const uint8_t in[8], MITCommand& out, const MITLimits& lim = MITLimits{}) {
    const uint32_t p_int  = (static_cast<uint32_t>(in[0]) << 8) | in[1];
    const uint32_t v_int  = (static_cast<uint32_t>(in[2]) << ___) | (in[3] >> 4);
    const uint32_t kp_int = (static_cast<uint32_t>(in[3] & 0x0Fu) << ___) | in[4];
    const uint32_t kd_int = (static_cast<uint32_t>(in[5]) << ___) | (in[6] >> 4);
    const uint32_t t_int  = (static_cast<uint32_t>(in[6] & 0x0Fu) << ___) | in[7];

    out.p_des = uint_to_float(p_int,  lim.p_min,  lim.p_max,  16);
    out.v_des = uint_to_float(v_int,  lim.v_min,  lim.v_max,  12);
    out.kp    = uint_to_float(kp_int, lim.kp_min, lim.kp_max, 12);
    out.kd    = uint_to_float(kd_int, lim.kd_min, lim.kd_max, 12);
    out.t_ff  = uint_to_float(t_int,  lim.t_min,  lim.t_max,  12);
}
```

### ⑦ 103~112번 줄: `encode_mit_reply` & ⑧ 115~122번 줄: `decode_mit_reply`
```text
B0: [ fault_nibble[3:0] | node_id[3:0] ] | B1..B2: p[15:0]
B3: v[11:4] | B4: [ v[3:0] | t[11:8] ]   | B5: t[7:0]
B6: vbus_v * 5.0 (0.2 V/LSB)             | B7: temp_c (1 degC/LSB)
```
```cpp
inline void encode_mit_reply(const MITState& st, uint8_t out[8], const MITLimits& lim = MITLimits{}) {
    const uint32_t p_int = float_to_uint(st.pos,    lim.p_min, lim.p_max, 16);
    const uint32_t v_int = float_to_uint(st.vel,    lim.v_min, lim.v_max, 12);
    const uint32_t t_int = float_to_uint(st.torque, lim.t_min, lim.t_max, 12);

    out[0] = static_cast<uint8_t>(((st.fault_nibble & 0x0Fu) << ___) | (st.node_id & 0x0Fu));
    out[1] = static_cast<uint8_t>((p_int >> 8) & 0xFFu);
    out[2] = static_cast<uint8_t>(p_int & 0xFFu);
    out[3] = static_cast<uint8_t>((v_int >> 4) & 0xFFu);
    out[4] = static_cast<uint8_t>(((v_int & 0x0Fu) << 4) | ((t_int >> 8) & 0x0Fu));
    out[5] = static_cast<uint8_t>(t_int & 0xFFu);

    const float vbus_scaled = std::clamp(st.vbus_v * ___, 0.0f, 255.0f);
    const float temp_scaled = std::clamp(st.temp_c,       0.0f, 255.0f);
    out[6] = static_cast<uint8_t>(vbus_scaled + 0.5f);
    out[7] = static_cast<uint8_t>(temp_scaled + 0.5f);
}

inline void decode_mit_reply(const uint8_t in[8], MITState& st, const MITLimits& lim = MITLimits{}) {
    st.fault_nibble = static_cast<uint8_t>((in[0] >> ___) & 0x0Fu);
    st.node_id      = static_cast<uint8_t>(in[0] & 0x0Fu);

    const uint32_t p_int = (static_cast<uint32_t>(in[1]) << 8) | in[2];
    const uint32_t v_int = (static_cast<uint32_t>(in[3]) << 4) | (in[4] >> 4);
    const uint32_t t_int = (static_cast<uint32_t>(in[4] & 0x0Fu) << 8) | in[5];

    st.pos    = uint_to_float(p_int, lim.p_min, lim.p_max, 16);
    st.vel    = uint_to_float(v_int, lim.v_min, lim.v_max, 12);
    st.torque = uint_to_float(t_int, lim.t_min, lim.t_max, 12);
    st.vbus_v = static_cast<float>(in[6]) * ___;  // 0.2 V/LSB 복원
    st.temp_c = static_cast<float>(in[7]);
}
```

---

## 3단계: 저장(`Ctrl + S`)하고 확인받기

1. **`Ctrl + S`** 로 저장합니다.
2. 터미널에서 아래 명령을 실행하거나, 채팅창에 **`"1C-3 채점해줘"`** 라고 입력하세요!
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 3
   ```
   *(합격 기준: `[PASS] Stage 1C-3 (20/20)`)*

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `kp`, `kd`, `t_ff` 디코딩 값이 12비트 경계에서 깨짐 | 빅엔디안 니블 분할(`>> 4`, `<< 4`, `& 0x0F`) 마스킹 오류 | `Byte 3` (`v[3:0] \| kp[11:8]`) 및 `Byte 6` (`kd[3:0] \| t_ff[11:8]`) 시프트 재확인 |
> | 특수 프레임(`0xFC~0xFB`)을 일반 MIT 명령으로 오인 | `Byte 0..6 == 0xFF` 선행 검사 누락 | `detect_mit_special_frame`에서 7바이트 모두 `0xFF`인지 먼저 확인 |
> | `VBUS`/`NTC` 헬스 바이트가 `0`으로만 수신됨 | 응답 프레임 `Byte 6 = 0.2 V/LSB`, `Byte 7 = 1 °C/LSB` 미패킹 | `encode_mit_reply` 끝 2바이트 인코딩 추가 |

# 레고 설명서 1C-2: SPI 비트 프로토콜 (`DRV8323RS` & `MT6701`)

목표: 2진수/16진수와 **비트 연산자(`<<`, `>>`, `&`, `|`, `^`)** 를 익혀 게이트 드라이버 `DRV8323RS`의 16비트 SPI 레지스터와 `MT6701` 엔코더의 24비트 SSI 프레임을 직접 조립·해독합니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) (`§2`) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 보드 없이 호스트 자가 채점기(`grade.ps1 2`)로 즉시 검증할 수 있습니다.

---

## 0단계: 파일 열기

이번 단계는 파일 2개를 순서대로 채웁니다.
1. 먼저 열기: 👉 **[drv8323_regs.h](../include/core/drv8323_regs.h#L61-L136)** (`93~123번 줄`, `138~184번 줄`은 완성본이므로 건드리지 마세요)
2. 다음 열기: 👉 **[crc6_mt6701.h](../include/core/crc6_mt6701.h#L42-L51)** (`29~38번 줄` CRC 테이블은 이미 준비되어 있습니다)

---

## 1단계: 이번 단계에서 새로 배우는 C++ 문법 4가지

1. **정수 크기 & 16진수(`0x...u`)**:
   * `uint8_t`(8비트, `0~255`), `uint16_t`(16비트, `0~65535`), `uint32_t`(32비트). 뒤에 `u`를 붙이면 부호 없는 양수라는 뜻입니다.
   * 16진수 1자리는 2진수 **4비트**입니다: `0xF = 1111` (4비트), `0x3 = 0011` (2비트), `0x3F = 0011_1111` (6비트), `0x07FF = 0111_1111_1111` (11비트).
2. **비트 연산자 5총사**:
   * `x << 11`: 비트를 왼쪽으로 11칸 밀기 (원하는 비트 위치로 옮길 때 사용).
   * `x >> 10`: 비트를 오른쪽으로 10칸 밀기 (윗쪽 비트를 맨 아래로 끌어내릴 때 사용).
   * `x & 0x3Fu`: **마스크(가위질)** — 하위 6비트만 남기고 나머지는 모두 `0`으로 지웁니다.
   * `a | b` / `val |= (1u << 5);`: **합치기 / 스위치 켜기** — 두 비트를 겹쳐 합칩니다.
   * `a ^ b`: **XOR** — 서로 다르면 `1`, 같으면 `0` (CRC 계산에 사용).
3. **표(배열) 꺼내기 & 구조체 칸 채우기**:
   * `kMt6701Crc6Table[idx]` → `idx`번째 값을 꺼냅니다.
   * `Mt6701Frame frame{};` → 빈 결과 상자를 만들고 `frame.raw_angle = ...;`처럼 점(`.`)으로 칸을 채웁니다.
4. **안전한 그릇 옮기기 (`static_cast<uint16_t>(...)`)**:
   * 32비트 계산 결과를 16비트/8비트 변수에 담을 때 컴파일러 경고를 없애주는 변환 껍데기입니다.

---

## 2단계: 쉬운 순서대로 직접 짜보기 (`___` 빈칸 채우기)

### Part A. `DRV8323RS` 16-bit SPI ([drv8323_regs.h](../include/core/drv8323_regs.h#L61-L136))

```text
Bit:   15  | 14 .. 11 | 10 .................. 0
     [ R/W ] [ Reg3:0 ] [    11-bit Data      ]
     0=Write   0x0..0x6   0x000 .. 0x7FF
     1=Read
```

#### ① 74~77번 줄: `drv8323_extract_data` (워밍업 1줄!)
응답 16비트 중 하위 11비트(`[10:0]`)만 오려냅니다 (`0x07FFu` 마스크).
```cpp
inline uint16_t drv8323_extract_data(uint16_t rx_word) {
    return static_cast<uint16_t>(rx_word & ___);
}
```

#### ② 61~65번 줄: `drv8323_make_write_frame` & ③ 68~71번 줄: `drv8323_make_read_frame`
```cpp
inline uint16_t drv8323_make_write_frame(uint8_t reg, uint16_t data11) {
    return static_cast<uint16_t>(
        ((static_cast<uint16_t>(reg) & 0x0Fu) << ___) |  // Reg는 Bit 11부터 시작!
        (data11 & ___));                                  // Data는 하위 11비트
}

inline uint16_t drv8323_make_read_frame(uint8_t reg) {
    return static_cast<uint16_t>(
        (1u << ___) |                                     // Read 비트 = Bit 15
        ((static_cast<uint16_t>(reg) & 0x0Fu) << ___));
}
```

#### ④ 81~91번 줄: `drv8323_build_driver_ctrl` (Reg `0x02`)
`PWM_MODE` (`[6:5]`): `6x PWM`은 `00b`, `3x PWM`은 `01b` (`1u << 5`). `COAST`(`Bit 2`), `BRAKE`(`Bit 1`), `CLR_FLT`(`Bit 0`).
```cpp
inline uint16_t drv8323_build_driver_ctrl(
    bool pwm_mode_6x = true,
    bool coast = false,
    bool brake = false,
    bool clr_flt = false) {
    uint16_t val = 0;
    if (!pwm_mode_6x) { val |= (1u << ___); }
    if (coast)        { val |= (1u << ___); }
    if (brake)        { val |= (1u << ___); }
    if (clr_flt)      { val |= (1u << ___); }
    return static_cast<uint16_t>(val & 0x07FFu);
}
```

#### ⑤ 128~136번 줄: `drv8323_build_csa_ctrl` (Reg `0x06` — **가장 중요!**)
> [!CAUTION]
> **Bit 9 (`VREF_DIV`)는 반드시 `1`로 켜 두어야 합니다!** `0`으로 끄면 단방향 모드가 되어 `1.65 V` 양방향 중점이 무너지고 상전류가 포화됩니다.
> * `CSA_GAIN [7:6]`: `5 V/V`=`0`, `10 V/V`=`1`, `20 V/V`=`2`, `40 V/V`=`3`
> * `CSA_CAL_A/B/C [4:2]`: `cal_all == true`일 때 3개 모두 켜기 (`0x07u << 2`)
> * 검산: `10 V/V, norm` → `0x0243`, `20 V/V, norm` → `0x0283`, `10 V/V, cal` → `0x025F`

```cpp
inline uint16_t drv8323_build_csa_ctrl(
    int gain_vv = 10,
    bool cal_all = false,
    uint8_t sen_lvl = 0x3u) {
    uint16_t gain_code = 0x1u;
    if (gain_vv == 5)       gain_code = 0x0u;
    else if (gain_vv == 10) gain_code = ___;
    else if (gain_vv == 20) gain_code = ___;
    else if (gain_vv == 40) gain_code = ___;

    uint16_t val = static_cast<uint16_t>(
        (1u << ___) |                              // VREF_DIV = 1 (Bit 9 필수!)
        ((gain_code & 0x03u) << ___) |             // CSA_GAIN = Bits [7:6]
        (static_cast<uint16_t>(sen_lvl) & 0x03u)); // SEN_LVL  = Bits [1:0]
    if (cal_all) {
        val |= (___ << 2);                         // CSA_CAL_A/B/C 3비트 모두 1 (0x07u)
    }
    return static_cast<uint16_t>(val & 0x07FFu);
}
```

---

### Part B. `MT6701` 24-bit SSI & CRC-6 ([crc6_mt6701.h](../include/core/crc6_mt6701.h#L42-L51))

```text
Bit:  23 .............. 10 |   9   |   8   |  7 .. 6  |  5 .. 0
     [   Angle D<13:0>   ] | Track | Push  | Field[1:0]| CRC<5:0>
```

#### ⑥ 42~45번 줄: `crc6_mt6701_18bit`
`data18`의 18비트를 **상위 6비트(`>> 12`) → 중간 6비트(`>> 6`) → 하위 6비트** 순서로 `kMt6701Crc6Table`에 통과시킵니다.
```cpp
inline uint8_t crc6_mt6701_18bit(uint32_t data18) {
    uint8_t idx = static_cast<uint8_t>((data18 >> 12) & 0x3Fu);
    uint8_t crc = static_cast<uint8_t>((data18 >> ___) & 0x3Fu);
    idx = static_cast<uint8_t>(crc ^ kMt6701Crc6Table[idx]);

    crc = static_cast<uint8_t>(data18 & ___);
    idx = static_cast<uint8_t>(crc ^ kMt6701Crc6Table[idx]);
    return kMt6701Crc6Table[___];
}
```

#### ⑦ 48~51번 줄: `decode_mt6701_ssi24`
```cpp
inline Mt6701Frame decode_mt6701_ssi24(uint32_t raw24) {
    Mt6701Frame frame{};
    const uint32_t m = raw24 & 0x00FFFFFFu;
    frame.raw_angle = static_cast<uint16_t>((m >> ___) & 0x3FFFu);  // 14비트 각도
    frame.angle_rad = (static_cast<float>(frame.raw_angle) / static_cast<float>(kMt6701Cpr)) * kTwoPi;
    frame.track_loss = ((m >> ___) & 0x01u) != 0u;                  // Bit 9
    frame.push_button = ((m >> ___) & 0x01u) != 0u;                 // Bit 8
    frame.field_status = static_cast<Mt6701FieldStatus>((m >> ___) & 0x03u); // Bits [7:6]
    frame.crc_rx = static_cast<uint8_t>(m & 0x3Fu);
    frame.crc_calc = crc6_mt6701_18bit(m >> ___);                   // 상위 18비트 전달
    frame.crc_ok = (frame.crc_rx == frame.crc_calc);
    return frame;
}
```

---

## 3단계: 저장(`Ctrl + S`)하고 확인받기

1. 두 파일을 **`Ctrl + S`** 로 모두 저장합니다.
2. 터미널에서 아래 명령을 실행하거나, 채팅창에 **`"1C-2 채점해줘"`** 라고 입력하세요!
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 2
   ```
   *(합격 기준: `[PASS] Stage 1C-2 (15/15)`)*

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `DRV8323RS` `0x06` 레지스터가 `0x0043`으로 나와 양방향 전류 센싱 포화 | Bit 9 (`VREF_DIV = 1`) 누락 | `val \|= (1u << 9)` 유지 → `10 V/V` 시 `0x0243` 확인 ([AGENTS.md](../../../AGENTS.md) §4.3) |
> | `MT6701` CRC-6 검증이 정상 프레임에서도 실패 | 18비트 데이터 시프트 방향 또는 다항식 XOR 순서 오류 | 상위 18비트(`[23:6]`) MSB-first CRC-6 테이블/루프 재확인 |
> | SPI 16비트 읽기 프레임에서 상위 주소가 잘림 | R/W 비트(`Bit 15 = 1`) 마스킹 누락 | 읽기 프레임 조립 시 `(1u << 15) \| ((addr & 0x0Fu) << 11)` 확인 |

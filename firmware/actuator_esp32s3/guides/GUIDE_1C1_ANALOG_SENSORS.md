# 레고 설명서 1C-1: 아날로그 센싱 (`VBUS`, `NTC`, 3상 전류)

목표: ESP32-S3의 `ADC1`에서 읽은 **밀리볼트(`mV`)** 값을 `Board1 v1.0`의 실제 저항 분압·서미스터·션트 회로에 맞춰 물리량(`V`, `°C`, `A`)으로 변환합니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) (`§1`) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 보드 없이 호스트 자가 채점기(`grade.ps1 1`)로 즉시 검증할 수 있습니다.

---

## 0단계: 파일 열기

👉 **[analog_sensors.h](../include/core/analog_sensors.h#L19-L43)**

* 위쪽 `1~15번 줄`에는 이미 **부품 상자(상수)**(`kVbusDividerGain = 11.0f`, `kNtcPullupOhm = 10000.0f` 등)가 준비되어 있으니 건드리지 마세요.
* 우리는 `19~43번 줄`의 함수 3개 안쪽(`{ ... }`)만 채웁니다.

---

## 1단계: 오늘 쓸 C++ 기초 문법 딱 4가지

1. **소수 뒤에 `f` 붙이기 & 세미콜론(`;`)**:
   * ESP32-S3가 빠르게 계산하도록 소수 뒤에는 항상 `f`를 붙입니다 (`0.0f`, `0.001f`, `5.0f`).
   * 모든 명령 줄 끝에는 마침표처럼 `;`을 찍습니다.
2. **`(void)변수;` 마개 지우기**:
   * 지금 적힌 `(void)adc_mv;` 같은 줄은 빈칸 상태에서 경고를 막으려는 임시 마개입니다. 구현할 때 **`(void)...;` 줄들과 `return 0.0f;`를 지우고** 새로 적으세요.
3. **중간 계산값 이름표 붙이기 (`const float`)**:
   * 수식이 길면 `const float v_adc = adc_mv * 0.001f;`처럼 나눠 적으면 훨씬 안 헷갈립니다.
4. **예외 걸러내기 (`if`, `||`) & 자연로그 (`std::log`)**:
   * `||`는 **또는(OR)** 입니다 (`Shift + \` 두 번).
   * 자연로그 $\ln(x)$는 C++에서 `std::log(x)`라고 씁니다.

---

## 2단계: 쉬운 순서대로 직접 짜보기 (`___` 빈칸 채우기)

`2번(온도)`보다 **`1번(전압)` → `3번(전류)` → `2번(온도)`** 순서가 훨씬 쉽습니다.

### ① 19~22번 줄: `vbus_from_adc_mv` (배터리 전압 계산)
`VM`이 `R1 = 100 kΩ` / `R2 = 10 kΩ`로 분압되어 $V_{\text{ADC}} = V_{\text{VM}} / 11$ 입니다.
`adc_mv`를 `0.001f` 곱해 볼트(`V`)로 바꾼 뒤 분압비 상수(`kVbusDividerGain`)를 곱하세요. *(검산: `2181.82 mV` → `24.0 V`)*

```cpp
inline float vbus_from_adc_mv(float adc_mv) {
    if (adc_mv <= 0.0f) {
        return 0.0f;
    }
    return (adc_mv * 0.001f) * ___;   // 9번 줄의 분압비 상수 이름
}
```

### ② 33~43번 줄: `phase_current_from_so_mv` (모터 상전류 계산)
무부하 중점(`offset_mv`, `1650 mV`)에서 얼마나 변했는지 뺀 뒤 볼트로 바꾸고(`* 0.001f`), `앰프이득 × 션트저항`으로 나눕니다:
$$I_{\text{phase}} = \frac{(V_{\text{SOx}} - V_{\text{offset}}) \times 0.001}{G_{\text{CSA}} \cdot R_{\text{shunt}}}$$
*(검산: `5 mΩ`, `10 V/V`에서 `2150 mV` → `+10.0 A`, `1150 mV` → `-10.0 A`)*

```cpp
inline float phase_current_from_so_mv(
    float so_mv,
    float offset_mv = 1650.0f,
    float gain_vv = 10.0f,
    float r_shunt_ohm = 0.005f) {
    const float denom = gain_vv * r_shunt_ohm;
    if (denom <= 0.0f) {
        return 0.0f;  // 0으로 나누기 방지
    }
    const float diff_v = (___ - ___) * 0.001f;  // 측정값(so_mv)에서 기준점(offset_mv) 빼기
    return diff_v / ___;
}
```

### ③ 26~30번 줄: `ntc_celsius_from_adc_mv` (MOSFET 온도 계산)
`+3V3 (vcc_mv)` — `R14 (10k)` — `ADC` — `NTC (10k@25°C, B=3380K)` — `GND` 회로입니다.
* 단선/쇼트(`adc_mv <= 5.0f` 또는 `adc_mv >= vcc_mv - 5.0f`)면 `std::numeric_limits<float>::quiet_NaN()`을 반환해 `ln(0)`이나 `0` 나눗셈을 막습니다.
* 검산: `1650 mV` → `25.0 °C`, `800 mV` → `약 58.1 °C`.

```cpp
inline float ntc_celsius_from_adc_mv(float adc_mv, float vcc_mv = 3300.0f) {
    if (adc_mv <= 5.0f || adc_mv >= (___ - 5.0f)) {
        return std::numeric_limits<float>::quiet_NaN();
    }
    const float r_ntc = kNtcPullupOhm * (adc_mv / (vcc_mv - ___));
    const float inv_t = (1.0f / (25.0f + kKelvinOffset)) +
                        (std::log(r_ntc / ___) / ___);  // 25C 저항 상수, Beta 상수
    return (1.0f / inv_t) - ___;                        // 켈빈 오프셋 상수
}
```

---

## 3단계: 저장(`Ctrl + S`)하고 확인받기

1. **`Ctrl + S`** 로 파일을 저장합니다.
2. 터미널에서 아래 명령을 실행하거나, 채팅창에 **`"1C-1 채점해줘"`** 라고 입력하세요!
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 1
   ```
   *(합격 기준: `[PASS] Stage 1C-1 (11/11)`)*

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `VBUS` 전압이 실제의 1/11이 아닌 엉뚱한 값으로 출력 | 분압비 `(R1+R2)/R2 = 11.0` 대신 `10.0` 또는 역수 적용 | `100 kΩ / 10 kΩ` 분압식 `v_adc * 11.0f` 확인 |
> | 상전류 `SOA/SOB/SOC` 부호가 반대로 나오거나 0 A 오프셋 틀어짐 | `1.65 V` 중점 오프셋 미차감 또는 `50 mV/A` 감도 오기 | `(mv - 1650.0f) / 50.0f` (`5 mΩ × 10 V/V`, `VREF_DIV=1`) 확인 |
> | `NTC` 온도가 `NaN` 또는 `-273 °C`로 튐 | `mv <= 0` 또는 `>= 3300` 경계값 분모 `0` 나눗셈 | `adc_mv` 범위 클램프 및 `std::log` 전 `0` 방어 조건 추가 |

# 레고 설명서 2B-2: `NoahCanHardware` `SystemInterface` — 5-파라미터 커맨드 · 무릎 `1.5:1` 스케일링

목표: 표준 `ros2_control`에 없는 **5-파라미터 MIT 임피던스**(`position, velocity, effort, stiffness, damping`)와 헬스 상태(`vbus_voltage, mosfet_temp, fault_code`)를 노출하는 `NoahCanHardware` `SystemInterface`를 구현하고, 무릎 `1.5:1` 벨트 변환을 **호스트 측 단일 책임**으로 처리합니다.

> 상위 레퍼런스: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§2`) · 패키지 목차: [README.md](README.md)
> **Zero-Wait**: 선행 산출물 [GUIDE_2B1_VCAN_MOCK_DAEMON.md](GUIDE_2B1_VCAN_MOCK_DAEMON.md)의 `vcan0~4` 데몬만 떠 있으면 실물 보드 없이 `colcon test`를 100% 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md)** `§2.1~2.2` — 커맨드/스테이트 인터페이스 이름·단위·기본값
2. 👉 **[icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md)** `§4` — 무릎 `1.5:1` 변환 수식 (보드 NVS는 전 축 `7.0:1` 통일)
3. 대상 모듈: `src/noah_can_hardware.cpp` (패키지 단독 소유, `software/leg_controller/` import 금지)

---

## 1단계: 핵심 원리 4가지 — 인터페이스 · Bumpless · 스케일링 · 헬스

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 커맨드 5종 | `<joint>/position` `rad`, `velocity` `rad/s`, `effort` `Nm`, `stiffness` `Nm/rad`, `damping` `Nm·s/rad` | `icd_ros2_interfaces.md §2.1` |
| 기본 안전 초기화 | `position = q_meas` (Bumpless), `velocity = 0.0`, `effort = 0.0`, `stiffness = 0.0`, **`damping = 0.35`** (패시브 댐핑) | 아밍 순간 발작 방지 |
| 무릎 변환 (호스트→보드 `write`) | `pos×1.5`, `vel×1.5`, `τ_ff/1.5`, `kp/2.25`, `kd/2.25` | $q_{\text{act}} = 1.5\,q_{\text{knee}}$ (보드는 `7.0:1` 통일) |
| 무릎 변환 (보드→호스트 `read`) | `pos/1.5`, `vel/1.5`, `τ×1.5` | 상위 컨트롤러는 항상 `10.5:1` 조인트 공간 |
| 헬스 스테이트 | `vbus_voltage` (`0.2 V/LSB`), `mosfet_temp` (`1 °C/LSB`), `fault_code` (`uint8`→`double`) | 응답 바이트 `Byte 6/7` + fault nibble |

1. **Bumpless 원리**: `on_activate()`에서 `position` 커맨드를 **현재 측정 위치로 초기화**합니다. 이걸 빼먹으면 아밍 순간 `kp·(q_des - q_meas)` 발작 토크가 다리에 즉각 흐릅니다 — `damping = 0.35`의 패시브 댐핑과 함께 기본 안전 조합입니다.
2. **스케일링 책임 단일화**: 무릎 보드 NVS에는 절대 `1.5`를 쓰지 않습니다(보드 교체 시 재플래시 누락 사고 방지). 변환은 `NoahCanHardware`의 write() 안 한 곳에서만 처리 — 단위 테스트로 `kp 4.5 → 2.0` 변환을 검증하세요.
3. **헬스 전파 원리**: 응답의 fault nibble이 0이 아니면 즉시 `fault_code` 스테이트를 갱신하고 상위(`2B-3` 워치독·`Track 2C` 컨트롤러)가 소비합니다. 데몬이 `0xFB` Clear Faults를 시뮬레이션하므로 리셋 경로도 테스트 가능.
4. **관절명·부호 불변식**: `fl_/fr_/rl_/rr_` + `hip_aa/hip_fe/knee_fe` + `_joint` 접미사 ([icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) `§1`) — TF·topic 소유권과 직결되므로 임의 변경 금지.

---

## 2단계: 순서대로 직접 따라 해보기

### ① `SystemInterface` 뼈대 (스켈레톤 — 빈칸 채우기)

```cpp
// src/noah_can_hardware.cpp (핵심 로직만 — ros2_control API는 문서 참고)
hardware_interface::ReturnCode NoahCanHardware::on_activate() {
  // ___ : read()로 q_meas 가져와 position_ 커맨드에 초기화 (Bumpless)
  // ___ : stiffness_ = 0.0, damping_ = 0.35 안전 초기값 확인
  return hardware_interface::return_code::OK;
}

void NoahCanHardware::scale_knee_cmd(double &pos, double &vel, double &tau,
                                     double &kp, double &kd) const {
  // 무릎(joint 이름에 "knee" 포함)일 때만 호스트(10.5:1) -> 보드(7.0:1) 변환:
  // pos *= 1.5; vel *= 1.5; tau /= 1.5; kp /= 2.25; kd /= 2.25;
  // ___ : hip 관절은 변환 없이 통과 (if 문으로 구분)
}

double NoahCanHardware::unpack_vbus(uint8_t health_byte6) {
  return health_byte6 * 0.2;   // 0.2 V/LSB
}
double NoahCanHardware::unpack_ntc(uint8_t health_byte7) {
  return health_byte7 * 1.0;   // 1 °C/LSB
}
```

### ② 데몬 연동 단위 테스트

```bash
# 터미널 1: 2B-1 데몬 (vcan0~4)
# 터미널 2:
cd software/ros2_ws
colcon build --packages-select noah_hardware
colcon test --packages-select noah_hardware && colcon test-result --verbose
```

테스트 3종 최소 요구: ① Bumpless(activate 후 `position == q_meas`) ② 무릎 스케일링 왕복 오차 `< 1e-6` ③ 헬스 디코딩(`0x78 → 24.0 V`, `0x19 → 25 °C`).

### ③ `ros2_control` 통합 확인

`controller_manager`로 더미 컨틀롤러 연결 후:

```bash
ros2 control load_controller --set-state active dummy_of_test
ros2 topic echo /<joint>/position   # 스테이트 스트림 확인
ros2 topic pub /<joint>/stiffness ... # 5-파라미터 커맨드 주입 확인
```

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): 기본 안전 초기화(`kd=0.35`, `kp=0`, Bumpless `q_des=q_meas`) 및 단위 변환 단위 테스트 **PASS** — `colcon test` 전 항목 통과.
2. 검산 문제: 상위에서 무릎 `kp = 4.5`를 명령하면 보드로 가는 값은? → `4.5 / 2.25 = 2.0`, 무릎이 `1.0 rad` 움직였을 때 보드 엔코더가 보내는 각도는 `1.5 rad`이며 호스트 `read()`가 `1.5 / 1.5 = 1.0 rad`로 복원하는지 테스트에 포함.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | activate 순간 다리 발작 | Bumpless 초기화 누락 | ①의 `on_activate` position 초기화 재확인 |
> | 무릎 토크 1.5배 어긋남 | 스케일링을 보드 측에 시도 | 변환은 호스트 write() 한 곳만 유지 |
> | 헬스 전압이 항상 0 | `Byte 6` 미패킹 | `0.2 V/LSB` 디코딩 단위 테스트 추가 |
> | 관절명 오타로 topic 없음 | ICD 미준수 명명 | `icd_ros2_interfaces.md §1`의 12축 이름 그대로 복사 |
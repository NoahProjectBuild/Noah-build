# 레고 설명서 1C-0: 공용 인프라 패치 해설 · ICD §4 선행 패치 검증

목표: `main`에 이미 반영된 **1C-0 공용 인프라 패치**([icd_electrical_can.md](../../../contracts/icd_electrical_can.md) `§4`)가 왜·어떻게 적용됐는지 읽고, `grade.ps1 all` / `pio`로 직접 검증합니다. 이 가이드는 `___` 빈칸 채우기가 아니라 **공용 코드의 구조 이해**가 목표입니다.

> 상위 레퍼런스: [../../../docs/FIRMWARE_1C_ACTUATOR.md](../../../docs/FIRMWARE_1C_ACTUATOR.md) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 보드 없이 호스트 채점기(`grade.ps1`)와 PlatformIO 빌드로만 완료할 수 있습니다.

---

## 0단계: 파일 열기 (패치가 적용된 4개 파일)

1. 👉 **[actuator_config.h](../include/actuator_config.h)** — 확정 상수 (`7.0:1 / 25 A / 6.0 Nm`)
2. 👉 **[twai_can_esp32.h](../include/drivers/twai_can_esp32.h)** · **[twai_can_esp32.cpp](../src/drivers/twai_can_esp32.cpp)** — 인터럽트 기반 RX 경로
3. 👉 **[stage0_production_app.h](../src/stages/stage0_production_app.h)** — COMS 태스크·CLI·SW OCP·DRV8323 재초기화
4. **건드리지 않을 영역 (불변식)**: [include/core/*.h](../include/core/) 스타터 키트 빈칸(`1C-1 ~ 1C-5` TODO) — 1C-0 패치는 이 파일들을 **일절 수정하지 않습니다**

---

## 1단계: 핵심 원리 4가지 — ICD §4가 지정한 패치 항목

| ICD §4 항목 | 구현 위치 | 핵심 내용 |
| :--- | :--- | :--- |
| ① 확정 상수 정렬 | `actuator_config.h` | `kDefaultGearRatio = 7.0f` (Phase 1B 헤링본 `12/30/72`), `kDefaultCurrentLimitA = 25.0f`, `kDefaultTorqueLimitNm = 6.0f` |
| ② 인터럽트 기반 TWAI 수신 | `twai_can_esp32` + `stage0` | 폴링 `vTaskDelay(1)` 제거 → 전용 RX 태스크가 하드웨어 큐를 블로킹 수신 → SPSC 링버퍼 → `waitForRx()` 알림 |
| ③ CLI `id <1..15>` 확장 | `stage0` `handle_serial_cli` | `constrain(..., 1, 15)` — `can4` AUX 버스 `node_id_range: [1, 15]` 대응 |
| ④ SW OCP + DRV8323 재초기화 | `stage0` `loop()` / `comms_loop()` | FOC 코어의 `\|iq\|` max-hold를 `tel.max_phase_abs_a`로 이송, `setEnabled(true)` 전이 시 SPI 레지스터 재쓰기 |

1. **RX 경유 지연(Latency) 원리**: TWAI ISR이 프레임 도착 즉시 RX 태스크를 깨우고, RX 태스크가 `xTaskNotifyGive`로 COMS 태스크를 깨웁니다. COMS 태스크는 `ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(1))`로 **프레임 도착 시 즉시(< 1 tick) waking**, 없으면 1 ms 폴백 틱으로 ADC/세이프티/LED 주기를 유지합니다 → `1 kHz` MIT 커맨드 지터 최소화.
2. **SPSC 링버퍼 규칙**: `rx_head_`는 RX 태스크만, `rx_tail_`는 `receive()` 소비자만 갱신하는 단일 생산자·단일 소비자 구조라 락 mutex가 없습니다. 버퍼(`64`프레임, 2의 거듭제곱)가 차면 새 프레임을 버립니다 — COMS가 `≥ 1 kHz`로 드레인해야 하는 이유입니다.
3. **SW OCP 데이터 플로우**: `loop()`(코어 1)이 매 FOC 반복에서 `phase_abs_a_` 원자 변수에 `\|iq\|` 최대값을 유지 → `comms_loop()`(코어 0, 1 kHz)이 `exchange(0)`로 스냅샷을 가져온 후 `tel.max_phase_abs_a`에 전달 → `SafetySupervisor.update()`(`1C-5`에서 직접 구현)가 `phase_ocp_trip_a = 28.0 A` 초과 시 `kFaultOvercurrent` 래치. **서브 밀리초 단위 전류 스파이크도 1 ms 샘플링에 잡히도록 max-hold**을 쓰는 이유입니다.
4. **DRV8323 재초기화 타이밍**: VM 전원 사이클·버스 오프·폴트 래치 이후 SPI 레지스터 설정이 소실될 수 있으므로, 출력 enables **전이 시점에만** `configureDefault(kDrvCsaGainVv)`로 재쓰기합니다. 이 함수는 `0x06` 레지스터 비트 9(`VREF_DIV = 1`, `0x0243`)을 항상 유지 — 절대 불변식 ([../../../AGENTS.md](../../../AGENTS.md) §4.3).

---

## 2단계: 순서대로 직접 따라 해보기

### ① 상수 정렬 확인 (손계산 검산 포함)

[actuator_config.h](../include/actuator_config.h)를 열고 3개 상수를 확인한 뒤, 관절 피크 토크를 검산하세요:

```text
T_peak ≈ Kt × I_peak × gear × eff = 0.025 × 25 × 7.0 × 0.88 ≈ 3.85 Nm
→ system_params.yaml joints_per_leg.hip_fe.peak_torque_nm = 3.85 와 일치 ✓
```

### ② RX 경로 코드 읽기

[stage0_production_app.h](../src/stages/stage0_production_app.h)의 `setup()`에서 `can_.attachRxNotify(comms_task_)` 호출과 `comms_loop()` 끝의 `can_.waitForRx(1)` 호출을 찾습니다. 두 호출의 짝 관계(누가 깨우고 누가 자는지)를 한 문장으로 설명할 수 있어야 합니다.

### ③ 빌드 · 채점 검증

```powershell
.\firmware\actuator_esp32s3\grade.ps1 all
.\firmware\actuator_esp32s3\grade.ps1 pio
```

---

## 3단계: 자가 검증 (DoD)

1. `grade.ps1 all` — 호스트 코어 테스트 전 항목 **PASS** (`1C-1 ~ 1C-5` 빈칸을 채운 상태 기준; 미완성 시 해당 항목 FAIL은 정상).
2. `grade.ps1 pio` — 6개 환경(`noah_esp32s3` + `stage1~5`) 전부 **SUCCESS**.
3. 스타터 키트 무수정 확인:
   ```powershell
   git diff HEAD -- firmware/actuator_esp32s3/include/core/   # 0줄이어야 PASS
   ```
4. **합격 기준**: `grade.ps1 all` & `pio` 통과 + `include/core/*.h` diff `0줄` *(스타터 키트 빈칸 미수정)*.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `1 kHz` 커맨드 응답 지터 큼 | 구버전 폴링 루프 사용 | `waitForRx(1)` 패턴 확인, RX 태스크 생성 실패 로그 확인 |
> | 고부하에서 CAN 프레임 유실 | COMS 드레인 속도 < 도착 속도 | 링버퍼 `64`프레임 초과 여부 확인, `rxCount()` 대조 |
> | 재-enable 후 CSA 영점 오류 | 재초기화 없이 `setEnabled`만 토글 | 반드시 `configureDefault` 후 `setEnabled(true)` 순서 유지 |
> | `id 13~15` 설정 불가 | 구버전 CLI (`1..12`) | `1C-0` 패치 적용 빌드 사용 |

* **안전 remind**: SW OCP는 2차 보호입니다. 1차 보호는 항상 PSU 전류 제한과 `DRV8323` 하드웨어 OCP(`0x05` 레지스터)이며, `VBUS < 6 V` 아밍 차단·`200 ms` CAN 워치독은 어떤 경우에도 우회하지 마세요.
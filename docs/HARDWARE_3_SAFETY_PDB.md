# `HARDWARE_3` — `pdb_estop_3`: 6S `5-Branch` 안전 배전 · 회생 브레이크 초퍼 · 듀얼 `5V` (Tier 1 레퍼런스)

이 문서는 Phase 3 안전 배전 보드 `pdb_estop_3`의 **확정 회로 사양 단일 기준선(Single Source of Truth)**입니다. 단계별 손작업 절차는 [../hardware/pdb_estop_3/guides/README.md](../hardware/pdb_estop_3/guides/README.md)(Tier 2)를 따르고, 수치는 항상 [contracts/icd_electrical_can.md](../contracts/icd_electrical_can.md) `§2~3`와 동기화합니다.

---

## 1. 전장 토폴로지 (`6S` 입력 → `5-Branch` 출력)

```mermaid
flowchart LR
    BAT["6S 배터리 (XT60, 21.0~25.2 V)"] --> PRE["안티스파크 프리차지 스위치 + 45 A Slow-Blow 퓨즈"]
    PRE --> RAIL5["듀얼 5V 벅 (무중단): Rail A 5.1V/5A (RPi 5) + Rail B 5.0V/3A (허브/OAK-D/CAN/AUX_USB)"]
    PRE --> ESTOP["물리 E-Stop 스위치 (24V VM만 차단)"]
    ESTOP --> CHOP["회생 브레이크 초퍼 (VBUS > 28.5 V -> 파워 저항 방전 < 30.5 V)"]
    ESTOP --> LEGS["Branch 1~4: FL/FR/RL/RR XT30 (각 100~220 uF 전해캡)"]
    ESTOP --> AUX["Branch 5: AUX 15 A 퓨즈 -> 상판 AUX_XT30 (Cold-Swap)"]
```

## 2. 확정 회로 블록 사양

| 블록 | 확정 사양 | 근거 |
| :--- | :--- | :--- |
| 메인 입력 | `XT60` + 안티스파크 프리차지 + **`45 A Slow-Blow` 퓨즈** | 4다리 동시 점프 피크 `~40.6 A` |
| E-Stop | 물리 스위치, `24V VM` 5-Branch 동시 차단, `5V` 레일 통과 | 낙하 중 로그/텔레메트리 보존 ([SECURITY.md](../SECURITY.md)) |
| 회생 초퍼 | 비교기 턴온 **`> 28.5 V`** + 히스테리시스, 파워 MOSFET + 덤프 파워 저항, 클램프 목표 **`VBUS < 30.5 V`** | E-Stop 후 회생 과전압 소자 보호 |
| Rail A | **`5.1 V / 5.0 A`** — `RPi 5` 본체 단독 | RPi 5 급전 규격 |
| Rail B | **`5.0 V / 3.0 A`** — 전원 인가형 USB 3.0 허브·`OAK-D`·CAN·팬·`AUX_USB ≤ 500 mA` | RPi 5 온보드 USB `1.6 A` 한계 보호 |
| 듀얼 강하 | 동시 만부하 시 각 레일 강하 **`< 2%`** | ICD DoD |
| `can4` 보호 | `AUX_XT30` 인접 **`PESD1CAN`** 양방향 TVS + `120 Ω` 종단 스위치(`R17`) | 탈부착 정전기/오픈 스터브 방지 |
| 분산 커패시턴스 | 보드별 `XT30` 근접 `100~220 µF / 35~50 V` Low-ESR 전해캡 | 회생 에너지 국소 흡수 |

## 3. 불변 안전 규칙 (Non-Negotiable)

1. **초퍼 미검증 상태에서 낙하/고부하 주행 금지** — `DRV8323`/`SMBJ33A` 과전압 소손 방지.
2. **E-Stop은 `24V VM`만 차단** — `5.1 V` RPi 전원은 유지(블랙박스 로그·텔레메트리).
3. **`AUX_XT30` 패드 순서 불변**: `1=CAN_H, 2=CAN_L, 3=GND, 4=24V VM` — 하우징 키잉 + 라벨 각인.
4. **`VBUS` 절대 상한 `< 30.5 V`** — 초퍼 클램프 목표치이며, 실차 E-Stop 시험의 합격 기준.
5. **Cold-Swap 원칙**: 상판 `AUX_XT30` 확장 모듈 연결·분리는 반드시 물리 E-Stop 활성(모터 `24V VM` 차단) 또는 메인 전원 OFF 상태에서만 수행합니다(`24V VM` 통전 중 활선 탈부착 금지). `PESD1CAN` + `120 Ω` 종단 스위치는 정전기 및 오픈 스터브를 보호합니다.

## 4. 벤치 검증 절차 (본체 결합 전)

1. `24 V` 전류제한 PSU(`0.5 A` → 상향)로 입력 블록 단독 통전 — 퓨즈/스위치 발열 확인.
2. 전자부하로 각 브랜치 부하 시험 — 브랜치 간 간섭 전강하 측정.
3. **회생 펄스 주입 지그**(외부 커패시터 충전 방전)로 초퍼 턴온/클램프 계측 — `> 28.5 V` 진입 후 `VBUS < 30.5 V` 도달 시간 기록.
4. 듀얼 `5V` 동시 만부하 — 강하 `< 2%`, E-Stop작동 중 `5V` 무중단 확인.
5. EasyEDA Pro 라이브 DRC **`0건`** + 구리 패턴 폭(피크 전류 기준) 검증.

> [!CAUTION]
> 이 문서의 수치는 `[ICD]` 합의 없이 변경 금지입니다. 변경 PR은 제목에 `[ICD]`를 붙이고 전장·펌웨어·ROS 2 트랙에 영향을 먼저 알립니다.
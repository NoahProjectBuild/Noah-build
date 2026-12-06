# 레고 설명서 3A-4: `5-Branch` 출력 · `can4` ESD/종단 · DRC & 단독 벤치 시험

목표: `FL/FR/RL/RR` 4다리 브랜치 + **`AUX 15 A`** 5번째 브랜치를 배치하고, `can4`(`AUX_XT30`)의 `PESD1CAN` ESD·`120 Ω` 종단 스위치를 마무리한 뒤 EasyEDA Pro DRC `0건`과 5-Branch 단독 벤치 시험을 통과합니다.

> 상위 레퍼런스: [../../../docs/HARDWARE_3_SAFETY_PDB.md](../../../docs/HARDWARE_3_SAFETY_PDB.md) (`§1~4`) · [../../../contracts/icd_electrical_can.md](../../../contracts/icd_electrical_can.md) (`§2~4`) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 본체 다리 조립 전에도 전자부하·회생 펄스 지그·CAN 루프백 어댑터로 5개 브랜치를 단독 검증할 수 있습니다.
> 선행 산출물: [GUIDE_3A1](GUIDE_3A1_INPUT_PRECHARGE_FUSE.md) · [GUIDE_3A2](GUIDE_3A2_ESTOP_BRAKE_CHOPPER.md) · [GUIDE_3A3](GUIDE_3A3_DUAL_5V_BUCK.md)

---

## 0단계: 파일 열기

1. 👉 **[icd_electrical_can.md](../../../contracts/icd_electrical_can.md)** `§2~4` — `XT30APB(2+2)` 패드 순서(`1=CAN_H, 2=CAN_L, 3=GND, 4=VM`), `PESD1CAN`, 종단저항 규칙
2. 👉 **[HARDWARE_3_SAFETY_PDB.md](../../../docs/HARDWARE_3_SAFETY_PDB.md)** `§4` — 벤치 검증 절차
3. 대상: `pdb_estop_3` 출력 시트 + 전체 통합 시트

---

## 1단계: 핵심 원리 3가지

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 브랜치 구성 | `FL/FR/RL/RR` (`45 A` 메인 퓨즈 후단) + `AUX` **`15 A` 별도 퓨즈** | 다리 피크와 AUX 부하 분리 보호 |
| 커넥터 | 다리 `XT30APB(2+2)-M` / 상판 `AUX_XT30` (`XT30APB(2+2)-F`) — 패드 순서 불변 | 보드 `CN1/CN2` 정합 ([AGENTS.md](../../../AGENTS.md) §4.2) |
| 분산 커패시턴스 | 보드별 `XT30` 근접 `100~220 µF / 35~50 V` Low-ESR | 회생 에너지 국소 흡수 |
| `can4` ESD | `AUX_XT30` 인접 **`PESD1CAN`** 양방향 TVS | Cold-Swap 정전기 보호 |
| `can4` 종단 | `120 Ω` 스위치(`R17`) — bus 양 끝만 ON | 오픈 스터브 반사 방지 |
| `AUX_USB` | `≤ 500 mA` (데이터/카메라 전용) | Rail B 예산 보호 |

1. **브랜치 분리 원리**: AUX 브랜치에 별도 `15 A` 퓨즈를 두는 이유는 상판 모듈(로봇팔 등) 폴트가 다리 4개 브랜치까지 연쇄 차단하지 않도록 하기 위함입니다.
2. **종단 스위치 원리**: `can4`는 상판 확장 모듈(`Noah-Arm` 등) 전용 채널입니다. 모듈 미장착(`payload:=none`) 시 오픈 스터브 반사를 막기 위해 **`120 Ω` 더미 종단 보호캡**을 꽂거나 PDB 내 `R17` 종단 스위치를 켭니다.
3. **ESD 배치 원리**: `PESD1CAN`은 커넥터 패드 **직후**에 배치하고 GND 경로가 짧아야 합니다 — 긴 스텁은 정전기 방전 전압을 그대로 트랜시버에 전달합니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 출력 시트 작성

1. `VM` 버스 → 4× 다리 브랜치 (`XT30APB(2+2)` + 브랜치별 분산 전해캡 footprint)
2. `AUX` 브랜치: `15 A` 퓨즈 → `XT30APB(2+2)` + `PESD1CAN` (CAN_H/CAN_L 양쪽 라인) + `R17` 종단 스위치
3. `AUX_USB` (`≤ 500 mA`)는 Rail B에서 공급 — `VM`과 분리

### ② DRC & 발열 검증

1. EasyEDA Pro 라이브 DRC 실행 → **`0건`**
2. 브랜치별 구리 폭: 다리 브랜치 피크 `10.15 A`, AUX `15 A` 기준 폭 재계산
3. 전해캡 footprint 극성 표기 + 리플 전류 정격 확인

### ③ 5-Branch 단독 벤치 시험

| 시험 | 방법 | 합격 기준 |
| :--- | :--- | :--- |
| 브랜치 통전 | 전류제한 PSU `0.5 A` → 상향 | 브랜치별 전압 강하 정상 |
| 간섭 시험 | 한 브랜치 부하 스텝 | 타 브랜치 전압 강하 기준 이내 |
| 초퍼 연동 | 3A-2 회생 펄스 주입 | `VBUS < 30.5 V` |
| `can4` 루프백 | 호스트 CAN 왕복 | 종단 ON/OFF 모두 정상 |

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): EasyEDA 라이브 DRC **`0건`** + 5개 브랜치·초퍼·`5V` 단독 벤치 **PASS**.
2. 검산 문제: `payload:=none` 상태에서 `can4`를 아무것도 연결하지 않고 두면 생기는 문제는? → 오픈 스터브 반사 — `120 Ω` 더미 종단 보호캡 장착 필수.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | AUX 폴트가 다리 연쇄 차단 | 브랜치 퓨즈 공유 | `15 A` 별도 퓨즈 재확인 |
> | `can4` 통신 오류 (본체 결합 시) | 종단 스위치 OFF | bus 양 끝 `120 Ω` ON 확인 |
> | TVS 보호 효과 없음 | 커넥터와의 거리 멂 | `PESD1CAN`을 패드 직후로 이동 |
> | 전해캡 발열/부풀어오름 | 리플 정격 부족 | `35~50 V` Low-ESR 정격 재선정 |
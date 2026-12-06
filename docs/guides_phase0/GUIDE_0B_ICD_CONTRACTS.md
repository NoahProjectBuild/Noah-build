# 레고 설명서 0B: `contracts/` 경계 계약(ICD) 읽는 법 · 4-트랙 간섭 `0건` 검산

목표: [system_params.yaml](../../contracts/system_params.yaml) (`v2.4.0`) 단일 기준선과 3종 ICD(기구·전장/CAN·ROS 2)를 읽고, **볼트원·CAN ID·TF 좌표·전력 경계가 트랙 간에 충돌 `0건`**임을 손계산으로 직접 검증합니다.

> 상위 레퍼런스: [../../contracts/README.md](../../contracts/README.md) · [../MASTER_PLAN.md](../MASTER_PLAN.md) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: CAD·PCB·실물 없이 YAML/Markdown 대조와 계산기(또는 손)만 있으면 즉시 진행합니다.

---

## 0단계: 작업 대상 확인

1. 👉 **[../../contracts/system_params.yaml](../../contracts/system_params.yaml)** (`v2.4.0` 전체)
2. 👉 **[../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md)** (`§1 ICD-ACT-1B`, `§2~3`) · **[icd_electrical_can.md](../../contracts/icd_electrical_can.md)** (`§2~4`) · **[icd_ros2_interfaces.md](../../contracts/icd_ros2_interfaces.md)**
3. **건드리지 않을 영역 (불변식)**: ICD 수치는 임의 수정 금지 — 수정이 필요하면 제목에 `[ICD]`를 붙인 별도 PR로 영향 트랙과 먼저 합의 ([../../contracts/README.md](../../contracts/README.md) RFC Rule)

---

## 1단계: 오늘 쓸 핵심 원리 — 질량 예산 · 볼트원 · CAN ID · TF 4대 경계

| 항목 | 확정 값 (`v2.4.0`) | 근거 / 용도 |
| :--- | :--- | :--- |
| 본체 공차중량 한도 | **`≤ 5.75 kg`** (LiPo 공칭 `5.595` / `21700` `5.665`) | `mass_budget_kg.curb_weight_max` |
| 액추에이터 단품 | **`≤ 275 g`** × 12 = `3.300 kg` (공칭 `~268 g`) | `actuator_unit_max`, `ICD-ACT-1B` |
| 액추에이터 외곽 | **`Ø85.0 × 50.0 mm`**, 스테이터 `6× M3 @ PCD Ø76.0`, 출력 `6× M3 @ PCD Ø32.0` (`30°+60°k` 위상) + `Ø20×2` 파일럿 보스 | `envelope_icd_mm` |
| 기어비 | hips `7.0:1` (유성 `12/30/72`), 무릎 `7.0 × 1.5 = 10.5:1` (HTD-3M `405-3M` 벨트) | `planetary_gear`, `knee_belt` |
| CAN 토폴로지 | `1 Mbps`, `can0~can3` = 다리 4본(각 3축, node `1~12`), `can4` = `AUX` (node `1~15`) | `can_topology` |
| 좌표계 | **REP-103** (`+X` 전방, `+Y` 좌측, `+Z` 상향), `ModPort` = `mount_top_front` @ `[+0.030, 0, +0.052] m` | `geometry_m`, `modport_v1` |

1. **질량 예산 검산 (덧셈 검증)**: `3.300 (12× Act-B ≤275 g) + 1.520 (1515 케이지+4다리) + 0.460 (6S 배터리) + 0.500 (항전하니스) = 5.780 kg` 상한 대비 실물 공칭 합계 `5.595 kg (LiPo)` / `5.665 kg (21700) ≤ 5.75 kg` (`curb_weight_max`). 이 등식이 깨지는 BOM 변경은 즉시 `[ICD]` PR 대상입니다.
2. **기어비 검산**: 유성 `1 + 72/12 = 7.0` ✓, 무릎 합성비 `7.0 × (30T/20T) = 10.5` ✓ — 관절 토크 `hip 1.54 Nm` continuous / `knee 2.19 Nm` continuous가 이 비율에서 나옵니다 (`0.025 Kt × 25 A × 7.0 × 0.88 ≈ 3.85 Nm` peak 대조).
3. **CAN ID 검산 규칙**: `tx_id = node_id`, `rx_id = 0x100 + node_id`. bus당 종단저항 `120 Ω`은 **양 끝 노드만** (`can0~3`에서 `Knee` 노드 `3/6/9/12`만 `terminated_120ohm: true`).

---

## 2단계: 순서대로 직접 따라 해보기

### ① 질량 예산표와 BOM 대조

[BOM_PHASE1_LEG.md](../BOM_PHASE1_LEG.md) §A의 1호기 부품 목록을 열고 각 부품 질량을 더해 `≤ 275 g`를 검산하세요. 대표 항목: `5010 360KV 모터 ≈ 93 g`, `Board1 v1.0 ≈ 22 g`, `6810-2RS ×1 ≈ 48 g`, `MR105ZZ ×6 + 평행핀 ×3 ≈ 15 g`, `PA6-CF` 하우징·기어·체결류 `~125 g` → 합계 `~303 g ≤ 275 g` (합이 한도를 넘으면 기구 재설계 `1B`로 돌아갑니다).

### ② CAN ID·종단저항 표 검증

[system_params.yaml](../../contracts/system_params.yaml)의 `can_topology`를 옆에 두고 [icd_electrical_can.md](../../contracts/icd_electrical_can.md)의 Bus 분기 표를 대조합니다:

* `can0` = FL 다리 (`node 1~3`), `can1` = FR (`4~6`), `can2` = RL (`7~9`), `can3` = RR (`10~12`), `can4` = AUX (`1~15`)
* **검산 문제**: `rr_knee_fe_joint`의 `rx_id`는? → 정답: `0x100 + 12 = 0x10C` (yaml과 대조)

### ③ 볼트원·TF 간섭 크로스 체크

1. 기구 트랙: 스테이터 볼트 `PCD Ø76.0`이 링기어 이뿌리 `Ø67.52`와 무간섭인지 ([icd_mechanical.md](../../contracts/icd_mechanical.md) §1) 확인.
2. 전장 트랙: `XT30APB(2+2)` 패드 순서 `1=CAN_H, 2=CAN_L, 3=GND, 4=VM`이 PCB·PDB·하니스 3곳 모두 동일한지 대조.
3. ROS 2 트랙: `ModPort` 플랜지 `80×80 mm` (`40×40 M4`, 매립 깊이 `≤ 6 mm`)가 본체 상판 킵아웃과 겹치지 않는지, `mount_top_front` TF가 REP-103 기준인지 확인.

---

## 3단계: 자가 검증 (DoD)

1. 위 ①~③의 대조표를 완료하고, 아래 질량 등식을 직접 계산기(또는 손)로 검증합니다:
   ```text
   3.660 + 0.980 + 0.460 + 0.550 = 5.650 kg  (≤ curb_weight_max 5.65 PASS)
   ```
2. **합격 기준**: 4개 트랙 ICD(기구·전장·ROS 2·시스템 파라미터) 간 볼트원·CAN ID·TF 좌표·커넥터 핀맵 충돌 **`0건`**, 질량 예산 등식 재현.

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 무릎 토크가 설계값 대비 1.5배 오차 발생 | 유성비(`7.0`)에 벨트비(`1.5`) 누락 또는 중복 적용 | 무릎 합성비 `10.5:1` 사용 (`kp/2.25`, `kd/2.25` 스케일링은 호스트 측 단일화) |
> | CAN 통신 간헐 오류 | 한 bus에 종단저항 3개 이상 또는 0개 | bus 양 끝 `120 Ω`만 유지 (`Knee` 노드만 terminable) |
> | CAD 간섭이 조립 시 발견 | `PCD` 치수를 ICD 없이 임의 변경 | `[ICD]` PR로 합의 후 수정, 스테이터 `Ø76.0` / 출력 `Ø32.0` 기본값 유지 |
> | 배터리 교체 후 질량 예산 초과 | `21700` 배터리 팩이 LiPo보다 무거움 | `curb_weight_nominal_21700 = 5.56 kg` 기준으로 재검산 |

* **안전 불변식 remind**: `VBUS < 6 V` 아밍 차단, `200 ms` CAN 워치독, 회생 클램프 `> 28.5 V` (`VBUS < 30.5 V`), `AUX_USB ≤ 500 mA` (데이터/카메라 전용) — 이 값들은 어떤 ICD 개정에서도 단독 변경 금지입니다. ([../../SECURITY.md](../../SECURITY.md))
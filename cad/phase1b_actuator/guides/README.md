# 레고 설명서 1B: 7.0:1 전위 헤링본 QDD 액추에이터 CAD & H2D 출력 가이드

목표: `5010 360KV` 후방 샤프트 모터와 `Board1 v1.0` PCB를 수용하는 **`Ø85.0 × 50.0 mm`, `≤ 275 g`, `7.0:1` 전위 헤링본 1단 유성감속기(`ICD-ACT-1B`)** 를 Fusion 360/FreeCAD로 모델링하고 Bambu Lab H2D(`PA6-CF`)로 출력·검수합니다.

> 상위 경계 계약: [../../../contracts/icd_mechanical.md](../../../contracts/icd_mechanical.md) (`§1 ICD-ACT-1B`) · [../../../contracts/system_params.yaml](../../../contracts/system_params.yaml) · Tier 1 상세 레퍼런스: [../../../docs/MECHANICAL_1B_ACTUATOR.md](../../../docs/MECHANICAL_1B_ACTUATOR.md) · 트랙 개요: [../README.md](../README.md) · 통합 허브: [../../../docs/GUIDES_INDEX.md](../../../docs/GUIDES_INDEX.md)
> **초보자 추천 — `CadPilot Overlay` 인터랙티브 가이드**: 긴 문서 대신 Fusion 360 화면 위에 1줄씩 떠서 코치해 주는 4개 모듈(`1B-1`~`1B-4`)은 [../cadpilot/README.md](../cadpilot/README.md)에서 바로 실행할 수 있습니다.
> **Fusion 360 자동 치형 스크립트**: [../scripts/generate_noah_herringbone_gears.py](../scripts/generate_noah_herringbone_gears.py) (`Shift+S` 실행 / `--verify` CLI 검산)

---

## 1. 매 단계 진행 루틴 & 병렬 스텁

1. **선행 병렬 스텁 (`Zero-Wait`)**: `1B` 내부 기어 완성 전이라도 [../../../cad/envelopes/README.md](../../../cad/envelopes/README.md)의 `actuator_qdd_envelope_v24.step`(`Ø85×50 mm`, `PCD Ø76/Ø32 mm`) 규격을 고정하면 다리·몸통 트랙이 동시에 진행됩니다.
2. **1단계 (공차 쿠폰 실측)**: 첫 출력 시 H2D `PA6-CF` 공차 쿠폰을 먼저 출력해 베어링 압입·열압 인서트·평행핀 치수를 확정합니다.
3. **2단계 (파라메트릭 기어/허브 모델링)**: 전위 헤링본 치형과 베어링 예압 포켓을 설계하고 원본 + `STEP`으로 내보냅니다.
4. **3단계 (정량 검수)**: 간섭 `0건`, 총중량 `≤ 275 g`, 역구동 마찰 `≤ 0.25 Nm`, 백래시 `≤ 0.5°`, `MT6701` 에어갭 `0.8 ± 0.3 mm`를 검증합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 산출물 (`cad/phase1b_actuator/`) | 이번 단계에서 익히는 핵심 기술 / 수식 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **1B-1** | [GUIDE_1B1_MOTOR_AND_COUPON.md](GUIDE_1B1_MOTOR_AND_COUPON.md) | `motor_5010_ref.step` · `h2d_tolerance_coupon.step` | 후방 샤프트 `5010 360KV` 실측, H2D `PA6-CF` 공차(베어링 `+0.15 mm`, `M3` 인서트 `Ø4.0×7.0`, 평행핀 `+0.06~0.08 mm`) | 베어링 헐거움/크랙 없음, 평행핀 손압입·열압 인서트 고정 확인 |
| **1B-2** | [GUIDE_1B2_HERRINGBONE_GEAR.md](GUIDE_1B2_HERRINGBONE_GEAR.md) | `sun_12t.step` · `planet_30t.step` · `ring_72t_split.step` | $m_t=0.90\text{ mm}$ ($m_n=0.8345\text{ mm}$), $\alpha_n=20^\circ$, $\beta=22^\circ$, $b=5+5\text{ mm}$, **`12/30/72`** (`7.0:1`), 법선 전위 $x_{n,s}=+0.28, x_{n,p}=0, x_{n,r}=+0.28$, **상/하 2분할 링기어** | `PCD Ø76.0 mm` `6× M3` 홀과 링 이뿌리(`Ø67.52 mm`) 사이 **`2.54 mm`** 살두께 확보 |
| **1B-3** | [GUIDE_1B3_CARRIER_AND_HUB.md](GUIDE_1B3_CARRIER_AND_HUB.md) | `carrier.step` · `output_hub.step` | `MR105ZZ (5×10×4) ×2` + 중앙 `2.0 mm` 단턱 립, `6810-2RS (50×65×7) ×1` 예압 스페이서/캡, 출력 `PCD Ø32.0 mm`(**`30°+60°k` 위상**) + `Ø20.0×2.0 mm` 파일럿 보스 | 캐리어 핀(`PCD Ø38.24 mm`, `0°/120°/240°`)과 볼트 간섭 `0건`, 출력축 유격 `0` |
| **1B-4** | [GUIDE_1B4_PCB_COVER_AND_QA.md](GUIDE_1B4_PCB_COVER_AND_QA.md) | `rear_pcb_cover.step` · `actuator_asm_v24.step` | `Board1 v1.0` 실장(`Ø54 mm`, `4× M3`), `CN1/CN2` **90° 피그테일 측면 포켓** & `-X` `USB-C` 슬롯(`12×7 mm`), `Ø6×2.5 mm` 직경착자 자석 `MT6701` 정렬 | 외곽 `≤ Ø85.0×50.0 mm`, 단품 `≤ 275 g`, 역구동 마찰 `≤ 0.25 Nm`, 백래시 `≤ 0.5°`, 에어갭 `0.8±0.3 mm` |

---

## 3. 절대 불변 경계 및 소재 규칙

* 기어·하우징에 `PLA` 사용을 금지합니다(`PA6-CF` / `PETG-CF` / `ASA` 전용).
* `Board1` 뒷면 `U4 (MT6701)` 정중앙 `(0, 0)`과 후방 샤프트 자석 간 에어갭(`0.8 ± 0.3 mm`)이 조립 공차로 틀어지지 않도록 심(shim) 또는 단턱으로 축방향 구속을 유지합니다.

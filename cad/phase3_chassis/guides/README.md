# 레고 설명서 3B (`Track 3-CAD`): 12-DOF 본체 섀시 · 슬라이딩 배터리 레일 · `Noah-ModPort` CAD 가이드

목표: **`350.0 × 140.0 mm`** 고관절 배치, **`4× Ø16 mm` 3K 카본 스파인 + 오픈 X-트러스 경량 스켈레톤 베이**, 하부 **`±32.0 mm` 슬라이딩 6S 배터리 레일**, 전방 저상 `OAK-D Lite` 바이저(`+270 mm`), 그리고 상판 **`Noah-ModPort v1.0`**(`40×40 mm M4`) 도킹면을 갖춘 `PA6-CF`/카본 12-DOF 본체 프레임을 설계·출력·조립합니다.

> 상위 경계 계약: [../../../contracts/icd_mechanical.md](../../../contracts/icd_mechanical.md) (`§2~3`) · [../../../contracts/system_params.yaml](../../../contracts/system_params.yaml) · 트랙 개요: [../README.md](../README.md) · 통합 허브: [../../../docs/GUIDES_INDEX.md](../../../docs/GUIDES_INDEX.md)

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **대체 스텁**: [../../../cad/envelopes/README.md](../../../cad/envelopes/README.md)의 액추에이터 더미(`Ø85×50 mm`, `PCD Ø76 mm`) ×4와 `RPi 5`(`85×56 mm`)·`6S` 배터리(`LiPo / 21700 6S1P`)·`PDB`·`OAK-D Lite` 외곽 블록만으로 즉시 설계할 수 있습니다.
2. **질량 목표 준수**: 몸통·`ModPort`·배터리 레일 구조 중량 약 **`≤ 320 g`** 을 목표로 설계해 4다리 포함 총 구조물 `≤ 980 g`, 기본 본체 공차중량 **`≤ 5.75 kg`** 을 지킵니다.
3. **자가 검증**: `Hip_AA` 가동(`±45°`), 내부 전장 배선, 상판 `ModPort` 볼트 깊이(`≤ 6.0 mm`), 전방 카메라 시야각(`±38°`) 간섭 `0건`을 확인하고 `STEP`을 제출합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 산출물 (`cad/phase3_chassis/`) | 이번 단계에서 익히는 핵심 치수 / 기술 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **3B-1** | [GUIDE_3B1_CHASSIS_BULKHEADS.md](GUIDE_3B1_CHASSIS_BULKHEADS.md) | `chassis_main_frame.step` · `corner_bulkheads.step` | `4× Ø16×200 mm` 3K 카본 스파인 + 오픈 X-트러스 `PA6-CF` 스켈레톤(`X ∈ [-120, +120]`), 격벽(`\|X\|=120`) `PCD Ø76.0 (6× M3)` 직결, 오픈 숄더 롤 베이(`X=±175, Y=±70 mm`) | 4다리 `Hip_AA (±45°)` & 내부 보스 간섭 `0건`, 프레임 질량 `≤ 320 g` |
| **3B-2** | [GUIDE_3B2_BATTERY_RAIL_AND_AVIONICS.md](GUIDE_3B2_BATTERY_RAIL_AND_AVIONICS.md) | `battery_slide_cradle.step` · `avionics_tray.step` | `6S LiPo` / `21700 6S1P` 공용 크래들 전후 **`±32.0 mm`** 슬라이딩 레일, `RPi 5`+쿨러·`pdb_estop_3`·전원형 USB 3.0 허브·후방 E-Stop·IMU 마운트 | 전방 팔(`+60 mm`) 장착 시 배터리 후방 `45 mm` 이동으로 정적 피치 모멘트 `44.6%` 상쇄 확인 |
| **3B-3** | [GUIDE_3B3_MODPORT_AND_CAMERA_MOUNT.md](GUIDE_3B3_MODPORT_AND_CAMERA_MOUNT.md) | `top_deck_modport.step` · `nose_oakd_mount.step` | `mount_top_front (+60.0, 0.0, +52.0 mm)`, `80×80 mm` 도킹면, **`40×40 mm M4` 인서트(깊이 `≤ 6.0 mm`)** + **`2× Ø5.0 mm` 핀 `(0, ±25 mm)`**, `AUX_XT30`·`AUX_USB` 매립 & `+270 mm` 스텔스 `OAK-D Lite` 바이저 | 전방 `Hip_AA`(`±45°`) 및 `OAK-D` `±38°` FOV 가림 `0건`, 배선 간섭 `0건` |

---

## 3. 절대 불변 경계 규칙

* 상판 `ModPort` `M4` 열압 인서트는 하부 전장/배선 단락을 막기 위해 상판 하부 차폐벽과 함께 **볼트 관통 깊이 `≤ 6.0 mm`** 규칙을 물리적으로 보장해야 합니다.
* `AUX_XT30` 소켓은 `Pad 1=CAN_H, Pad 2=CAN_L, Pad 3=GND, Pad 4=24V VM` 방향이 역삽입되지 않도록 하우징 키잉 및 라벨을 각인합니다.

# 레고 설명서 2A (`Track 2-CAD`): 3-DOF 다리 모듈 & MGN12H 수직 지그 CAD 가이드

목표: 고관절 동축 배치와 `HTD-3M` 무릎 벨트 구동을 적용한 **3-DOF 다리 모듈(`10.5:1` 무릎, `L1=L2=160 mm`)** 과 단독 낙하·점프 검증용 **`2020 + MGN12H 500 mm` 수직 테스트 지그(`ICD-LEG-2`)** 를 설계·출력·조립합니다.

> 상위 경계 계약: [../../../contracts/icd_mechanical.md](../../../contracts/icd_mechanical.md) (`§1~2`) · [../../../contracts/system_params.yaml](../../../contracts/system_params.yaml) · 트랙 개요: [../README.md](../README.md) · 통합 허브: [../../../docs/GUIDES_INDEX.md](../../../docs/GUIDES_INDEX.md)
> **초보자 추천 — `CadPilot Overlay` 인터랙티브 가이드**: Fusion 360 화면 위에 1줄씩 떠서 코치해 주는 3개 모듈(`2A-1`~`2A-3`)은 [../cadpilot/README.md](../cadpilot/README.md)에서 바로 실행할 수 있습니다.

---

## 1. 선행 하드웨어 없이 시작하기 (`Zero-Wait` 스텁) & 진행 루틴

1. **대체 스텁 (`Track 1B` 대기 불필요)**: [../../../cad/envelopes/README.md](../../../cad/envelopes/README.md)의 액추에이터 더미 실린더(`Ø85.0 × 50.0 mm`, `PCD Ø76 / Ø32 mm`)를 마운트에 바로 결합해 다리 프레임과 지그를 먼저 설계·출력할 수 있습니다.
2. **좌/우 대칭 설계**: `FL/RL`(좌측)과 `FR/RR`(우측)은 `X-Z` 정중면 기준 대칭 미러링으로 구성합니다.
3. **공차·소재 규칙**: 구조 링크는 `PA6-CF` / `PETG-CF`, 발끝(`R_foot=14.0 mm`) 및 하드스톱 범퍼(`2.0 mm`)는 `TPU 95A`로 출력합니다.
4. **자가 검증**: 전 가동 범위(ROM) 3D 간섭 `0건`, 벨트 텐셔너 조절 여유 및 `STEP` 파일을 확인합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 산출물 (`cad/phase2_leg_jig/`) | 이번 단계에서 익히는 핵심 치수 / 기술 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **2A-1** | [GUIDE_2A1_HIP_AND_LINKS.md](GUIDE_2A1_HIP_AND_LINKS.md) | `hip_bracket.step` · `thigh_l1.step` · `calf_l2.step` | 측방 오프셋 `d1 = 39.0 mm`, 허벅지 `L1 = 160.0 mm`, 정강이 `L2 = 160.0 mm`, 동축 `Hip_FE` + `Knee_FE` 액추에이터 나란히 배치 & `PCD Ø32 mm (30°+60°k)` 출력 체결 | 몸통 `±175, ±70 mm` 코너 기준 좌/우 미러링 및 전 가동 범위 링크 간섭 `0건` |
| **2A-2** | [GUIDE_2A2_KNEE_BELT_AND_STOPS.md](GUIDE_2A2_KNEE_BELT_AND_STOPS.md) | `pulley_20t_30t_asm.step` · `tpu_foot_stops.step` | `HTD-3M 9 mm` (`405-3M`, `135T`) 벨트, 알루미늄 `6061` **`20T:30T`** 풀리(`1.5:1` → 총 `10.5:1`), 편심/아이들러 베어링 텐셔너, `TPU 95A` 발(`R=14 mm`) & `Hip_AA(±45°)/Hip_FE(-60°)/Knee_FE(-155°)` `2.0 mm` 범퍼 | 무부하 스톱 면접촉 확인, 텐셔너 스트로크 내 벨트 장력 유지, 이빨 튐 없음 |
| **2A-3** | [GUIDE_2A3_VERTICAL_JIG.md](GUIDE_2A3_VERTICAL_JIG.md) | `jig_2020_mgn12h_asm.step` · `hip_carriage_plate.step` | `2020` 알루미늄 프로파일(`≥ 600 mm`) + `MGN12H` 리니어 레일(`500 mm`, 유효 스트로크 `≥ 450 mm`), 캐리지(`20×15 mm`, `4× M3`) ↔ `Hip_AA` 더미 브래킷 연결 | 수직 슬라이드 자중 낙하 시 걸림 없음, `10 cm` 자유낙하 착지 시험 가능 |

---

## 3. 절대 불변 경계 및 안전 규칙

* 무릎 구동 풀리는 3D 프린트 수지 대신 **알루미늄 `6061` 기성/가공 풀리(`20T:30T`)** 를 사용해 `5.49 Nm` 피크 부하 시 허브 파손을 방지합니다.
* 3개 관절의 기계적 하드스톱 위치(`Knee_FE -155°`, `Hip_FE -60°`, `Hip_AA 좌 +45° / 우 -45°`)는 호밍 원점 기준이므로 임의로 변경하지 않습니다([../../../contracts/system_params.yaml](../../../contracts/system_params.yaml) 참고).

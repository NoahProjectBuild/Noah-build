# Noah 전 트랙 CadPilot Overlay 마스터 가이드 (`NOMAD v2.4.0` · 14모듈 112스텝)

이 디렉터리는 **Noah 12-DOF QDD 4족보행 로봇 & 상판 모듈러 로봇팔(`NOMAD v2.4.0`)** 의 전체 기구 트랙(`ENV`, `1B`, `2A`, `3B`, `6A`)을 **Autodesk Fusion 360** 위에서 **CadPilot Overlay (`CadLearning`)** 로 한 줄씩 직접 모델링할 수 있도록 통합한 마스터 빌더·검증·런처 허브입니다.

> 단일 진실 기준: [../../contracts/system_params.yaml](../../contracts/system_params.yaml) (`v2.4.0`) · [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md) · 전 Phase 허브: [../../docs/GUIDES_INDEX.md](../../docs/GUIDES_INDEX.md)

---

## 1. 전체 14모듈 카탈로그 (`production` 실물 출력 모드)

| 트랙 | 모듈 ID | 레시피 JSON | 난이도 / 시간 | 핵심 모델링 내용 & `STEP` 산출물 |
| :-: | :-: | :--- | :-: | :--- |
| **ENV** | `env1` | [noah-env1-icd-dummies.json](../envelopes/cadpilot/noah-env1-icd-dummies.json) | 입문 · 16분 | `Act-B` (`Ø85×50`, `PCD Ø76/Ø32`) & `ModPort-B` (`80×80`, `40×40 M4`) 더미 |
| **1B** | `1b1` | [noah-1b1-coupon-motor.json](../phase1b_actuator/cadpilot/noah-1b1-coupon-motor.json) | 입문 · 18분 | `90×90×8` H2D `PA6-CF` 공차 쿠폰 + `5010 360KV` 기준 모터 더미 |
| **1B** | `1b2` | [noah-1b2-herringbone-gears.json](../phase1b_actuator/cadpilot/noah-1b2-herringbone-gears.json) | 초중급 · 20분 | `12T/30T/72T` (`7.0:1`) 전위 헤링본 치형 & 2분할 링기어 |
| **1B** | `1b3` | [noah-1b3-carrier-hub.json](../phase1b_actuator/cadpilot/noah-1b3-carrier-hub.json) | 초중급 · 22분 | 양단 지지 유성 캐리어(`PCD Ø38.24`) + `6810-2RS` 출력 허브 (`30°+60°k`) |
| **1B** | `1b4` | [noah-1b4-pcb-cover-assembly.json](../phase1b_actuator/cadpilot/noah-1b4-pcb-cover-assembly.json) | 입문 · 20분 | `Board1 v1.0` 후방 커버(`XT30`/`USB-C`) + 스테이터 하우징 & `0.8 mm` 에어갭 |
| **2A** | `2a1` | [noah-2a1-hip-and-links.json](../phase2_leg_jig/cadpilot/noah-2a1-hip-and-links.json) | 초중급 · 22분 | `Core-A` 어깨(`d1=39`), `Shape-2` 허벅지(`L1=160`), `Calf-2` 도그렉(`L2=160`) |
| **2A** | `2a2` | [noah-2a2-knee-belt-stops.json](../phase2_leg_jig/cadpilot/noah-2a2-knee-belt-stops.json) | 초중급 · 20분 | 알루미늄 `20T:30T`(`10.5:1`), `405-3M` 벨트, `e=6 mm` 텐셔너, `Foot-A`, 하드스톱 |
| **2A** | `2a3` | [noah-2a3-vertical-jig.json](../phase2_leg_jig/cadpilot/noah-2a3-vertical-jig.json) | 입문 · 18분 | `2020 (600 mm)` + `MGN12H (500 mm)` + `92×92` 어댑터 (`10 cm` 낙하 지그) |
| **3B** | `3b1` | [noah-3b1-chassis-bulkheads.json](../phase3_chassis/cadpilot/noah-3b1-chassis-bulkheads.json) | 초중급 · 22분 | `4× 200 mm 1515` 케이지, `8 mm PA6-CF` 전단 격벽, `(±204,±70)` 외장 `Hip_AA` |
| **3B** | `3b2` | [noah-3b2-battery-avionics.json](../phase3_chassis/cadpilot/noah-3b2-battery-avionics.json) | 입문 · 20분 | `-12 mm` 드롭 벨리(`±32 mm` 배터리 레일 `44.6%` 상쇄), `RPi 5` / `PDB` / `IMU` |
| **3B** | `3b3` | [noah-3b3-modport-camera.json](../phase3_chassis/cadpilot/noah-3b3-modport-camera.json) | 초중급 · 20분 | `ModPort-B (+30,0,+52)`, 후방 `E-Stop/AUX`, `150 mm Cam-B` 붐(`+270,0,+18`) |
| **6A** | `6a1` | [noah-6a1-arm-5dof-cad.json](../modules/cadpilot/noah-6a1-arm-5dof-cad.json) | 초중급 · 22분 | `Noah-Arm` 5-DOF (`J1~J3 Act-B` + `J4~J5 STS3215` + 카본 링크, `≤1.05 kg`) |
| **6A** | `6a2` | [noah-6a2-local-buck-base.json](../modules/cadpilot/noah-6a2-local-buck-base.json) | 입문 · 18분 | `24V→7.4V/12V` 로컬 벅 트레이, `15 A` 퓨즈, `PESD1CAN`, `120 Ω` Cold-Swap |
| **6A** | `6a3` | [noah-6a3-so101-adapter-jig.json](../modules/cadpilot/noah-6a3-so101-adapter-jig.json) | 입문 · 18분 | `SO-101`/터렛 `ModPort` 볼트온 어댑터(`M4 ≤6 mm`) & 책상 `C-클램프` 테스트 지그 |

---

## 2. `Zero-Wait` 병렬 시작 및 1줄 실행 명령

1. **Fusion 360**을 실행하고 상단 `+` 옆 화살표 → **`새로운 하이브리드 디자인`** 문서를 엽니다(단위 `mm`).
2. 원하는 트랙의 첫 모듈을 아래 한 줄로 실행하면 `CadPilot Overlay`가 자동으로 켜지고 해당 트랙의 모든 모듈이 `최근 레시피`에 등록됩니다:

```powershell
# 전체 14개 레시피 빌드 + 검증 + CadLearning/guides/ 동기화
python cad/cadpilot/build_all_recipes.py --track all --sync-cadlearning

# 원하는 트랙 바로 실행 (예: env1 / 1b1 / 2a1 / 3b1 / 6a1)
python cad/cadpilot/build_all_recipes.py --track 2a --sync-cadlearning --launch 2a1
```

---

## 3. 오버레이 단축키 & `[시범]` 반자동 보조

* **`Alt + ←` / `Alt + →`**: 이전 / 다음 스텝 이동 (`Alt + ↑` / `Alt + ↓`: 세부 작업 이동)
* **`Alt + G`**: 반투명 목표 3D 실루엣(`ghostScript`) 토글
* **`[시범]` 버튼 (`showMeScript`)**: 복잡한 피처는 클릭 한 번으로 Fusion 360에 즉시 시범 생성(`Ctrl + Z`로 되돌리기 가능)
* **`Alt + R`**: Fusion 360 형상·좌표 수동 새로고침 / **`Alt + H`**: 현재 화면 AI 코칭 질문 복사

---

## 4. 자동 검증 테스트 (`pytest`)

```powershell
pytest cad/cadpilot/test_recipes_icd.py -v
```

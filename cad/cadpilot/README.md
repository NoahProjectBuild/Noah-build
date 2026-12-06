# Noah 전 트랙 CadPilot Overlay 마스터 가이드 (`NOMAD v2.4.0` · 14모듈 112스텝)

이 디렉터리는 **Noah 12-DOF QDD 4족보행 로봇 & 상판 모듈러 로봇팔(`NOMAD v2.4.0`)** 의 전체 기구 트랙(`ENV`, `1B`, `2A`, `3B`, `6A`)을 **Autodesk Fusion 360** 위에서 **CadPilot Overlay (`CadLearning`)** 로 한 줄씩 직접 모델링할 수 있도록 통합한 마스터 빌더·검증·런처 허브입니다.

> 단일 진실 기준: [../../contracts/system_params.yaml](../../contracts/system_params.yaml) (`v2.4.0`) · [../../contracts/icd_mechanical.md](../../contracts/icd_mechanical.md) · 전 Phase 허브: [../../docs/GUIDES_INDEX.md](../../docs/GUIDES_INDEX.md)

---

## 왜 `CadLearning`으로 배우면 쉽고 빠른가?

Fusion 360에 익숙하지 않은 입문자도 복잡한 조립체를 한 번에 다루지 않고 바로 따라 만들 수 있도록 설계했습니다.

* **8스텝 · 16~22분 마이크로 모듈(총 14모듈 112스텝)**: 공차 쿠폰·외곽 더미(`ENV`, `1B-1`)부터 헤링본 기어(`1B-2`), 다리(`2A`), `1515` 섀시(`3B`), 5-DOF 로봇팔(`6A`)까지 부담 없는 작업 단위로 나누어 진행합니다.
* **화면 위 1문장 지시(`≤ 55자`) + 툴바·3D 좌표 마커**: 긴 문서를 번갈아 읽거나 메뉴 위치를 찾을 필요 없이 Fusion 360 창 위에 뜬 툴바 강조와 3D 작업점 마커를 따라 바로 입력합니다.
* **`Alt + G` 반투명 3D 실루엣 & 실시간 단계 검증**: 목표 형상을 뷰포트에 겹쳐 보며 돌출 방향·위상 실수를 미리 막고, 각 단계의 완료 여부를 실시간으로 확인합니다.
* **막혔을 때 1클릭 `[시범]` 생성(`showMeScript`)**: 전위 헤링본 치형(`1B-2`)처럼 수동 스케치가 까다로운 구간은 `[시범]` 버튼 한 번으로 정밀 솔리드를 생성하고, `Ctrl + Z`로 되돌려 다시 연습할 수 있습니다.

---

## 초기 설치 & 자동 부트스트랩 (`tools/cadlearning` 내장)

* **요구 환경**: Windows 10 / 11 x64, Node.js 20+, Python 3.10+, Autodesk Fusion 360
* **`CadLearning` 앱 본체는 `Noah` 저장소의 `tools/cadlearning` 서브모듈로 내장**되어 있어 별도로 외부 폴더를 클론할 필요가 없습니다.

```powershell
# 권장: 처음부터 서브모듈 포함 클론
git clone --recurse-submodules https://github.com/srain0626/Noah.git
cd Noah

# (선택) 사전 빌드 + Fusion 360 무누수(0-leak) Add-In 1회 설치
python cad/cadpilot/build_all_recipes.py --setup --install-addin
```

* 일반 `git clone`으로 받았더라도 아래 `--setup` 또는 `--launch` 명령을 실행하면 `tools/cadlearning` 서브모듈 초기화, `npm ci`, Electron 번들 빌드가 **자동으로** 수행됩니다.
* 다른 경로의 `CadLearning` 체크아웃을 쓰고 싶다면 `CADLEARNING_DIR` 환경변수나 `--cadlearning-dir <경로>` 인자로 재정의할 수 있습니다.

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
# 전체 14개 레시피 빌드 + 검증 + 내장 tools/cadlearning/guides/ 동기화
python cad/cadpilot/build_all_recipes.py --track all --sync-cadlearning

# 바로 첫 모듈(env1) 실행 (미빌드 시 자동 설치/빌드 후 오버레이 실행)
python cad/cadpilot/build_all_recipes.py --track all --sync-cadlearning --launch env1
```

* 기본 내장 경로(`tools/cadlearning`) 외 다른 경로를 쓸 경우: `python cad/cadpilot/build_all_recipes.py --track all --sync-cadlearning --cadlearning-dir <경로> --launch env1`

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

# Noah Phase 1B — CadPilot Overlay 인터랙티브 설계 가이드

긴 문서형 CAD 가이드를 읽는 대신, **Fusion 360 화면 위에 직접 뜨는 투명 코치 오버레이(`CadPilot Overlay` / `CadLearning`)** 로 **Noah Phase 1B (`7.0:1` 전위 헤링본 QDD 액추에이터)** 전 부품을 한 줄씩 따라 만들 수 있는 레시피 모음입니다.

> 상세 기구 수식 및 도면 기준: [../../../docs/MECHANICAL_1B_ACTUATOR.md](../../../docs/MECHANICAL_1B_ACTUATOR.md) · 문서형 가이드 목차: [../guides/README.md](../guides/README.md)

---

## 1. 4단계 인터랙티브 레시피 구성 (`production` 실물 출력 모드)

전체 액추에이터를 한 번에 몰아서 그리지 않고, 초보자도 막히지 않도록 **8스텝 단위(약 18~22분)의 4개 모듈**로 나누었습니다. 모든 레시피에는 `M3` 황동 열압 인서트(`Ø4.0` 홀 + `0.5 mm` 모따기), `MR105ZZ` / `6810-2RS` (`50×65×7 mm`) 베어링 외륜 단턱, 소켓 볼트 카운터보어, 그리고 막혔을 때 1클릭으로 실행되는 **`[시범]` 스크립트**와 **`Alt+G` 반투명 3D 실루엣**이 포함되어 있습니다.

| 순서 | 레시피 JSON | 난이도 / 시간 | 단계별로 직접 만드는 부품 | 완료 후 STEP 산출물 |
| :-: | :--- | :-: | :--- | :--- |
| **1** | [noah-1b1-coupon-motor.json](noah-1b1-coupon-motor.json) | 입문 · 18분 (8스텝) | `90×90×8 mm` H2D `PA6-CF` 공차 쿠폰(`6810`·`MR105`·`Ø5` 핀·`M3` 보스) + `5010` 모터 더미 | `h2d_tolerance_coupon.step`, `motor_5010_ref.step` |
| **2** | [noah-1b2-herringbone-gears.json](noah-1b2-herringbone-gears.json) | 초중급 · 20분 (8스텝) | 1단계 `[시범]` 1클릭으로 `12T/30T/72T` 헤링본 치형 생성 후 `5010` 로터 벨 `4× M3` 직결 플랜지·베어링 포켓·2분할 링 볼트/핀홀 가공 | `sun_12t.step`, `planet_30t.step`, `ring_72t_split.step` |
| **3** | [noah-1b3-carrier-hub.json](noah-1b3-carrier-hub.json) | 초중급 · 22분 (8스텝) | 양단 지지 유성 캐리어(`PCD Ø38.24`) + `6810-2RS` 동심 베어링 캡(`Ø62.0` 걸림턱) + `30°` 위상 출력 허브(`PCD Ø32.0`) | `carrier.step`, `output_hub.step` |
| **4** | [noah-1b4-pcb-cover-assembly.json](noah-1b4-pcb-cover-assembly.json) | 입문 · 20분 (8스텝) | `Board1 v1.0`(`4× M3`) 후방 PCB 커버(`Z=0..11.5`, `XT30` 90° 포켓, `12×7` `USB-C` 슬롯) + 스테이터 하우징 & 최종 검수(`≤275 g`) | `rear_pcb_cover.step`, `actuator_asm_v24.step` |

---

## 2. 바로 실행하기 (Quick Start)

1. **Fusion 360**을 실행하고 상단 `+` 새 탭 옆 화살표를 눌러 **`새로운 하이브리드 디자인`** 문서를 엽니다 (단위: `mm`).
2. 터미널(PowerShell)에서 아래 명령을 실행하면 **CadPilot Overlay** 앱이 자동으로 켜지면서 4개 모듈이 모두 `최근 레시피` 목록에 등록되고, 첫 번째 **`1B-1` 가이드 1단계**가 화면에 바로 표시됩니다:

```powershell
node <path-to-CadLearning>/scripts/push-guide.mjs cad/phase1b_actuator/cadpilot/noah-1b4-pcb-cover-assembly.json
node <path-to-CadLearning>/scripts/push-guide.mjs cad/phase1b_actuator/cadpilot/noah-1b3-carrier-hub.json
node <path-to-CadLearning>/scripts/push-guide.mjs cad/phase1b_actuator/cadpilot/noah-1b2-herringbone-gears.json
node <path-to-CadLearning>/scripts/push-guide.mjs cad/phase1b_actuator/cadpilot/noah-1b1-coupon-motor.json
```

*(이후에는 오버레이 코치 창 상단의 **최근 레시피** 목록에서 `1B-1` ~ `1B-4`를 클릭 한 번으로 전환할 수 있습니다.)*

---

## 3. 오버레이 단축키 & 초보자 팁

* **`Alt + ←` / `Alt + →`**: 이전 / 다음 스텝으로 이동합니다.
* **`Alt + G` (Ghost Guide)**: 지금 만들 목표 부품의 반투명 3D 실루엣을 Fusion 360 화면 안에 띄우거나 끕니다.
* **`[시범]` 버튼 (`showMeScript`)**: 손으로 그리기 까다로운 단계(예: `1B-2` 1단계의 인벌류트 헤링본 기어 치형)는 코치 창의 **`[시범]`** 버튼을 누르면 Fusion 360에 즉시 생성됩니다 (`Ctrl + Z`로 언제든 되돌릴 수 있습니다).
* **`Alt + R`**: Fusion 360 형상·좌표 상태를 수동으로 새로고침합니다.
* **`Alt + H` / `"지금 화면 봐줘"`**: 진행 중 막히면 `Alt + H`를 누르거나 Antigravity 채팅창에 *"지금 화면 봐줘"*라고 입력해 실시간 3D 위치 힌트를 받을 수 있습니다.

---

## 4. 레시피 재생성 및 스키마 검증

레시피 치수나 문구를 수정한 뒤 아래 스크립트를 실행하면 4개 JSON 재생성과 TypeScript 스키마·55자 길이·내장 Python AST 검증을 한 번에 수행합니다:

```powershell
python cad/phase1b_actuator/cadpilot/build_cadpilot_recipes.py
```

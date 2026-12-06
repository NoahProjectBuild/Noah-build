# Noah — Modular 12-DOF QDD Quadruped & Mobile Manipulation Platform

![Noah v2.4.0 Modular 12-DOF QDD Quadruped & Mobile Manipulation Platform](docs/assets/noah_hero_banner.png)

`Spec v2.4.0 (NOMAD)` · `Board1 v1.0 (ESP32-S3 + SimpleFOC)` · `ROS 2 Jazzy (Ubuntu 24.04 PREEMPT_RT)` · `MuJoCo 3.x` · `Fusion 360 + CadPilot Overlay`

MIT Mini Cheetah의 12-DOF QDD 구조를 기반으로, **단품 QDD 액추에이터(Phase 1A~1C) → 3-DOF 다리·수직 지그(Phase 2) → 12-DOF 본체·안전 배전(Phase 3) → ROS 2 Jazzy / MuJoCo 3.x 보행(Phase 4) → 스테레오 비전 자율주행(Phase 5) → 상판 모듈형 로봇팔(Phase 6)** 까지 단계별로 확장하는 오픈소스 로보틱스 플랫폼입니다.

선행 하드웨어가 완성될 때까지 다음 단계 담당자가 대기하지 않도록 모듈 간 **고정 경계 계약([contracts/](contracts/README.md))**, **트랙별 독립 검증 스텁(`vcan0~4`, 파라메트릭 Xacro/MJCF, 외곽 더미 `STEP`)**, **2계층 실습 가이드 55편([docs/GUIDES_INDEX.md](docs/GUIDES_INDEX.md))**, 그리고 내장 **`tools/cadlearning`** 서브모듈 기반 **[`CadLearning` (`CadPilot Overlay`, 14모듈 112스텝)](cad/cadpilot/README.md)** 을 갖추어 여러 작업자가 전 Phase를 동시에 병렬 개발할 수 있습니다.

## 목표 형상 (Concept Renders — `v2.4.0` NOMAD 확정 사양)

| 12-DOF QDD 4족 본체 (Phase 3~5) | QDD 액추에이터 `Act-B` 분해도 (Phase 1A/1B) | 상판 `Noah-ModPort-B` 로봇팔 확장 (Phase 6) |
| :---: | :---: | :---: |
| ![Noah 12-DOF QDD 4족보행 로봇 예상 완성도](docs/assets/noah_quadruped_concept.png) | ![Noah QDD 액추에이터 모듈 예상 분해도](docs/assets/noah_actuator_exploded.png) | ![Noah 모듈형 로봇팔 모바일 매니퓰레이션 예상 완성도](docs/assets/noah_modular_arm_concept.png) |
| `COTS-A` `4× 200 mm` 블랙 `1515` 스켈레톤 케이지 + `P1-Int-B` 5종 모듈(`-12 mm` 드롭 벨리, `±32 mm` 배터리 레일, `RPi 5`/`Jetson` 호환) + 전방 `150 mm` `Cam-B` 붐(`+270, 0, +18 mm`) + `Core-A`(`d1=39 mm`, 스탠스 `218 mm`, 전폭 `346 mm`) + `Calf-2`·`Foot-A`(`R=14 mm`) | `rear_pcb_cover`(`Z=0..11.5`, 90° 저상 XT30) + `Ø54 mm` `Board1 v1.0` → `5010 360KV` + 벨 직결 `Sun 12T` → `7.0:1` 헤링본(`Z=30.5..42.5`) → 동심 **`6810-2RS` (`50×65×7`)** + `Core-A` 크라운 전면 캡 (`Ø85×50 mm`, `Z_max=+52.0 mm` 파일럿, `≤ 275 g`) | 동일 `1515` 본체 `ModPort-B`(`+30, 0, +52 mm`, `X=+10/+50` 크로스바 `M4` 직결)에 `Noah-Arm` 5-DOF 매니퓰레이터 또는 `SO-101` 어댑터 볼트온 장착(후방 `AUX_XT30` Cold-Swap · `AUX_USB`) |

---

## 빠른 시작 (Quick Start)

> **전 Phase 통합 가이드 허브 (Phase 0~6)**: Tier 1 기술 레퍼런스 9편과 Tier 2 실습 가이드 55편 전체 목차는 **[docs/GUIDES_INDEX.md](docs/GUIDES_INDEX.md)** 에 정리되어 있습니다. 새 가이드를 작성·보완할 때는 [docs/GUIDE_AUTHORING_TEMPLATE.md](docs/GUIDE_AUTHORING_TEMPLATE.md) 표준을 따릅니다.

### 클론 및 서브모듈 초기화 (`tools/cadlearning` 포함)
```powershell
# 권장: 내장 CadLearning 오버레이 서브모듈 포함 클론
git clone --recurse-submodules https://github.com/srain0626/Noah.git
cd Noah

# 일반 clone 이후 서브모듈만 별도 초기화할 때
git submodule update --init --recursive
```

### 1. 사양 · 경계 계약(ICD) · 개발환경 확인 (Phase 0 — 완료)
* [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) — 공차중량 `≤ 5.75 kg`(공칭 `5.595 kg` LiPo / `5.665 kg` 21700), 동적 보행 탑재 `≤ 1.15 kg`(총중량 `≤ 6.90 kg`), 정적 작업 탑재 `≤ 1.60 kg`(총중량 `≤ 7.35 kg`), `7.0:1`/`10.5:1` 토크 예산, `Noah-ModPort-B`, `ROS 2 Jazzy` 설계 기준
* [contracts/README.md](contracts/README.md) & [contracts/system_params.yaml](contracts/system_params.yaml) — 다인 병렬 개발용 기구·전장/CAN·ROS 2 인터페이스 단일 수치 기준선(`v2.4.0`, 4종 ICD)
* [docs/BOM_PHASE1_LEG.md](docs/BOM_PHASE1_LEG.md) & [docs/guides_phase0/README.md](docs/guides_phase0/README.md) — 1단계 부품 목록 및 2-레포 워크플로우·ICD 검증·환경 구축 가이드(`GUIDE_0A~0C`)

### 2. `Ø54 mm` 4층 FOC 드라이버 PCB (Phase 1A — 완료)
* **직접 설계하기**: [hardware/easyeda/README.md](hardware/easyeda/README.md) 목차를 따라 [GUIDE_1A1_POWER.md](hardware/easyeda/GUIDE_1A1_POWER.md) ~ [GUIDE_1A5_PCB_LAYOUT.md](hardware/easyeda/GUIDE_1A5_PCB_LAYOUT.md) 순서로 EasyEDA Pro에서 회로도·4층 레이아웃을 작성합니다 (`ENC_CS=GPIO21`, `DRV8323RS 0x06=0x0243`).
* **바로 발주하기**: DRC `0건` 검증 완료 Gerber/BOM/CPL 제조 패키지는 [hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md)와 [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md)를 참고하세요.
* **AI 연동 자동화**: `easyeda-mcp-pro` 및 MCP 독립형 `.eext` 확장(`Direct Bridge`) 사용법은 [docs/EASYEDA_AI_AUTOMATION.md](docs/EASYEDA_AI_AUTOMATION.md)에 수록되어 있습니다.

### 3. `CadLearning` (`CadPilot Overlay`)로 전 트랙 CAD 배우기 (`ENV` · `1B` · `2A` · `3B` · `6A`, 14모듈 112스텝)
**요구 환경**: Windows 10/11 x64, Node.js 20+, Python 3.10+, Autodesk Fusion 360 (`tools/cadlearning` 서브모듈 내장, 다른 체크아웃 사용 시 `CADLEARNING_DIR` 환경변수 또는 `--cadlearning-dir`로 지정).

* **1줄 자동 부트스트랩 & 실행**: `--setup --install-addin` 또는 `--launch` 실행 시 서브모듈 초기화, `npm ci`, Electron 빌드, Fusion 360 Add-In 설치가 자동으로 수행됩니다.
* **화면 위 코칭 · 실루엣 · `[시범]` 생성**: `≤ 55자` 단계 지시, 툴바·3D 좌표 마커, `Alt + G` 반투명 3D 실루엣, 전위 헤링본 치형 등 까다로운 피처를 1클릭 생성하는 `[시범]` 버튼(`Ctrl + Z` 복구 가능)을 제공합니다.
* **전체 카탈로그 & 실행 허브**: [cad/cadpilot/README.md](cad/cadpilot/README.md) (`env1`, `1b1~1b4`, `2a1~2a3`, `3b1~3b3`, `6a1~6a3`)
  ```powershell
  # 1회 사전 빌드 및 Fusion 360 Add-In 설치
  python cad/cadpilot/build_all_recipes.py --setup --install-addin

  # 14개 레시피 빌드 + 검증 + 첫 모듈(env1) 오버레이 실행
  python cad/cadpilot/build_all_recipes.py --track all --sync-cadlearning --launch env1

  # Fusion 360 없이 헤드리스 ICD/치수 정합성 검증 (19개 pytest 케이스)
  python -m pytest cad/cadpilot/test_recipes_icd.py -v
  ```

#### Phase 1B 단품 QDD 액추에이터 문서형 가이드 & 기어 수식 검증
* **문서형 가이드 & 레퍼런스**: [cad/phase1b_actuator/guides/README.md](cad/phase1b_actuator/guides/README.md) (`GUIDE_1B1~1B4`), [cad/phase1b_actuator/cadpilot/README.md](cad/phase1b_actuator/cadpilot/README.md), [docs/MECHANICAL_1B_ACTUATOR.md](docs/MECHANICAL_1B_ACTUATOR.md) (`Z=0..+52 mm` `Act-B` 스택업·ISO 21771 전위 수식·동심 `6810-2RS`)
* **기어 치형 수식·벽두께 검증**:
  ```powershell
  python cad/phase1b_actuator/scripts/generate_noah_herringbone_gears.py --verify
  ```

### 4. ESP32-S3 SimpleFOC + MIT-CAN 펌웨어 & 단품 벤치 (Phase 1C — `1C-0` 패치 · 가이드 완료)
공용 인프라(`1C-0`: `7.0:1 / 25A / 6.0Nm`, `twai_can_esp32` RX ISR 저지터 수신, CLI `id 1..15`, `DRV8323` SPI 자동 재초기화, `max_phase_abs_a` SW OCP)와 하드웨어 드라이버(`drivers/`), 호스트 채점기(`grade.ps1`)가 준비되어 있습니다. **`main` 브랜치의 `include/core/*.h`와 `software/leg_controller/*.py`는 학습용 `TODO` / `___` 빈칸 상태로 유지되므로**, `grade.ps1 0`만 `main`에서 바로 통과하고 `grade.ps1 1~5`, `grade.ps1 pio`, `pytest software/leg_controller/tests`는 작업 브랜치(`my-progress` 또는 제작 포크)에서 빈칸을 채운 뒤 통과합니다.

1. 핀맵·안전 불변식 테스트 (`Stage 0` — Windows MSVC `cl.exe` / `vcvars64.bat` 필요; PlatformIO ESP32-S3 크로스 컴파일 `grade.ps1 pio`는 MSVC 없이 실행 가능):
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 0
   ```
2. [firmware/actuator_esp32s3/guides/README.md](firmware/actuator_esp32s3/guides/README.md)의 **1C-0 ~ 1C-7** 가이드를 따라 구현·채점 후 실물 5단계 브링업(`1C-7`)을 진행합니다:
   * `1C-1` 아날로그 센서(`VBUS`, `NTC`, 션트 전류): `.\firmware\actuator_esp32s3\grade.ps1 1`
   * `1C-2` SPI 프로토콜(`DRV8323RS`, `MT6701` CRC-6): `.\firmware\actuator_esp32s3\grade.ps1 2`
   * `1C-3` MIT-CAN 8바이트 코덱: `.\firmware\actuator_esp32s3\grade.ps1 3`
   * `1C-4` QDD 임피던스 제어 & 열 디레이팅: `.\firmware\actuator_esp32s3\grade.ps1 4`
   * `1C-5` 안전 상태머신(FSM) & 워치독: `.\firmware\actuator_esp32s3\grade.ps1 5`
   * `1C-6` PC 호스트 MIT-CAN 코덱 & 가상 QDD 벤치: `python -m pytest software/leg_controller/tests -v`

### 5. 병렬 트랙 동시 착수 (Phase 2 ~ Phase 6 — 전 트랙 가이드 & 스텁 완비)
실물 보드나 선행 CAD가 없더라도 각 트랙의 독립 스텁(`vcan0~4` 멀티노드 데몬, 파라메트릭 Xacro/MJCF, 외곽 더미 `STEP`)만으로 단독 검증할 수 있습니다. `software/ros2_ws/` 런타임은 **Ubuntu 24.04 LTS + ROS 2 Jazzy (`PREEMPT_RT` 권장) + SocketCAN(`vcan0~4`)** 환경을 기준으로 구성되어 있습니다.

* **ENV (외곽 더미 엔벨로프)**: [엔벨로프 안내](cad/envelopes/README.md) · [`CadLearning 1모듈(env1)`](cad/envelopes/cadpilot/README.md)
* **Phase 2 (3-DOF 다리 · 수직 지그 · SocketCAN · 호밍/점프)**: [다리/지그 가이드](cad/phase2_leg_jig/guides/README.md) · [`CadLearning 3모듈(2a1~2a3)`](cad/phase2_leg_jig/cadpilot/README.md) · [`noah_hardware`](software/ros2_ws/src/noah_hardware/guides/README.md) · [`noah_leg_controllers`](software/ros2_ws/src/noah_leg_controllers/guides/README.md)
* **Phase 3 (6S 안전 PDB · 12-DOF 섀시 · RPi 5 RT · 상태추정)**: [안전 PDB 레퍼런스](docs/HARDWARE_3_SAFETY_PDB.md) · [`pdb_estop_3`](hardware/pdb_estop_3/guides/README.md) · [몸통/ModPort 가이드](cad/phase3_chassis/guides/README.md) · [`CadLearning 3모듈(3b1~3b3)`](cad/phase3_chassis/cadpilot/README.md) · [`noah_state_estimator`](software/ros2_ws/src/noah_state_estimator/guides/README.md)
* **Phase 4 (MuJoCo 3.x 트윈 · 자세/VMC Trot/ONNX RL)**: [MuJoCo 트윈 레퍼런스](docs/SIM_4_MUJOCO_TWIN.md) · [`sim/mujoco`](sim/mujoco/guides/README.md) · [`noah_locomotion`](software/ros2_ws/src/noah_locomotion/guides/README.md)
* **Phase 5 (스테레오 뎁스 지형맵 · 실내 자율주행)**: [`noah_perception_nav`](software/ros2_ws/src/noah_perception_nav/guides/README.md)
* **Phase 6 (`Noah-Arm` / `SO-101` 어댑터 · `MoveIt 2` 전신 협조)**: [확장 모듈 가이드](cad/modules/guides/README.md) · [`CadLearning 3모듈(6a1~6a3)`](cad/modules/cadpilot/README.md) · [`noah_manipulation`](software/ros2_ws/src/noah_manipulation/guides/README.md)

### 6. 2-레포 협업 모델 & 업스트림 가이드 PR 규칙
* **가이드 기준 레포 (`srain0626/Noah` `main`)**: 공개 스타터 키트(`TODO` 빈칸 유지)·경계 계약(`contracts/`)·가이드·검증 완료 하드웨어만 유지하며, 새 단계 시작 시 공용 산출물을 `main`에 먼저 반영합니다.
* **팀 실물 제작 레포 (`Org Fork` / `Use this template`)**: 다인 실물 제작·학습 빈칸 풀이·개체별 캘리브레이션은 별도 제작 레포(또는 개인 로컬 `my-progress` 브랜치)에서 진행하고 `main`을 주기적으로 머지합니다.
* **전 Phase 가이드 역기여 의무**: Phase 0~6 개발 중 새로 작성·보완한 가이드·트러블슈팅·공용 스켈레톤/드라이버 개선분은 개인 답안을 분리해 메인 레포(`srain0626/Noah`)로 PR 기여합니다 ([AGENTS.md](AGENTS.md), [CONTRIBUTING.md](CONTRIBUTING.md), [PR 템플릿](.github/PULL_REQUEST_TEMPLATE.md)).

---

## 마일스톤 및 확정 시스템 사양 (`NOMAD v2.4.0`)

| Phase | 핵심 목표 | 현재 상태 |
| :---: | :--- | :---: |
| **Phase 0** | 체급(`≤ 5.75 kg`, 공칭 `5.595 kg`) · `contracts/` 4종 ICD · BOM · 개발환경 가이드(`0A~0C`) | **완료 (`v2.4.0`)** |
| **Phase 1A** | `Ø54 mm` 4층 FOC 드라이버 PCB (`Board1 v1.0`, DRC `0건`, JLCPCB 패키지) | **완료** |
| **Phase 1B** | `7.0:1` 전위 헤링본 QDD 기구 레퍼런스 · 기어 스크립트 · `CadLearning` 4모듈(`1b1~1b4`) | **가이드·레시피 완료 / 출력 대기** |
| **Phase 1C** | `ESP32-S3` SimpleFOC + MIT-CAN 스타터 키트 · `1C-0` 패치 · `1C-0~7` 가이드 | **인프라·가이드 완료 / 실물 대기** |
| **Phase 2 ~ 6** | 3-DOF 다리/지그 · 12-DOF 본체/`pdb_estop_3` · MuJoCo/RL · 비전 · `Noah-Arm` · `CadLearning` 10모듈(`env1`, `2a`, `3b`, `6a`) | **가이드·14모듈 레시피·19종 ICD 테스트 완료** |

| 시스템 항목 | 확정 제원 ([contracts/system_params.yaml](contracts/system_params.yaml) `v2.4.0`) |
| :--- | :--- |
| **체급 / 탑재량** | 공차중량 **`5.595 kg` (`LiPo`) / `5.665 kg` (`21700`)** (`≤ 5.75 kg`) · 동적 보행 탑재 **`≤ 1.15 kg`** (`Gross ≤ 6.90 kg`) · 정적 매니퓰레이션 탑재 **`≤ 1.60 kg`** (`Gross ≤ 7.35 kg`) |
| **섀시 / 기구 치수** | `COTS-A` `4× 200 mm` `1515` 케이지 · 고관절 `408×140 mm`(`Hip_AA ±204, ±70`) · 스탠스 `218 mm`(보행 트림 `190 mm`) · 전폭 `346 mm` · 기구학적 서기 높이 **`226.3 mm` (`Knee=-90°`) / `262.1 mm` (`-70°`)** |
| **QDD 액추에이터 (`Act-B`)** | 후방 샤프트 `5010 360KV` + **`7.0:1` 전위 헤링본 1단 유성**(`12/30/72`, $m_t=0.90\text{ mm}, \beta=22^\circ, x_{n,s}=+0.28$, `Z=+37.5` 2분할 링, 벨 직결 `Sun 12T`, `MR105ZZ ×2`, 동심 **`6810-2RS` (`50×65×7`)**), **`Ø85×50 mm`**(`Z_max=+52.0 mm` 파일럿), `≤ 275 g` (`~268 g`), 연속/피크 **`1.54 / 3.85 Nm`**, 반사관성 `0.00137 kg·m²` |
| **어깨·정강이 (`Core-A`/`Calf-2`)** | `[Hip \| 28 mm 코어 \| Knee]` 동축 + `Core-A` 일체형 크라운(`d1=39.0 mm`) + `6808-2RS` 외측 허브 + **`HTD-3M 405-3M`**(`20T:30T`, `10.5:1`, 연속/피크 **`2.19 / 5.49 Nm`**, 반사관성 `0.00309 kg·m²`) + **`Calf-2`**(`L1=L2=160 mm`, `+22 mm` 도그렉 + `Ø14×12×100` 카본 직관) + **`Foot-A`**(`R=14 mm` `TPU 95A`) |
| **드라이버 PCB / 안전 한계** | `Ø54.0 mm` 4층 `Board1 v1.0`: `ESP32-S3-WROOM-1-N8` + `DRV8323RSRGZR` (`0x0243`, `ENC_CS=GPIO21`) + `AON6262E ×6` + `5 mΩ ×3` + `MT6701CT-ACD-R` + `SN65HVD230DR` · **`VBUS < 6 V` 아밍 차단, `200 ms` CAN 워치독, `75~90 °C` 열 디레이팅** |
| **온보드 연산 / CAN** | **Raspberry Pi 5** 90° 횡배치 (`Jetson Orin Nano` 무개조 호환, **ROS 2 Jazzy `ros2_control`**) + **`4+1` 채널 `1 Mbps` CAN** (`can0~can3` 다리 `1 kHz` + `can4` 상판 확장) |
| **전원 / 안전 배전** | `P1-Int-B` `-12 mm` 유니버설 드롭 벨리(`Z_bot=-57.5 mm`, `±32 mm` 배터리 레일 `44.6%` 모멘트 상쇄) + `45 A` 퓨즈 + **E-Stop 연동 `> 28.5 V` 브레이크 초퍼(`VBUS < 30.5 V`)** + 듀얼 `5V` 벅 |
| **상판 `Noah-ModPort-B`** | `mount_top_front (+30, 0, +52 mm)` `80×80 mm` 도킹면 (`40×40 mm M4 ≤ 6 mm`, `2× Ø5 H7` 핀) + 후방 `E-Stop`·`AUX_XT30` Cold-Swap(`24V 15A`)·`AUX_USB` + 전방 `150 mm` `Cam-B` 붐(`+270, 0, +18 mm`) |

---

## 로컬 검증 및 테스트 명령

| 대상 | 명령어 | 요구 도구 | `main` 브랜치 기본 결과 |
| :--- | :--- | :--- | :--- |
| **전 트랙 `CadPilot` & ICD** | `python -m pytest cad/cadpilot/test_recipes_icd.py -v` | Python 3.10+, `pytest`, `pyyaml` | **즉시 통과 (19 passed)** |
| **헤링본 기어 치형·간극** | `python cad/phase1b_actuator/scripts/generate_noah_herringbone_gears.py --verify` | Python 3.10+ | **즉시 통과 (exit 0)** |
| **펌웨어 Stage 0 불변식** | `.\firmware\actuator_esp32s3\grade.ps1 0` | Windows MSVC (`cl.exe` / `vcvars64.bat`) | **즉시 통과 (`1~5`는 `TODO` 풀이 후)** |
| **ESP32-S3 펌웨어 빌드** | `.\firmware\actuator_esp32s3\grade.ps1 pio` | PlatformIO (`pio`) | **빌드 확인 (`TODO` 풀이 전 링커/심볼 확인 가능)** |
| **PC MIT-CAN 호스트 벤치** | `python -m pytest software/leg_controller/tests -v` | Python 3.10+, `pytest` | **`TODO` 빈칸 풀이 후 통과** (`my-progress`/제작 포크) |

---

## 저장소 구조

| 경로 | 설명 |
| :--- | :--- |
| [contracts/](contracts/README.md) | **병렬 개발 경계 계약 (ICD 4종)**: `system_params.yaml` (`v2.4.0`), 기구 플랜지(`PCD Ø76/Ø32`), 안전 전장/CAN, ROS 2 5-파라미터 규격 |
| [AGENTS.md](AGENTS.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) | 공동 개발 및 업스트림 PR 헌장, 병렬 트랙별 기여 절차([PR 템플릿](.github/PULL_REQUEST_TEMPLATE.md)), 고전압·회생제동 안전 정책 |
| [docs/GUIDES_INDEX.md](docs/GUIDES_INDEX.md) · [docs/GUIDE_AUTHORING_TEMPLATE.md](docs/GUIDE_AUTHORING_TEMPLATE.md) | **전 Phase (0~6) 통합 가이드 허브** (Tier 1 레퍼런스 **9편** · Tier 2 실습 가이드 **55편** · `CadLearning` **14모듈**) 및 집필 표준 |
| [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) · [docs/ROADMAP.md](docs/ROADMAP.md) | 전체 시스템 사양서(`v2.4.0`), Phase 0~6 정량 합격 게이트(DoD) 및 오픈 기여 트랙 |
| [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md) · [docs/MECHANICAL_1B_ACTUATOR.md](docs/MECHANICAL_1B_ACTUATOR.md) · [docs/FIRMWARE_1C_ACTUATOR.md](docs/FIRMWARE_1C_ACTUATOR.md) | 액추에이터 단품 3대 Tier 1 레퍼런스 (1A FOC PCB · 1B 헤링본 기구 · 1C ESP32-S3 펌웨어) |
| [docs/HARDWARE_3_SAFETY_PDB.md](docs/HARDWARE_3_SAFETY_PDB.md) · [docs/SIM_4_MUJOCO_TWIN.md](docs/SIM_4_MUJOCO_TWIN.md) | Phase 3 6S 회생 브레이크 안전 PDB 및 Phase 4 MuJoCo 3.x 5-파라미터 디지털 트윈 레퍼런스 |
| [hardware/easyeda/](hardware/easyeda/README.md) · [hardware/jlcpcb/](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md) · [hardware/pdb_estop_3/](hardware/pdb_estop_3/README.md) | `Board1 v1.0` 회로/레이아웃 가이드, Direct Bridge 확장, JLCPCB 발주 패키지, `5-Branch` 안전 PDB |
| [cad/cadpilot/](cad/cadpilot/README.md) · `tools/cadlearning/` | **`CadLearning` (`CadPilot Overlay`) 허브 & 내장 서브모듈**: 전 트랙 14모듈(112스텝) 인터랙티브 CAD 빌더·검증(`19` pytest)·자동 부트스트랩 |
| [cad/phase1b_actuator/](cad/phase1b_actuator/README.md) ([cadpilot/](cad/phase1b_actuator/cadpilot/README.md)) | `[Track 1B]` `7.0:1` 헤링본 액추에이터 가이드, 파라메트릭 기어 스크립트, `1B-1~4` CadPilot 레시피 |
| [cad/envelopes/](cad/envelopes/README.md) · [cad/phase2_leg_jig/](cad/phase2_leg_jig/README.md) · [cad/phase3_chassis/](cad/phase3_chassis/README.md) · [cad/modules/](cad/modules/README.md) | `[ENV / Track 2 / 3 / 6-CAD]` 외곽 더미 엔벨로프, 3-DOF 다리·수직 지그, 몸통(`1515`·`ModPort-B`·`Cam-B`), 상판 로봇팔 CAD & 각 트랙 `cadpilot/` |
| [firmware/actuator_esp32s3/](firmware/actuator_esp32s3/platformio.ini) · [software/leg_controller/](software/leg_controller/bench_cli.py) | `[Track 1C]` ESP32-S3 SimpleFOC + MIT-CAN 펌웨어, `grade.ps1`, `GUIDE_1C0~1C7`, PC 단품 벤치 CLI |
| [software/ros2_ws/](software/ros2_ws/README.md) · [sim/mujoco/](sim/mujoco/README.md) | `[Track 2B ~ 6-SW]` **ROS 2 Jazzy (`ros2_control`)** 8개 표준 패키지 및 MuJoCo 3.x 디지털 트윈 |

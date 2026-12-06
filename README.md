# Noah — Modular 12-DOF QDD Quadruped & Mobile Manipulation Platform

MIT Mini Cheetah 아키텍처에서 출발해 **단품 QDD 액추에이터(Phase 1A~1C) → 3-DOF 다리·수직 지그(Phase 2) → 12-DOF 본체(Phase 3) → ROS 2 Jazzy / MuJoCo 보행(Phase 4) → 비전 자율주행(Phase 5) → 상판 모듈형 로봇팔(Phase 6)** 로 확장되는 오픈소스 로보틱스 프로젝트입니다.

선행 하드웨어가 완성될 때까지 다음 단계 작업자가 기다리지 않도록, 모듈 간 **고정 경계 계약([contracts/](contracts/README.md))** 과 **트랙별 격리 디렉터리·가상 스텁(`vcan`, 파라메트릭 MJCF, 더미 엔벨로프)** 을 제공해 여러 사람이 각 Phase를 동시에 개발할 수 있습니다.

## 목표 형상 (Concept Renders — `v2.3` 확정 사양 기준)

| 12-DOF QDD 4족 본체 (Phase 3~5) | QDD 액추에이터 1호기 분해도 (Phase 1A/1B) | 상판 `Noah-ModPort` 로봇팔 확장 (Phase 6) |
| :---: | :---: | :---: |
| ![Noah 12-DOF QDD 4족보행 로봇 예상 완성도](docs/assets/noah_quadruped_concept.png) | ![Noah QDD 액추에이터 모듈 예상 분해도](docs/assets/noah_actuator_exploded.png) | ![Noah 모듈형 로봇팔 모바일 매니퓰레이션 예상 완성도](docs/assets/noah_modular_arm_concept.png) |
| MIT Mini Cheetah식 전·후방 `Ab/Ad` 롤 → `[내측 Hip \| 중앙 T-허브 \| 외측 Knee]` 전방 돌출 샌드위치(`3×4=12축`) + 중공 벨트 내장 상부 링크, 상판 `ModPort` | `Ø54 mm` 4층 FOC PCB → 측면 피그테일 커버 → `5010 360KV` → `7.0:1` 헤링본 & 링(`PCD Ø76`) → `6708-2RS ×2` 복열 베어링 → `PCD Ø32` 출력 허브 | 동일 12-DOF 본체의 상판 `Noah-ModPort` 그리드에 `Noah-Arm` 5-DOF 하이브리드 매니퓰레이터 장착(`AUX_XT30`·`USB-C` 직결) |

---

## 빠른 시작 (Quick Start)

> **전 Phase 통합 가이드 허브 (Phase 0~6)**: 전체 2계층 가이드 목차와 트랙별 `레고 설명서` 시작점은 **[docs/GUIDES_INDEX.md](docs/GUIDES_INDEX.md)** 를 참고하세요. 새 가이드를 작성할 때는 [docs/GUIDE_AUTHORING_TEMPLATE.md](docs/GUIDE_AUTHORING_TEMPLATE.md) 표준을 따릅니다.

### 1. 전체 사양 · 경계 계약 · BOM 확인 (Phase 0)
* [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) — 체급(`≤ 5.65 kg`), `7.0:1`/`10.5:1` 토크 예산, 안전 배전, 상판 `Noah-ModPort`, `ROS 2 Jazzy` 설계 기준
* [contracts/README.md](contracts/README.md) & [contracts/system_params.yaml](contracts/system_params.yaml) — 다인 병렬 개발용 기구·전장/CAN·ROS 2 인터페이스 계약서(ICD)
* [docs/BOM_PHASE1_LEG.md](docs/BOM_PHASE1_LEG.md) — 액추에이터 1호기 및 3-DOF 다리·수직 지그 부품 목록
* [docs/guides_phase0/README.md](docs/guides_phase0/README.md) — Phase 0 2-레포 세팅 · ICD 검증 · 개발환경 구축 레고 설명서

### 2. Ø54 mm 4층 FOC 드라이버 PCB (Phase 1A — 완료)
* **직접 설계하기**: [hardware/easyeda/README.md](hardware/easyeda/README.md) 목차를 따라 [GUIDE_1A1_POWER.md](hardware/easyeda/GUIDE_1A1_POWER.md) ~ [GUIDE_1A5_PCB_LAYOUT.md](hardware/easyeda/GUIDE_1A5_PCB_LAYOUT.md) 순서로 EasyEDA Pro에서 회로도·4층 레이아웃을 실습합니다.
* **바로 발주하기**: 검증 완료된 Gerber/BOM/CPL 패키지는 [hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md)와 [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md)를 참고하세요.
* **AI 자동화 연동**: `easyeda-mcp-pro` 및 커스텀 `.eext` 확장(`Direct Bridge`) 설정은 [docs/EASYEDA_AI_AUTOMATION.md](docs/EASYEDA_AI_AUTOMATION.md)에 정리되어 있습니다.

### 3. ESP32-S3 SimpleFOC + MIT-CAN 펌웨어 스타터 키트 (Phase 1C)
하드웨어 드라이버(`drivers/`)와 호스트 테스트 하네스(`grade.ps1`)가 기본 제공되며, 핵심 로직(`include/core/*.h` 및 `software/leg_controller/*.py`)은 직접 구현하며 배울 수 있도록 `TODO` 빈칸으로 비워져 있습니다.

1. 핀맵 불변식 테스트 (`Stage 0` — Windows MSVC `vcvars64.bat` 필요, 전체 펌웨어 컴파일은 `grade.ps1 pio`):
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 0
   ```
2. [firmware/actuator_esp32s3/guides/README.md](firmware/actuator_esp32s3/guides/README.md)의 **1C-0 ~ 1C-7** 가이드를 따라 학습·구현 후 채점합니다(`1C-0` 공용 인프라 해설, `1C-7` 실물 5단계 브링업 포함):
   * `1C-1` 아날로그 센서(`VBUS`, `NTC`, 션트 전류): `.\firmware\actuator_esp32s3\grade.ps1 1`
   * `1C-2` SPI 프로토콜(`DRV8323RS`, `MT6701` CRC-6): `.\firmware\actuator_esp32s3\grade.ps1 2`
   * `1C-3` MIT-CAN 8바이트 코덱: `.\firmware\actuator_esp32s3\grade.ps1 3`
   * `1C-4` QDD 임피던스 제어 & 열 디레이팅: `.\firmware\actuator_esp32s3\grade.ps1 4`
   * `1C-5` 안전 상태머신(FSM) & 워치독: `.\firmware\actuator_esp32s3\grade.ps1 5`
   * `1C-6` PC 호스트 MIT-CAN 코덱 & 가상 QDD 벤치: `python -m pytest software/leg_controller/tests -v`

### 4. 병렬 트랙 참여하기 (Phase 1B ~ Phase 6 동시 진행)
* 기구 CAD([phase1b_actuator](cad/phase1b_actuator/guides/README.md) ~ [modules](cad/modules/guides/README.md)), 안전 배전 보드([pdb_estop_3](hardware/pdb_estop_3/guides/README.md)), `ROS 2 Jazzy` 제어·시뮬레이션·비전·매니퓰레이션([ros2_ws](software/ros2_ws/README.md), [sim/mujoco](sim/mujoco/guides/README.md))은 [docs/GUIDES_INDEX.md](docs/GUIDES_INDEX.md)와 [docs/ROADMAP.md](docs/ROADMAP.md)의 트랙별 스텁·레고 설명서 목차를 따라 독립적으로 착수할 수 있습니다.

### 5. 2-레포 협업 구조 (가이드 레포 vs 팀 실물 제작 레포)
* **`Noah` (`main`, GitHub Template)**: 누구나 처음부터 따라 만들 수 있는 공개 스타터 키트·가이드·스켈레톤·검증된 하드웨어 설계를 유지합니다. 새 단계(Phase/Stage)를 시작할 때는 공용 문서를 먼저 `main`에 푸시합니다.
* **팀 실물 제작 레포 (권장: Org Fork / Template)**: 다른 사람과 함께 실제 로봇을 제작할 때는 팀 **GitHub Organization**으로 이 레포를 **Fork**하거나 상단의 **`Use this template`** 버튼으로 별도 제작 레포(예: `<org>/Noah-build`)를 만들어 전 Phase(Phase 1~6)의 실물 구현·개체별 캘리브레이션·팀 실험을 협업합니다.
* **개인 단독 학습**: 별도 제작 레포 없이 로컬 작업 브랜치(`my-progress` 등)에서 빈칸을 채우며 `git merge main`으로 최신 기준선을 반영할 수도 있습니다.
* **가이드 업스트림 PR 기여 의무 (전 Phase 필수)**: `Phase 0 ~ Phase 6` 모든 Phase에서 개발을 진행하며 새로 생성·수정한 모든 가이드·트러블슈팅·공용 개선 사항은 **반드시 메인 레포(`srain0626/Noah`)로 자동/필수 PR 기여**해야 합니다. (AI 에이전트 자동 준수 규칙은 [AGENTS.md](AGENTS.md) 및 [CONTRIBUTING.md](CONTRIBUTING.md) 참고.)

---

## 확정 시스템 기준 (`v2.3`)

| 항목 | 사양 |
| :--- | :--- |
| **체급 / 탑재량** | 기본 본체 공차중량 **`≤ 5.65 kg`** (`L1=L2=160 mm`, `350×140 mm` 바디) + 상판 동적 보행 페이로드 **`≤ 1.15 kg`** (`Gross ≤ 6.80 kg`) |
| **QDD 액추에이터** | 후방 샤프트 `5010 360KV` + **`7.0:1` 전위 헤링본 1단 유성감속기**($m_t=0.90\text{ mm}, x_{n,s}=+0.28$, 2분할 링, `MR105ZZ ×2`, `6708-2RS ×2`, 외곽 `Ø85×68 mm`, `≤ 305 g`, 피크 `3.85 Nm`) |
| **무릎 벨트 구동** | 고관절 동축 배치 + **`HTD-3M 9 mm` (`405-3M`) + 알루미늄 풀리(`20T:30T`)** + 텐셔너 (`총 10.5:1`, 피크 `5.49 Nm`) |
| **드라이버 PCB** | `Ø54.0 mm` 4층 `Board1 v1.0`: `ESP32-S3-WROOM-1-N8` + `DRV8323RSRGZR` + `AON6262E ×6` + `5 mΩ ×3` + `MT6701CT-ACD-R` + `SN65HVD230DR` |
| **온보드 연산 / CAN** | **Raspberry Pi 5** (`Ubuntu 24.04` + 커스텀 `PREEMPT_RT`, **ROS 2 Jazzy `ros2_control`**) + **`4+1` 채널 `1 Mbps` CAN** (`can0~can3` 다리 `1 kHz` + `can4` 상판 확장) |
| **전원 / 안전 배전** | `6S` 배터리(`XT60`) + `45A Slow-Blow` 퓨즈 + **E-Stop 연동 `> 28.5 V` 회생 브레이크 초퍼** + 듀얼 `5.1V/5A + 5.0V/3A` 동기식 벅 |
| **모듈러 확장 (`ModPort`)** | 상판 `mount_top_front` `40×40 mm M4` 그리드 + `AUX_XT30`(`24V 15A` + `can4`, Cold-Swap) + 차폐 `AUX_USB` (`Noah-Arm` / `SO-101` 등 장착) |

---

## 저장소 구조

| 경로 | 내용 |
| :--- | :--- |
| [contracts/](contracts/README.md) | **병렬 개발 경계 계약 (ICD)**: `system_params.yaml`, 기구 플랜지(`PCD Ø76/Ø32`), 안전 전장/CAN, ROS 2 5-파라미터 규격 |
| [AGENTS.md](AGENTS.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) | 에이전트 공동 개발 헌장, 병렬 트랙별 PR 가이드, 고전압·회생제동 안전 수칙 |
| [docs/GUIDES_INDEX.md](docs/GUIDES_INDEX.md) · [docs/GUIDE_AUTHORING_TEMPLATE.md](docs/GUIDE_AUTHORING_TEMPLATE.md) | **전 Phase (0~6) 2계층 통합 가이드 허브** 및 Tier 1/2 가이드 집필 표준 템플릿 |
| [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) · [docs/ROADMAP.md](docs/ROADMAP.md) | 전체 시스템 사양서(`v2.3`), Phase 0~6 정량 합격 게이트(DoD) 및 오픈 기여 트랙 |
| [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md) · [docs/FIRMWARE_1C_ACTUATOR.md](docs/FIRMWARE_1C_ACTUATOR.md) | Stage 1A FOC 보드 확정 사양·핀맵 및 Stage 1C 펌웨어 아키텍처·5단계 브링업 |
| [hardware/easyeda/](hardware/easyeda/README.md) · [hardware/jlcpcb/](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md) | `Board1 v1.0` 설계 가이드 목차(`GUIDE_1A1~1A5`), Direct Bridge 확장, JLCPCB 발주 패키지 |
| [hardware/pdb_estop_3/](hardware/pdb_estop_3/README.md) | `[Track 3-HW]` 6S `5-Branch` 회생 브레이크 클램프 안전 배전·듀얼 5V 보드 |
| [cad/envelopes/](cad/envelopes/README.md) ~ [cad/modules/](cad/modules/README.md) | `[Track 1B / 2 / 3 / 6-CAD]` 액추에이터, 다리·수직 지그, 몸통(`ModPort`), 상판 로봇팔 모듈 CAD |
| [firmware/actuator_esp32s3/](firmware/actuator_esp32s3/platformio.ini) | `[Track 1C]` ESP32-S3 SimpleFOC + MIT-CAN 펌웨어, `grade.ps1`, `GUIDE_1C0~1C7` |
| [software/leg_controller/](software/leg_controller/bench_cli.py) | `[Track 1C-6]` 단품 액추에이터 MIT-CAN 벤치 CLI 및 학습용 스타터 키트 |
| [software/ros2_ws/](software/ros2_ws/README.md) · [sim/mujoco/](sim/mujoco/README.md) | `[Track 2B ~ 6-SW]` **ROS 2 Jazzy (`ros2_control`)** 8개 표준 패키지 및 MuJoCo 3.x 디지털 트윈 |

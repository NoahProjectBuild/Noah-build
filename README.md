# Noah — Low-cost QDD Quadruped Starter Kit

MIT Mini Cheetah 아키텍처에서 영감을 받은 저가형 백드라이브 가능(QDD) 4족보행 로봇 프로토타입입니다. **3-DOF 다리 1개 + 수직 테스트 지그**로 액추에이터(4층 FOC PCB + ESP32-S3 SimpleFOC/MIT-CAN 펌웨어)를 먼저 검증한 뒤, 4족 보행 및 시뮬레이션으로 확장하도록 설계된 **단계별 자력 구현 스타터 저장소**입니다.

## 예상 완성도 (Concept Renders)

아래 이미지는 확정된 Phase 1A~5 설계 사양(`Ø54 mm` 4층 FOC PCB `Board1 v1.0`, `5010 360KV`, `6.0:1~7.5:1` 1단 유성감속기, `HTD-3M` 무릎 타이밍 벨트, `PA6-CF` / `TPU 95A`)을 기반으로 제작한 **목표 완성 예상도**입니다.

| 12-DOF QDD 4족 본체 (Phase 3~5 목표) | QDD 액추에이터 1호기 분해도 (Phase 1A/1B) |
| :---: | :---: |
| ![Noah 12-DOF QDD 4족보행 로봇 예상 완성도](docs/assets/noah_quadruped_concept.png) | ![Noah QDD 액추에이터 모듈 예상 분해도](docs/assets/noah_actuator_exploded.png) |
| `PA6-CF` 프레임·링크, 고관절 동축 QDD, `HTD-3M` 무릎 벨트, `TPU 95A` 발끝 | `Ø54 mm` FOC PCB → 자석/후면 커버 → `5010 360KV` → 1단 유성감속기 → `6808-2RS` 출력 플랜지 |

## 처음부터 시작하기 (Quick Start)

이 저장소는 완성된 답안 대신, **설계 가이드와 스켈레톤 코드, 자동 채점기**를 제공합니다. 아래 순서대로 진행하면 누구나 처음부터 QDD 액추에이터를 제작·구동할 수 있습니다.

### 1. 사양 · BOM 확인 (Phase 0)
* [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) — 전체 로드맵, 토크/전류 예산, 단계별 게이트
* [docs/BOM_PHASE1_LEG.md](docs/BOM_PHASE1_LEG.md) — 1단계(액추에이터 1호기 + 다리 1개) 기구·전장 부품 목록

### 2. Ø54 mm 4층 FOC 드라이버 PCB (Phase 1A)
* **직접 설계하기**: [GUIDE_1A1_POWER.md](hardware/easyeda/GUIDE_1A1_POWER.md) → `1A2` → `1A3` → `1A4` → [GUIDE_1A5_PCB_LAYOUT.md](hardware/easyeda/GUIDE_1A5_PCB_LAYOUT.md) 순서로 EasyEDA Pro에서 회로도·배치·4층 배선을 직접 수행합니다.
* **바로 발주하기**: 확정된 Gerber/BOM/CPL 패키지로 제작하려면 [hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md)와 [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md)를 참고하세요.
* **AI 연동(MCP / 커스텀 확장)**: Antigravity·Claude Code에 `easyeda-mcp-pro`를 연결하거나, MCP 없이 커스텀 `.eext` 확장(`Direct Bridge`)으로 EasyEDA Pro를 제어하려면 [docs/EASYEDA_AI_AUTOMATION.md](docs/EASYEDA_AI_AUTOMATION.md)를 참고하세요.

### 3. ESP32-S3 SimpleFOC + MIT-CAN 펌웨어 & PC 벤치 (Phase 1C)
하드웨어 래퍼(`drivers/`)와 테스트 하네스(`tests_host/test_core_suite.cpp`, `grade.ps1`)는 기본 제공되며, 핵심 로직(`include/core/*.h` 및 `software/leg_controller/*.py`)은 `TODO` 빈칸 상태로 초기화되어 있습니다.

1. 환경 확인 (`Stage 0` 핀맵 불변식 테스트 — `3/3 PASS` 확인):
   ```powershell
   .\firmware\actuator_esp32s3\grade.ps1 0
   ```
   *(Windows MSVC BuildTools `vcvars64.bat`가 필요합니다. ESP32-S3 전체 펌웨어 빌드는 `.\firmware\actuator_esp32s3\grade.ps1 pio`로 실행합니다.)*
2. [firmware/actuator_esp32s3/guides/README.md](firmware/actuator_esp32s3/guides/README.md)를 열고 **1C-1 ~ 1C-6** 가이드를 순서대로 따라 빈칸을 채운 뒤 단계별 채점 명령을 실행합니다:
   * `1C-1` 아날로그 센서(`VBUS`, `NTC`, 션트 전류): `.\firmware\actuator_esp32s3\grade.ps1 1`
   * `1C-2` SPI 프로토콜(`DRV8323RS`, `MT6701` CRC-6): `.\firmware\actuator_esp32s3\grade.ps1 2`
   * `1C-3` MIT-CAN 8바이트 코덱: `.\firmware\actuator_esp32s3\grade.ps1 3`
   * `1C-4` QDD 임피던스 제어 & 열 디레이팅: `.\firmware\actuator_esp32s3\grade.ps1 4`
   * `1C-5` 안전 상태머신(FSM) & 워치독: `.\firmware\actuator_esp32s3\grade.ps1 5`
   * `1C-6` PC 호스트 MIT-CAN 코덱 & 가상 QDD 벤치: `python -m pytest software/leg_controller/tests -v`

---

## 확정 하드웨어 기준

| 항목 | 사양 |
| :--- | :--- |
| 모터 | `5010 360KV` 팬케이크 아웃러너 BLDC (6S / 24V급) |
| 감속기 | 자체 설계 1단 유성감속기 (6.0:1 ~ 7.5:1, 3D 프린팅) |
| 액추에이터 드라이버 | `Ø54.0 mm` 4층 PCB (`Board1 v1.0`): `ESP32-S3-WROOM-1-N8` + `DRV8323RSRGZR` + `AON6262E ×6` + `5 mΩ 3W ×3` + `MT6701CT-ACD-R` + `SN65HVD230DR` |
| 메인 호스트 컨트롤러 | **Raspberry Pi 5** (Linux `socketcan` `1 Mbps` — Phase 1C~2는 PC + `CANable 2.0` 벤치 병행, Phase 3~5 온보드 통합) |
| PCB 제작 / 조립 | JLCPCB 4층 표준(`1.6 mm`, `JLC04161H-7628`) + SMT (단면 Top SMT 절약 옵션 지원) |
| 3D 프린터 | Bambu Lab H2D AMS Combo (`PA6-CF` / `PETG-CF` / `ASA`, 발끝 `TPU 95A`) |
| 툴체인 | EasyEDA Pro, Fusion 360, PlatformIO (`ESP32-S3`), Python (`pytest`), MuJoCo (예정) |

---

## 기여하기 & 로드맵 (Contributing & Roadmap)

누구나 이 저장소의 **설계·기구 CAD·펌웨어·시뮬레이션·툴링**을 함께 발전시킬 수 있습니다.

* **오픈 기여 트랙 확인**: [docs/ROADMAP.md](docs/ROADMAP.md)에서 Phase 1B 기구 CAD(`STEP`), Linux/macOS `grade.sh`, GitHub Actions CI, 영문 문서, MuJoCo 디지털 트윈 등 바로 참여 가능한 항목을 확인하세요.
* **기여 절차 및 검증 기준**: [CONTRIBUTING.md](CONTRIBUTING.md)와 [SECURITY.md](SECURITY.md)를 참고하세요.
* **브랜치 운영 원칙 (`Public-First`)**:
  * **`main`**: 누구나 처음부터 따라 만들 수 있는 공개 스타터 키트·가이드·스켈레톤·검증된 하드웨어 설계를 유지합니다. 새 단계(Phase/Stage)를 시작할 때는 공용 문서를 먼저 `main`에 푸시합니다.
  * **로컬 작업 브랜치(`my-progress` 등)**: 개인의 `1C` 빈칸 풀이, 개인 `learning_log`, 로컬 실험 작업은 별도 브랜치에서 진행하고 `main` 변경 사항을 주기적으로 머지(`git merge main`)합니다.

## 저장소 구조

| 경로 | 내용 |
| :--- | :--- |
| [AGENTS.md](AGENTS.md) | 프로젝트 전역 에이전트 가이드 (공동 개발 헌장, 브랜치 프로토콜, 불변 안전 규격) |
| [.agents/rules/co-development.md](.agents/rules/co-development.md) | 워크스페이스 상시 적용(`always_on`) 공동 개발 및 `main` 우선 동기화 규칙 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 오픈소스 기여 가이드, 영역별 체크리스트, PR 절차 |
| [SECURITY.md](SECURITY.md) | 고전압(`24V`)·모터 안전 수칙 및 결함 제보 절차 |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phase 0~5 마일스톤 현황 및 오픈 기여 트랙 |
| [docs/assets/](docs/assets/noah_quadruped_concept.png) | 12-DOF 4족 본체 및 QDD 액추에이터 예상 완성도 렌더 |
| [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md) | PR 체크리스트 및 이슈 템플릿(`.github/ISSUE_TEMPLATE/`) |
| [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) | 전체 로드맵, 토크 예산, 단계별 역할 분담 |
| [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md) | Stage 1A FOC 보드 확정 사양, 실물 핀맵, 전기 감사 이력 |
| [docs/FIRMWARE_1C_ACTUATOR.md](docs/FIRMWARE_1C_ACTUATOR.md) | Stage 1C ESP32-S3 펌웨어 아키텍처, MIT-CAN 프로토콜, 5단계 브링업 |
| [docs/BOM_PHASE1_LEG.md](docs/BOM_PHASE1_LEG.md) | 1단계(액추에이터 1호기 + 다리 1개) 기구·전장 BOM |
| [docs/learning_log/README.md](docs/learning_log/README.md) | 일일 성장 기록 템플릿 및 `Skill Debt` 운영 가이드 |
| [hardware/easyeda/PINMAP_DRAFT.md](hardware/easyeda/PINMAP_DRAFT.md) | `Option B` 부품 목록, `ESP32-S3` 확정 핀맵, `GUIDE_1A1~1A5` |
| [docs/EASYEDA_AI_AUTOMATION.md](docs/EASYEDA_AI_AUTOMATION.md) | EasyEDA Pro MCP(`easyeda-mcp-pro`) 연동 · 커스텀 `.eext` Direct Bridge 가이드 |
| [hardware/easyeda/direct-bridge/](hardware/easyeda/direct-bridge/README_DIRECT_BRIDGE.md) | MCP 독립형 EasyEDA Pro 확장(`noah-direct-control.eext`), 로컬 데몬 & CLI |
| [hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md) | JLCPCB Gerber·BOM·CPL·3D OBJ 제조 패키지 및 초기 전원 인가 가이드 |
| [firmware/actuator_esp32s3/](firmware/actuator_esp32s3/platformio.ini) | ESP32-S3 SimpleFOC + MIT-CAN 펌웨어, `grade.ps1`, `GUIDE_1C1~1C6` |
| [software/leg_controller/](software/leg_controller/bench_cli.py) | PC 측 MIT-CAN 컨트롤러 & 가상 QDD 액추에이터 벤치 CLI |
| `cad/fusion360/` | Fusion 360 액추에이터/다리 모델 (예정) |
| `sim/mujoco/` | MuJoCo 시뮬레이션 (예정) |

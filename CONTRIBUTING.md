# Contributing to Noah (`기여 가이드`)

**Noah**는 저가형 백드라이브 가능(QDD) 4족보행 로봇과 상판 확장 모듈(로봇팔 등)을 여러 사람이 선행 단계 완료를 기다리지 않고 **동시에 병렬 개발**할 수 있도록 구조화한 오픈소스 하드웨어·펌웨어·ROS 2 프로젝트입니다.

> AI 코딩 에이전트(Antigravity, Claude Code, Codex, Cursor 등)로 작업할 때는 반드시 [AGENTS.md](AGENTS.md)와 [contracts/README.md](contracts/README.md)를 먼저 확인하고 안전·핀맵·스타터 키트 불변식을 준수하세요.

---

## 1. 병렬 트랙 격리 원칙 및 `contracts/` 경계 계약

타 기여자와의 Git 충돌 및 조립 간섭을 막기 위해 **1개 작업 트랙은 1개 전용 디렉터리만 수정**하며, 모듈 간 결합부는 [contracts/](contracts/README.md)를 단일 기준선으로 삼습니다.

| 트랙 | 단독 소유 경로 | 참조 경계 계약 (`contracts/`) |
| :--- | :--- | :--- |
| **Track 1A / 3-HW** | `hardware/easyeda/`, `hardware/jlcpcb/`, `hardware/pdb_estop_3/` | [icd_electrical_can.md](contracts/icd_electrical_can.md) |
| **Track 1B** | `cad/phase1b_actuator/` | [icd_mechanical.md](contracts/icd_mechanical.md) (`§1 ICD-ACT-1B`) |
| **Track 2-CAD** | `cad/phase2_leg_jig/` | [icd_mechanical.md](contracts/icd_mechanical.md) (`§1~2`) |
| **Track 3-CAD** | `cad/phase3_chassis/` | [icd_mechanical.md](contracts/icd_mechanical.md) (`§2~3`) |
| **Track 6-CAD** | `cad/modules/` (`arm_5dof`, `adapter_so101` 등) | [icd_mechanical.md](contracts/icd_mechanical.md) (`§3 ICD-MODPORT`) |
| **Track 1C** | `firmware/actuator_esp32s3/`, `software/leg_controller/` | [icd_electrical_can.md](contracts/icd_electrical_can.md) (`§4`) |
| **Track 2B/3C-SW** | `software/ros2_ws/src/noah_hardware/`, `noah_state_estimator/` | [icd_ros2_interfaces.md](contracts/icd_ros2_interfaces.md) |
| **Track 2C** | `software/ros2_ws/src/noah_leg_controllers/` | [icd_ros2_interfaces.md](contracts/icd_ros2_interfaces.md) |
| **Track 4** | `software/ros2_ws/src/noah_description/`, `noah_mujoco_sim/`, `noah_locomotion/`, `sim/mujoco/` | [system_params.yaml](contracts/system_params.yaml), [icd_ros2_interfaces.md](contracts/icd_ros2_interfaces.md) |
| **Track 5** | `software/ros2_ws/src/noah_perception_nav/` | [icd_ros2_interfaces.md](contracts/icd_ros2_interfaces.md) (`§3`) |
| **Track 6-SW** | `software/ros2_ws/src/noah_manipulation/` | [icd_ros2_interfaces.md](contracts/icd_ros2_interfaces.md), [icd_electrical_can.md](contracts/icd_electrical_can.md) |

* **경계 변경 (`[ICD]` PR)**: 볼트원(`PCD Ø76 / Ø32 mm`), `ModPort` 격자(`40×40 mm M4`), CAN ID, `ros2_control` 인터페이스 이름을 변경해야 할 경우 제목에 `[ICD]`를 붙인 별도 PR로 먼저 합의합니다.

---

## 2. 브랜치 구조 및 스타터 키트 보호 정책

`main` 브랜치는 누구나 처음부터 따라 만들 수 있는 공개 스타터 키트와 검증된 모듈을 유지합니다.

| 구분 | 포함 대상 (`main` PR 가능) | 제외 대상 (개인 로컬 브랜치 유지) |
| :--- | :--- | :--- |
| **펌웨어 / SW** | 드라이버(`drivers/`), `stage0~5` 브링업, `1C-0` 공용 패치, 테스트 하네스, `software/ros2_ws/` 패키지 | `firmware/actuator_esp32s3/include/core/*.h` 및 `software/leg_controller/*.py`의 **`TODO` / `___` 빈칸을 채운 개인 풀이 답안** |
| **하드웨어 / CAD** | 회로도/PCB(DRC 0건 + Gerber/BOM/CPL), `pdb_estop_3`, Fusion 360/FreeCAD 원본 + **`STEP` 파일**, 공차 쿠폰 | 개인 임시 백업(`backup_*.json`, `last_*.json`), 특정 보드 전용 일회성 실험 스크립트 |
| **문서 / CI** | 가이드(`GUIDE_*`), `contracts/`, [ROADMAP.md](docs/ROADMAP.md), 다국어 번역, GitHub Actions CI, `grade.sh` | 개인 일일 회고 로그(`docs/learning_log/2026-*.md`, `MISTAKE_NOTE.md`, `state.json`) |

* **팀 실물 로봇 공동 제작 (권장 — Org Fork / Template)**:
  1. 팀 **GitHub Organization**에서 이 저장소를 **Fork** (공개 협업)하거나 상단 **`Use this template`** 버튼으로 별도 제작 레포(예: `<org>/Noah-build`, 비공개 가능)를 생성합니다.
  2. 로컬에서 `origin`은 팀 제작 레포, `upstream`은 `https://github.com/srain0626/Noah.git`으로 연결해 두고, 가이드·드라이버 최신 기준선은 `git fetch upstream` → `git merge upstream/main`으로 반영합니다.
  3. **전 Phase(`Phase 0 ~ Phase 6+`) 공통**: 실물 제작 중 발견한 공용 버그 수정·기구 `STEP`·하드웨어/ROS 2/MuJoCo 개선·새로 작성하거나 보완한 가이드는 팀 완성 답안을 제외하고 **`upstream/main`에 PR을 올려 반드시 메인 프로젝트에 기여**합니다.
* **개인 단독 학습**: 저장소를 포크하거나 로컬 작업 브랜치(`git checkout -b my-progress`)에서 `1C-1 ~ 1C-6` 빈칸을 채워 진행하세요.
* **새 단계 시작 & 공용 기여**: 새 Phase/Stage 공용 산출물이나 PR은 항상 메인 레포 `main` 기준으로 작성합니다.

> [!IMPORTANT]
> **필수 기여 원칙 (Upstream Guide PR Mandate — 전 Phase 적용)**: `Phase 1C`에 한정하지 않고 **모든 Phase(`Phase 0 ~ Phase 6+`, 회로·기구 CAD·펌웨어·ROS 2·MuJoCo·비전·로봇팔 전 영역)**에서 이 저장소(`srain0626/Noah`)를 포크·템플릿·기반 프로젝트로 활용해 제작하면서 새로 생성·보완·수정한 모든 가이드, 트러블슈팅, 공용 설계/ICD/드라이버/CAD(`STEP`)/시뮬 개선 사항은 **반드시 메인 레포(`srain0626/Noah` `main`)에 PR을 올려 전체 가이드 프로젝트에 기여**해야 합니다. (전 Phase 학습용 `TODO`/`___` 빈칸 풀이 답안과 개체별 캘리브레이션·개인 로그는 제외.)

---

## 3. 영역별 필수 검증 명령

### A. 펌웨어 (`firmware/actuator_esp32s3/`)
* `include/board_pins.h`의 실물 핀맵(`ENC_CS=21`, `STAT_LED=14`, `ADC1=1,2,4,5,6`)과 `DRV8323RS` `VREF_DIV=1` 설정을 유지하세요.
  ```powershell
  .\firmware\actuator_esp32s3\grade.ps1 0
  .\firmware\actuator_esp32s3\grade.ps1 all
  .\firmware\actuator_esp32s3\grade.ps1 pio
  ```

### B. 단품 벤치 CLI (`software/leg_controller/`) 및 ROS 2 (`software/ros2_ws/`)
* `software/leg_controller/` 검증:
  ```powershell
  python -m pytest software/leg_controller/tests -v
  python software/leg_controller/bench_cli.py --interface virtual --mode sine --duration 1.0
  ```
* `software/ros2_ws/` 패키지는 `software/leg_controller/virtual_actuator.py`에 런타임 의존하지 않고 `noah_hardware/test/` 내장 `vcan` 데몬 또는 `noah_mujoco_sim`을 통해 `colcon build && colcon test`를 통과해야 합니다.

### C. 하드웨어 / PCB (`hardware/`) 및 기구 CAD (`cad/`)
* PCB 변경 시 라이브 DRC `0건` 및 Gerber/BOM/CPL 갱신을 포함하고, `pdb_estop_3`는 E-Stop 작동 시 `> 28.5 V` 회생 클램프 동작(`VBUS < 30.5 V`)을 검증해야 합니다.
* CAD 제출 시 [contracts/icd_mechanical.md](contracts/icd_mechanical.md)의 체결 볼트원·킵아웃 무간섭 여부, 출력 소재(`PA6-CF` 등), 실측 질량을 PR 본문에 명시하고 **`STEP` 파일**을 함께 포함해 주세요.

---

## 4. Pull Request 절차 및 안전 고지

1. `main`에서 트랙별 브랜치를 생성합니다 (예: `cad/1b-herringbone-gear`, `feat/ros2-noah-hardware`, `hw/pdb-brake-chopper`).
2. Conventional Commits(`feat:`, `fix:`, `docs:`, `cad:`, `hw:`, `ci:`, `test:`) 형식으로 커밋하고 `.github/PULL_REQUEST_TEMPLATE.md` 체크리스트를 작성해 제출합니다.
3. 고전압(`24V`)·회생제동·모터 폭주 관련 안전 결함은 [SECURITY.md](SECURITY.md) 절차에 따라 제보해 주세요.

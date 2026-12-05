# Contributing to Noah (`기여 가이드`)

**Noah**는 저가형 백드라이브 가능(QDD) 4족보행 로봇을 처음부터 끝까지 직접 설계·제작·검증할 수 있도록 만든 오픈소스 하드웨어·펌웨어·제어 프로젝트입니다. 버그 수정, 기구 CAD(`STEP`), 하드웨어 리비전, 크로스플랫폼 툴링, 시뮬레이션, 문서·번역 등 모든 형태의 기여를 환영합니다.

> AI 코딩 에이전트(Antigravity, Claude Code, Codex, Cursor 등)를 사용해 작업할 때는 반드시 저장소 루트의 [AGENTS.md](AGENTS.md)를 먼저 읽고 안전·핀맵·스타터 키트 불변식을 준수하세요.

---

## 1. 브랜치 구조 및 스타터 키트 정책

`main` 브랜치는 **누구나 처음부터 따라 만들 수 있는 공개 스타터 키트**를 유지합니다.

| 구분 | 포함 대상 (`main` PR 가능) | 제외 대상 (개인 로컬 브랜치 유지) |
| :--- | :--- | :--- |
| **펌웨어 / SW** | 하드웨어 드라이버(`drivers/`), `stage0~5` 브링업, 테스트 하네스(`tests_host/`, `tests/`), 버그 수정, 새 Phase 스켈레톤 | `firmware/actuator_esp32s3/include/core/*.h` 및 `software/leg_controller/*.py`의 **`TODO` / `___` 학습용 빈칸을 채운 개인 풀이 답안** |
| **하드웨어 / CAD** | 회로도/PCB 개선(DRC 0건 + Gerber/BOM/CPL), 재사용 가능한 Direct Bridge 코어(`hardware/easyeda/direct-bridge/`), Fusion 360/FreeCAD `STEP` 모델, 출력 공차 쿠폰, 실측 데이터 | 개인 임시 백업(`backup_*.json`, `last_*.json`)·특정 보드 전용 일회성 라우팅 스크립트 |
| **문서 / CI** | 가이드(`GUIDE_*`), [ROADMAP.md](docs/ROADMAP.md), 영문/다국어 번역, GitHub Actions CI, `grade.sh` | 개인 일일 회고 로그(`docs/learning_log/2026-*.md`, `state.json`) |

* **개인 학습 진행**: 저장소를 포크하거나 로컬 브랜치(`git checkout -b my-progress`)에서 `1C-1 ~ 1C-6` 빈칸을 채워 진행하세요.
* **새 단계 시작 & 공용 기여**: 새 Phase/Stage 공용 산출물이나 PR은 항상 `main` 기준으로 작성합니다.

---

## 2. 기여 영역별 체크리스트 & 검증 명령

### A. 펌웨어 (`firmware/actuator_esp32s3/`)
* `include/board_pins.h`의 실물 핀맵(`ENC_CS=21`, `STAT_LED=14`, `ADC1=1,2,4,5,6`)과 `DRV8323RS` `VREF_DIV=1` 설정을 깨뜨리지 마세요.
* **필수 검증** (Windows PowerShell):
  ```powershell
  # Stage 0 핀맵 불변식 테스트 (3/3 PASS)
  .\firmware\actuator_esp32s3\grade.ps1 0

  # 전체 호스트 C++17 테스트 (스타터 키트 상태 또는 변경한 타깃 검증)
  .\firmware\actuator_esp32s3\grade.ps1 all

  # ESP32-S3 PlatformIO 크로스 컴파일
  .\firmware\actuator_esp32s3\grade.ps1 pio
  ```

### B. 호스트 제어 · CAN · 시뮬레이션 (`software/`, `sim/`)
* MIT Mini Cheetah 8-Byte CAN 프로토콜(`0x000+id` / `0x100+id`, `0xFC/0xFD/0xFE/0xFB`, Byte 6~7 VBUS/NTC 헬스 텔레메트리) 호환성을 유지하세요.
* **필수 검증**:
  ```powershell
  python -m pytest software/leg_controller/tests -v
  python software/leg_controller/bench_cli.py --interface virtual --mode sine --duration 1.0
  ```

### C. 하드웨어 / PCB (`hardware/`)
* 기준 사양: [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md)
* EasyEDA Pro AI 연동 및 커스텀 확장 도구: [docs/EASYEDA_AI_AUTOMATION.md](docs/EASYEDA_AI_AUTOMATION.md), [hardware/easyeda/direct-bridge/](hardware/easyeda/direct-bridge/README_DIRECT_BRIDGE.md)
* PCB 수정 PR 시 **라이브 DRC 에러 0건**, 4층 무추가금 비아 규격(`≥ 0.30 / 0.45 mm` 또는 풋프린트 내장 비아 사유 명시), `U3` 안테나 킵아웃, `U4 (0,0)` 홀센서 킵아웃 준수를 명시하고, 변경된 Gerber/BOM/CPL을 함께 갱신해 주세요.

### D. 기구 CAD & 3D 프린팅 (`cad/fusion360/`)
* 기준 사양: [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) (`5010 360KV`, `Ø54 mm` PCB, M3 마운팅 홀 `(±16.263, ±16.263) mm`, `Ø6×2.5 mm` 직경착자 자석).
* **호환성 우선**: 원본 CAD 파일(`.f3d`, `.FCStd` 등)과 함께 누구나 열어볼 수 있는 **`STEP` 파일**을 반드시 포함하고, 사용한 필라멘트·출력 공차·실측 치수를 PR 본문에 적어 주세요.

### E. 문서 · 가이드 · 번역 (`docs/`, `guides/`)
* 모든 내부 링크는 상대 경로로 작성하고, 깨진 링크가 없는지 확인한 뒤 제출하세요.
* 실물 하드웨어 스펙·핀 번호·명령어는 실제 코드(`board_pins.h`, `actuator_config.h`, `grade.ps1`)와 일치해야 합니다.

---

## 3. Pull Request 진행 절차

1. **이슈 확인 또는 생성**: 큰 변경이나 새 Phase 작업은 먼저 [Issues](../../issues)에서 중복 여부와 설계 방향을 논의하세요.
2. **브랜치 생성**: `main`에서 목적에 맞는 브랜치를 땁니다.
   * 예: `feat/1b-planetary-cad`, `fix/can-socketcan-linux`, `docs/english-readme`, `ci/host-tests`
3. **커밋 메시지 (Conventional Commits 권장)**:
   * `feat:`, `fix:`, `docs:`, `cad:`, `hw:`, `ci:`, `test:`, `chore:`
4. **PR 제출**: `.github/PULL_REQUEST_TEMPLATE.md` 양식에 맞춰 **변경 요약, 검증 결과(테스트 로그/DRC/사진), AI 도구 사용 여부**를 작성해 주세요.

---

## 4. 물리/전기 안전 고지

하드웨어·고전압(`24V`)·모터 안전 관련 취약점이나 치명적 결함 발견 시 [SECURITY.md](SECURITY.md)의 절차를 따라 보고해 주세요.

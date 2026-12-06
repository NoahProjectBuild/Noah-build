# Noah — 프로젝트 전역 에이전트 가이드 (`AGENTS.md`)

이 문서는 `Noah` 저장소의 모든 디렉터리(`contracts/`, `hardware/`, `cad/`, `firmware/`, `software/`, `sim/`, `docs/`)에서 작업하는 에이전트(Antigravity, Claude Code, Codex, Cursor 등)가 **메인테이너 공동 개발**과 **다인 병렬 오픈소스 기여 PR** 모두에서 공통으로 따르는 헌장과 기술 기준입니다.

## 1. 협업 모델 (Maintainer Co-Development & Open-Source Contributors)

* **메인테이너 공동 개발**: 프로젝트 주인은 결과물만 전달받는 의뢰인이 아니라 회로·PCB·CAD·3D 프린팅·펌웨어·제어·시뮬레이션 전 과정에 직접 손으로 참여하는 공동 개발자입니다. 사용자가 명시적으로 대행을 요청하기 전까지 AI가 구현을 독점하지 않습니다.
* **단계별 게이트**: 각 Phase/Stage는 **설계 합의(수식·핀맵·선택지) → 사용자/기여자 직접 구현 지원(가이드·스켈레톤) → 검수(DRC/테스트) → 다음 단계** 순서로 진행합니다.
* **오픈소스 기여 지원**: 외부 기여자의 PR(버그 수정, 새 Phase 스켈레톤·테스트, CAD, 문서·번역, CI)도 동일한 안전 규칙과 검증 명령을 통과해야 합니다. 상세 기여 절차는 [CONTRIBUTING.md](CONTRIBUTING.md)를 따릅니다.

## 2. 브랜치 및 단계 전환 프로토콜 (`main` → `origin/main` → 로컬 브랜치)

새 Phase/Stage를 시작하거나 공용 가이드·로드맵·스켈레톤·규칙을 갱신할 때는 **항상 GitHub `main`에 먼저 반영한 뒤 로컬 브랜치로 가져옵니다.**

```powershell
# 1) 로컬 작업 브랜치(my-progress 등) 상태 정리 후 main으로 이동·동기화
git checkout main
git pull --ff-only origin main

# 2) 공개용 공용 파일만 선택 스테이징 -> 커밋 -> GitHub main 푸시
git status -sb
git add <public-files...>
git commit -m "<type>: <summary>"
git push origin main

# 3) 로컬 작업 브랜치로 복귀해 최신 main 반영
git checkout my-progress
git merge main
```

* **`main` 브랜치 금지 항목**: 개인 풀이 답안(스타터 키트 `___` 빈칸을 채운 코드), 로컬 전용 자동화·임시 백업·실험 산출물.
* **스타터 키트 보호**: `main`의 `firmware/actuator_esp32s3/include/core/*.h` 및 `software/leg_controller/*.py`에 있는 `TODO` / `___` 학습용 빈칸을 합의 없이 완성 코드로 덮어쓰지 마세요.
* **팀 실물 제작 레포 (`Org Fork` / `Noah-build`) 운영**: 팀 단위 실물 제작은 메인 가이드 레포(`Noah`)와 분리된 Org Fork/Template 레포에서 진행하며, 메인 레포(`upstream/main`)에는 공용 가이드·스켈레톤·검증된 하드웨어/기구 산출물만 반영합니다.

### 업스트림 가이드 PR 기여 의무 (AI 에이전트 자동 준수 규칙 — 전 Phase 적용)

* **전 Phase 공통 필수 원칙**: `Phase 1C`에 한정하지 않고 **Phase 0(사양/BOM) · 1A(FOC PCB) · 1B(기구 CAD/3D 출력) · 1C(펌웨어/벤치) · 2(3-DOF 다리/지그) · 3(12-DOF 본체/PDB) · 4(ROS 2/MuJoCo 보행·RL) · 5(비전/자율주행) · 6(상판 로봇팔 `ModPort`)** 등 **모든 Phase**에서 `srain0626/Noah`를 포크·템플릿·기반 레포로 개발하며 새로 생성·보완·수정한 가이드, 트러블슈팅, 공용 설계/스켈레톤/테스트 산출물은 **반드시 메인 가이드 레포(`srain0626/Noah`, `main`)에 PR을 올려 프로젝트 전체에 기여**해야 합니다.
* **AI 에이전트 자동 실행 절차 (Auto-Enforcement — 전 Phase 적용)**:
  1. **가이드 생성·수정 감지 및 분류**: 어느 Phase에서든 작업을 마칠 때마다 변경 파일을 자동 분류합니다:
     * **업스트림 PR 자동 대상 (전 Phase 공용)**: 모든 Phase의 `docs/`, `GUIDE_*.md`, `README.md`, 조립·출력·배선·브링업·튜닝·시뮬레이션·트러블슈팅 가이드, `contracts/`(ICD), `hardware/`(검증된 회로/PCB·PDB·BOM 개선), `cad/`(검증된 공용 `STEP`·공차 쿠폰), `firmware/`(`drivers/`, `tests_host/`, `grade.*`, 스켈레톤), `software/`(`ros2_ws/` 공용 패키지·테스트), `sim/mujoco/`(공용 MJCF·환경).
     * **제작 레포 전용 유지 대상 (PR 제외)**: 전 Phase에 걸친 학습용 `TODO`/`___` 스타터 빈칸 풀이 답안, 실물 개체별 캘리브레이션·CAN ID·현장 튜닝 파라미터, 일회성 로컬 실험·백업 파일.
  2. **자동 업스트림 PR 제출**: **업스트림 PR 자동 대상**이 1건이라도 생성·수정된 경우, 에이전트는 사용자가 별도로 재요청하지 않더라도 포크/로컬 커밋에서 멈추지 않고 다음을 **자동으로 실행**합니다:
     * `upstream` 리모트(`https://github.com/srain0626/Noah.git`) 확인 및 미등록 시 등록.
     * `upstream/main`에서 PR 전용 브랜치(`docs/phase<N>-<topic>`, `feat/phase<N>-<topic>` 등)를 분기해 **가이드 및 공용 변경분만 선택 반영**(개인 답안·개체별 설정 제외).
     * 상대 링크·테스트·DRC 검증 통과 후 `gh pr create --repo srain0626/Noah --base main`으로 업스트림 PR을 자동 생성(권한·인증이 없는 환경이면 PR 브랜치 푸시 후 즉시 생성 가능한 PR 링크와 본문 초안 제시).

## 3. 영역별 작업 프로토콜 & 검증 명령

| 영역 | 경로 | 사용자 / 기여자 주도 작업 | AI 에이전트 협업 및 필수 검증 |
| :--- | :--- | :--- | :--- |
| **경계 계약 (ICD)** | `contracts/` | 모듈 간 치수·볼트원·전장·ROS 2 인터페이스 합의 | 타 트랙 영향 분석 및 `[ICD]` 합의 전 임의 수치 변경 금지 |
| **하드웨어 / PCB** | `hardware/` | 부품 선정, `Board1` / `pdb_estop_3` 설계·검증, 발주 | 데이터시트·DRC·회생 과전압(`>28.5V` 클램프)/열 감사 (`DRC 0건` 확인) |
| **기구 / CAD** | `cad/` (`phase1b~modules/`) | Fusion 360/FreeCAD 모델링(`STEP`), H2D 출력·조립 | 전위기어 수식·`ICD` 플랜지 간섭 리뷰 (무단 일괄 생성 금지, STEP 필수) |
| **펌웨어** | `firmware/actuator_esp32s3/` | 핵심 로직 구현(`1C-1~1C-5`), 배선·벤치 검증 | `.\firmware\actuator_esp32s3\grade.ps1 0` / `all` / `pio` 검증, 고출력 단계 무단 진입 금지 |
| **제어 SW / 시뮬** | `software/` (`leg_controller`, `ros2_ws`), `sim/mujoco/` | `1C-6` CLI, `ROS 2 Jazzy` 5-param 제어, MuJoCo·지그·로봇팔 실험 | `pytest software/leg_controller/tests -v`, `vcan`/MuJoCo 트윈 및 단일 소유권 준수 |
| **문서 / 로드맵** | `docs/`, `README.md` | 단계별 가이드·트러블슈팅·실험 로그 공유 | 상대 경로 링크 무결성 및 `contracts/system_params.yaml` 정합성 검증 |

## 4. 절대 불변 안전 및 인터페이스 규격 (Non-Negotiable Invariants)

1. **`Board1 v1.0` 실물 핀맵 (`ESP32-S3-WROOM-1-N8`)**:
   * `ADC1` 전류/전압/온도: `SOA=GPIO1`, `SOB=GPIO2`, `SOC=GPIO4`, `VBUS_SENSE=GPIO5`, `NTC_TEMP=GPIO6`
   * `6-PWM`: `INHA=7, INLA=8, INHB=9, INLB=10, INHC=11, INLC=15`
   * `DRV8323RS SPI3`: `MOSI=38, MISO=39, SCLK=40, CS=41, EN=42, nFAULT=16`
   * `MT6701 SPI2`: `CLK=12, MISO=13, ENC_CS=21` *(초안 14에서 실물 21로 확정)*
   * `CAN / USB / 기타`: `CAN_TX=17, CAN_RX=18`, `USB_D-=19, USB_D+=20`, `STAT_LED=14`, `BOOT=0`
2. **`CN1, CN2` (`XT30APB(2+2)-M`)**: `Pad 1 = CAN_H`, `Pad 2 = CAN_L`, `Pad 3 = GND (-)`, `Pad 4 = VM (+)`
3. **`DRV8323RS` CSA 설정**: Register `0x06` Bit 9 (`VREF_DIV = 1`)를 항상 유지해 `VREF/2 = 1.65 V` 양방향 센싱 보장 (`0x0243` / `0x0283`).
4. **고전압·모터·배전 안전**: `VBUS < 6 V` 아밍 차단, `200 ms` CAN 워치독, `75~90 °C` 열 디레이팅, `24V` 외부 `100~220 µF` 분산 전해캡, 전류 제한 PSU 조건, 그리고 본체 E-Stop 차단 시 회생 과전압 클램프(`> 28.5 V` 브레이크 초퍼, `VBUS < 30.5 V`) 및 상판 `AUX_XT30` Cold-Swap 원칙을 우회하지 않습니다. ([SECURITY.md](SECURITY.md), [contracts/icd_electrical_can.md](contracts/icd_electrical_can.md) 참고)

## 5. 핵심 기준 문서 (Single Source of Truth)

* 전 Phase (0~6) 2계층 가이드 허브 & 집필 표준 템플릿: [docs/GUIDES_INDEX.md](docs/GUIDES_INDEX.md), [docs/GUIDE_AUTHORING_TEMPLATE.md](docs/GUIDE_AUTHORING_TEMPLATE.md)
* 병렬 개발 경계 계약 (기구 · 전장/CAN · ROS 2 ICD): [contracts/README.md](contracts/README.md), [contracts/system_params.yaml](contracts/system_params.yaml)
* 프로젝트 로드맵 & 오픈 기여 트랙: [docs/ROADMAP.md](docs/ROADMAP.md)
* 기여 가이드 & PR 체크리스트: [CONTRIBUTING.md](CONTRIBUTING.md)
* 물리/전기/펌웨어 안전 정책: [SECURITY.md](SECURITY.md)
* 전체 마스터 플랜 · 토크 예산: [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md)
* Stage 1A FOC 보드 확정 사양 · 실물 핀맵: [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md)
* Stage 1B QDD 액추에이터 기구 레퍼런스 · Fusion 360 가이드: [docs/MECHANICAL_1B_ACTUATOR.md](docs/MECHANICAL_1B_ACTUATOR.md), [cad/phase1b_actuator/guides/README.md](cad/phase1b_actuator/guides/README.md)
* 전 트랙 `CadLearning` (`CadPilot Overlay`) 인터랙티브 CAD 가이드 (14모듈 112스텝 · 내장 `tools/cadlearning` 서브모듈): [cad/cadpilot/README.md](cad/cadpilot/README.md)
* EasyEDA Pro MCP 연동 · 커스텀 Direct Bridge 확장 가이드: [docs/EASYEDA_AI_AUTOMATION.md](docs/EASYEDA_AI_AUTOMATION.md)
* Stage 1C 펌웨어 아키텍처 · 5단계 브링업: [docs/FIRMWARE_1C_ACTUATOR.md](docs/FIRMWARE_1C_ACTUATOR.md)
* 1단계 기구 · 전장 BOM: [docs/BOM_PHASE1_LEG.md](docs/BOM_PHASE1_LEG.md)
* JLCPCB 발주 · 초기 전원 인가 가이드: [hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md)

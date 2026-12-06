# 레고 설명서 0: 사양 검증 · 경계 계약(ICD) · 개발환경 & 2-레포 세팅

목표: **Phase 1A~6 전 트랙**에 바로 착수하기 전에 2-레포(`Noah` 가이드 레포 ↔ 팀 제작 레포/로컬 브랜치) Git 규칙, `contracts/` 경계 계약, 그리고 크로스플랫폼 개발환경·BOM을 한 번에 점검합니다.

> 상위 레퍼런스: [../MASTER_PLAN.md](../MASTER_PLAN.md) · [../ROADMAP.md](../ROADMAP.md) · [../BOM_PHASE1_LEG.md](../BOM_PHASE1_LEG.md) · 통합 허브: [../GUIDES_INDEX.md](../GUIDES_INDEX.md)

---

## 1. 매 단계 진행 루틴

1. **0단계 (사전 확인)**: [../../AGENTS.md](../../AGENTS.md) 및 [../../CONTRIBUTING.md](../../CONTRIBUTING.md)에서 공동 개발 규칙과 스타터 키트 보호 범위를 확인합니다.
2. **1단계 (경계 계약 숙지)**: [../../contracts/system_params.yaml](../../contracts/system_params.yaml) (`v2.4.0`) 수치와 기구·전장·ROS 2 ICD를 대조합니다.
3. **2단계 (환경·저장소 세팅)**: OS별 빌드/시뮬 툴체인과 `origin` / `upstream` 리모트 구조를 구성합니다.
4. **3단계 (자가 검증)**: `grade.ps1 0`, `pytest`, 상대 링크 무결성 스크립트가 오류 0건으로 통과하는지 확인합니다.

---

## 2. 단계별 목차 & 익히는 내용

| 단계 | 가이드 | 대상 파일 / 산출물 | 이번 단계에서 익히는 핵심 내용 | 자가 검증 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **0A** | [GUIDE_0A_REPO_WORKFLOW.md](GUIDE_0A_REPO_WORKFLOW.md) | [../../AGENTS.md](../../AGENTS.md) · [../../CONTRIBUTING.md](../../CONTRIBUTING.md) | Template / Org Fork 2-레포 운영, `Public-First` 브랜치 전환, **전 Phase 업스트림 가이드 PR 기여 규칙** | `upstream` 등록 확인 및 `main` 스타터 키트 빈칸 무수정 검증 |
| **0B** | [GUIDE_0B_ICD_CONTRACTS.md](GUIDE_0B_ICD_CONTRACTS.md) | [../../contracts/README.md](../../contracts/README.md) · [../../contracts/system_params.yaml](../../contracts/system_params.yaml) | 체급(`≤ 5.75 kg`)·질량 예산, `ICD-ACT-1B`(`Ø85×50`, `PCD Ø76/Ø32`), `XT30(2+2)` 핀배열, `REP-103` 및 5-파라미터 `ros2_control` 계약 | 4개 트랙 ICD 간 볼트원·CAN ID·TF 좌표 충돌 `0건` 검산 |
| **0C** | [GUIDE_0C_DEV_ENV_AND_BOM.md](GUIDE_0C_DEV_ENV_AND_BOM.md) | [../BOM_PHASE1_LEG.md](../BOM_PHASE1_LEG.md) · [../../firmware/actuator_esp32s3/platformio.ini](../../firmware/actuator_esp32s3/platformio.ini) | PlatformIO · Python `pytest` · EasyEDA Pro Direct Bridge · ROS 2 Jazzy + MuJoCo 3.x 설치 및 Phase 1/2 부품 발주 점검 | `.\firmware\actuator_esp32s3\grade.ps1 0` (`3/3 PASS`) 및 `pytest` 실행 확인 |

---

## 3. 절대 불변 안전 및 품질 기준

* `firmware/actuator_esp32s3/include/core/*.h` 및 `software/leg_controller/*.py`의 학습용 `TODO`/`___` 빈칸 풀이는 `main` PR에 절대 포함하지 않습니다.
* 경계 치수(`PCD Ø76/Ø32 mm`, `ModPort 40×40 M4`, CAN ID, 관절 부호) 수정이 필요하면 반드시 `[ICD]` PR로 먼저 합의합니다.

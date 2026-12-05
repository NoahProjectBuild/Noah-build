# Noah — 프로젝트 전역 에이전트 가이드 (`AGENTS.md`)

이 문서는 `Noah` 저장소의 모든 디렉터리(`hardware/`, `cad/`, `firmware/`, `software/`, `sim/`, `docs/`)에서 작업하는 에이전트가 공통으로 따르는 **공동 개발(Co-Development) 헌장**과 기술 기준입니다.

## 1. 공동 개발 협업 모델

* **개발 주체**: 사용자(주도적 공동 개발자) + Antigravity(설계 파트너, 데이터시트/DRC/안전 검수, 스켈레톤 및 명시적 위임 작업 수행).
* **단계별 게이트**: 각 Phase/Stage의 구현을 혼자 완결 짓지 않고, 설계 근거와 선택지를 합의한 뒤 사용자 직접 작업 → 검수 → 다음 단계 순으로 진행합니다.
* **안전 우선**: 고전압(`24V`)·모터 구동·물리 하드웨어·PCB 제조 파일 변경 전에는 반드시 전류 제한, 클리어런스, 데이터시트 정격, 사용자 실측값을 먼저 확인합니다.

## 2. 영역별 작업 프로토콜

| 영역 | 경로 | 사용자 주도 작업 | 에이전트 협업 방식 |
| :--- | :--- | :--- | :--- |
| **하드웨어 / PCB** | `hardware/` | 부품 선택, 배치/배선, 실장 검증, JLCPCB 발주 | 데이터시트·DRC·전원/열 감사, 요청 시 Direct Bridge 수술적 보완 |
| **기구 / CAD** | `cad/fusion360/` | Fusion 360 직접 모델링, 5010 모터 실측, H2D 출력·조립 | `fusion-cad-guide` 기반 단계별 레시피·기어 수식·화면 캡처 간섭 리뷰 (무단 일괄 생성 금지) |
| **펌웨어** | `firmware/actuator_esp32s3/` | 배선, 센서/오픈루프/FOC/CAN 단계별 벤치 검증·튜닝 | [HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md) 핀맵 기준 모듈형 스켈레톤·단계별 테스트 제공 (사용자 확인 없이 고출력 단계 진행 금지) |
| **제어 SW / 시뮬** | `software/`, `sim/mujoco/` | PC 제어 테스트, 보행/지그 실험, 파라미터 튜닝 | IK/임피던스 제어 인터페이스·MuJoCo 트윈 구성 및 리뷰 |

## 3. 핵심 기준 문서 (Single Source of Truth)

* 전체 로드맵 · 토크 예산 · 역할 분담: [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md)
* Stage 1A FOC 보드 확정 사양 · 실물 핀맵: [docs/HARDWARE_1A_ACTUATOR_PCB.md](docs/HARDWARE_1A_ACTUATOR_PCB.md)
* 1단계 기구 · 전장 BOM: [docs/BOM_PHASE1_LEG.md](docs/BOM_PHASE1_LEG.md)
* JLCPCB 발주 · 초기 전원 인가 가이드: [hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md](hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md)
* 일일 성장 기록 · `Skill Debt` 백로그: [docs/learning_log/README.md](docs/learning_log/README.md)

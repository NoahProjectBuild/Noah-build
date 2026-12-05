# Noah 프로젝트 로드맵 & 오픈 기여 트랙 (`ROADMAP`)

이 문서는 **Noah** 프로젝트의 전체 개발 단계(Phase 0 ~ Phase 5) 현황과, 외부 기여자가 바로 참여해 프로젝트를 함께 발전시킬 수 있는 **오픈 기여 항목(Open Contribution Tracks)**을 정리합니다.

> 시스템 사양·토크 예산·출력 공차 상세는 [MASTER_PLAN.md](MASTER_PLAN.md)를, 기여 절차는 [CONTRIBUTING.md](../CONTRIBUTING.md)를 참고하세요.

![Noah 12-DOF QDD 4족보행 로봇 예상 완성도](assets/noah_quadruped_concept.png)
*Phase 1A(FOC PCB) → 1B(QDD 기구) → 2(3-DOF 다리) → 3~5(12-DOF 자율 4족) 최종 목표 형상(예상 완성도).*

---

## 1. 전체 마일스톤 현황

| Phase | 목표 | 핵심 산출물 | 현재 상태 |
| :---: | :--- | :--- | :---: |
| **Phase 0** | 시스템 사양 · BOM 확정 | [MASTER_PLAN.md](MASTER_PLAN.md), [BOM_PHASE1_LEG.md](BOM_PHASE1_LEG.md) | **완료** |
| **Phase 1A** | `Ø54 mm` 4층 FOC 드라이버 PCB (`Board1 v1.0`) | [HARDWARE_1A_ACTUATOR_PCB.md](HARDWARE_1A_ACTUATOR_PCB.md), [JLCPCB 패키지](../hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md) | **완료 (DRC 0건)** |
| **Phase 1B** | 액추에이터 1호기 기구 CAD & H2D 출력 | `cad/fusion360/` 유성감속기·모터 마운트·자석 캐리어 (`STEP`) | **진행 대기 (기여 환영)** |
| **Phase 1C** | ESP32-S3 SimpleFOC + MIT-CAN 펌웨어 & PC 벤치 | [FIRMWARE_1C_ACTUATOR.md](FIRMWARE_1C_ACTUATOR.md), [GUIDE_1C1~1C6](../firmware/actuator_esp32s3/guides/README.md), `grade.ps1` | **스타터 키트 완료 / 실물 벤치 대기** |
| **Phase 2** | 3-DOF 다리 1개 + 수직 테스트 지그 | 링크 CAD, HTD-3M 무릎 벨트, IK, 수직 점프 지그 | **예정** |
| **Phase 3** | 4족 본체 조립 (`12-DOF`) | 액추에이터 ×12, 몸통 프레임, **Raspberry Pi 5**, 6S 배전, IMU | **예정** |
| **Phase 4** | 보행 제어 & MuJoCo 시뮬레이션 | `sim/mujoco/` MJCF 디지털 트윈, Trot/MPC/RL 보행 | **예정** |
| **Phase 5** | 비전 기반 자율주행 | **Raspberry Pi 5** + 뎁스 카메라, 장애물 회피 | **예정** |

---

## 2. 바로 참여 가능한 오픈 기여 트랙 (Open Tracks)

### Track 1. 크로스플랫폼 개발 환경 & CI *(Good First Issues)*
* [ ] **Linux / macOS용 `grade.sh` 추가**: 현재 Windows PowerShell 전용인 `firmware/actuator_esp32s3/grade.ps1`을 POSIX `sh`/`bash` 스크립트로 포팅 (`g++ -std=c++17` 호스트 테스트 + `pio run`).
* [ ] **GitHub Actions CI 파이프라인 (`.github/workflows/ci.yml`)**: PR마다 `grade.ps1 0` (핀맵 불변식), `pytest software/leg_controller/tests`, `Markdown` 상대 링크 무결성, `PlatformIO` 펌웨어 컴파일 자동 검증.
* [ ] **영문 문서 및 다국어 가이드 (`README.en.md`, `guides/`)**: 해외 QDD/SimpleFOC 커뮤니티 기여자를 위한 영문 README 및 1A/1C 가이드 번역.

### Track 2. Phase 1B — 1호기 기구 CAD (`cad/fusion360/`)
* [ ] **`5010 360KV` 실측 스테이터/로터 기준 모델 (`STEP`)**: `16×19 mm` / `19×25 mm` 등 유통 모델별 실측 치수 정리 및 기준 스켈레톤.
* [ ] **1단 유성감속기 (`6.0:1` Mod 1.0 또는 `7.5:1` Mod 0.9) 설계**: 헬리컬/스퍼 기어 치형, `625ZZ`/`MR105ZZ` 유성기어 베어링 포켓, 출력 베어링(`6808-2RS` 또는 `6708-2RS`) 하우징.
* [ ] **자석 캐리어 & `Board1 v1.0` 마운트**: `Ø6×2.5 mm` 직경착자 자석을 뒷면 `U4 MT6701 (0, 0)` 중심에서 `0.5~1.5 mm` 에어갭으로 정렬하고 `CN1/CN2`, `USBC1` 접근성을 확보한 뒷커버.
* [ ] **3D 프린팅 공차 테스트 쿠폰 (`STEP`/`3MF`)**: `Bambu Lab H2D` 및 범용 FDM용 베어링·평행핀·M3 열압 인서트 공차 보정 쿠폰.

### Track 3. Phase 1A v1.1 & Phase 1C 실물 검증 (`hardware/`, `firmware/`, `software/`)
* [ ] **실물 보드 Stage 1~5 벤치 리포트**: `Board1 v1.0` 제작 후 오실로스코프 게이트 파형, 열화상 온도, 실측 $K_t$ 및 백드라이브 토크 데이터 공유.
* [ ] **Linux `socketcan` 실기기 테스트 (Raspberry Pi 5 기준)**: `software/leg_controller/bench_cli.py`의 `--interface socketcan` 실물 `CANable 2.0` 연동 검증 및 지연 시간 측정.
* [ ] **`Board1 v1.1` 하드웨어 개선 제안**: `SNA/SNB/SNC` 전용 켈빈 차동 배선, 온보드 전해캡 패드 검토, CAN 버스 ESD/TVS(`PESD1CAN`) 추가 등.

### Track 4. Phase 2 ~ 5 — 3-DOF 다리 · MuJoCo 시뮬레이션 · 보행 (`sim/`, `software/`)
* [ ] **3-DOF 다리 기구학(FK/IK) 및 야코비안 라이브러리**: `software/leg_controller/`에 3관절 해석적 IK/발끝 힘 제어(`τ = Jᵀ F`) 모듈 및 `pytest` 추가.
* [ ] **MuJoCo 디지털 트윈 (`sim/mujoco/`)**: 1축 QDD 액추에이터 → 3-DOF 수직 지그 다리 → 12-DOF 4족 로봇 MJCF 모델 및 가상 CAN 브릿지 연동.
* [ ] **수직 테스트 지그 (`2020 + MGN12H`) CAD & 제어 예제**: 스쿼트/점프 착지 임피던스 실험 가이드.

---

## 3. 새 단계 시작 & 머지 프로토콜 (Public-First Workflow)

프로젝트의 모든 새 단계(예: Phase 1B 시작, Phase 2 시작)는 다음 원칙을 따라 **GitHub `main`이 항상 최신 기준선**이 되도록 운영합니다:

1. 새 단계의 **공용 가이드·스켈레톤·로드맵·규칙**을 먼저 `main` 브랜치에 정리하고 테스트를 통과시킨 뒤 **`git push origin main`** 으로 GitHub에 공개합니다.
2. 그 다음 개인 작업 브랜치(`my-progress` 등)에서 `git merge main`으로 최신 기준선을 반영해 각자의 구현·실험을 이어갑니다.
3. 외부 기여자의 PR 역시 `main`을 타깃으로 머지되며, 머지 후 로컬 작업 브랜치에 `git merge main`으로 즉시 흡수합니다.

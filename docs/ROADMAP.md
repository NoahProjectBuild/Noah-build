# Noah 프로젝트 로드맵 · 정량 합격 게이트 · 병렬 기여 트랙 (`ROADMAP v2.4`)

이 문서는 **Noah** 프로젝트의 전체 단계(Phase 0 ~ Phase 6)별 **정량 합격 기준(Definition of Done)** 과, 여러 기여자가 선행 단계 완료를 기다리지 않고 동시에 개발할 수 있는 **병렬 프로젝트 구조 및 오픈 기여 트랙**을 정리합니다.

> 시스템 상세 사양·수식은 [MASTER_PLAN.md](MASTER_PLAN.md), 모듈 간 고정 경계 계약(ICD)은 [../contracts/README.md](../contracts/README.md), 기여 절차는 [../CONTRIBUTING.md](../CONTRIBUTING.md), **전 Phase 통합 가이드 허브(2계층 레고 설명서)는 [GUIDES_INDEX.md](GUIDES_INDEX.md)** 를 참고하세요.

| Phase 3~5 기본 본체 (`12-DOF` `1515` 모듈형 케이지 + `Cam-B` 붐) | Phase 6 모바일 매니퓰레이션 (`Noah-Arm` `ModPort-B` 도킹) |
| :---: | :---: |
| ![Noah 12-DOF QDD 4족보행 로봇 예상 완성도](assets/noah_quadruped_concept.png) | ![Noah 모듈형 로봇팔 모바일 매니퓰레이션 예상 완성도](assets/noah_modular_arm_concept.png) |

---

## 1. Phase 0 ~ 6 마일스톤 및 정량 합격 게이트 (Exit Criteria / DoD)

| Phase | 세부 단계 | 핵심 산출물 & 가이드 목차 | 정량 합격 게이트 (Definition of Done) | 상태 |
| :---: | :--- | :--- | :--- | :---: |
| **Phase 0** | 사양 · `contracts/` 확정 | [MASTER_PLAN.md](MASTER_PLAN.md), [contracts/](../contracts/README.md), [guides_phase0/](guides_phase0/README.md) | 공차중량(`≤ 5.75 kg`)·전위기어·회생클램프 전장·`ModPort-B`·병렬 ICD 4종 간섭 `0건` 검증 | **완료 (`v2.4`)** |
| **Phase 1A** | `Ø54 mm` 4층 FOC PCB | [HARDWARE_1A_ACTUATOR_PCB.md](HARDWARE_1A_ACTUATOR_PCB.md), [hardware/easyeda/](../hardware/easyeda/README.md), [JLCPCB 패키지](../hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md) | 라이브 DRC `0건`, LCSC 누락 `0건`, Gerber/BOM/CPL/3D OBJ 검증 완료 | **완료** |
| **Phase 1B** | 액추에이터 1호기 기구 | [cad/phase1b_actuator/](../cad/phase1b_actuator/README.md) · [가이드 목차](../cad/phase1b_actuator/guides/README.md) · [**`CadLearning` 4모듈**](../cad/phase1b_actuator/cadpilot/README.md) | 단품 총중량 **`≤ 275 g`**, 외곽 **`≤ Ø85.0 × 50.0 mm`**, 무전원 역구동 마찰 **`≤ 0.25 Nm`**, 백래시 **`≤ 0.5°`**, `MT6701` 에어갭 `0.8±0.3 mm` | **가이드 완료 · 실물 출력 대기** |
| **Phase 1C** | 펌웨어 & 단품 벤치 | [FIRMWARE_1C_ACTUATOR.md](FIRMWARE_1C_ACTUATOR.md), [가이드 목차](../firmware/actuator_esp32s3/guides/README.md), `grade.ps1` | 호스트 테스트 전 항목 PASS, `1 kHz` MIT-CAN 손실 **`< 0.05%`**, 오픈벤치 연속 `10 A` 5분 구동 시 MOSFET **`< 75 °C`**, 워치독 `200 ms` 차단 | **스타터 키트 + `1C-0~7` 가이드 완료 · 실물 대기** |
| **Phase 2** | 3-DOF 다리 & 수직 지그 | [cad/phase2_leg_jig/](../cad/phase2_leg_jig/guides/README.md) · [**`CadLearning` 3모듈**](../cad/phase2_leg_jig/cadpilot/README.md), [noah_hardware](../software/ros2_ws/src/noah_hardware/guides/README.md), [noah_leg_controllers](../software/ros2_ws/src/noah_leg_controllers/guides/README.md) | 하드스톱 호밍 반복 정밀도 **`≤ ±0.5°`**, `1 kHz` 지터 **`< 0.25 ms`**, `2.5 kg` 스쿼트 50회 벨트 이빨 튐/기어 손상 `0건`, **`10 cm` 자유낙하 착지** 및 `MGN12H 500 mm` 지그 점프 이륙 | **가이드 완료 · 병렬 착수 가능** |
| **Phase 3** | 12-DOF 본체 · `ModPort` | [cad/phase3_chassis/](../cad/phase3_chassis/guides/README.md) · [**`CadLearning` 3모듈**](../cad/phase3_chassis/cadpilot/README.md), [pdb_estop_3](../hardware/pdb_estop_3/guides/README.md), [noah_state_estimator](../software/ros2_ws/src/noah_state_estimator/guides/README.md) | 기본 완성차 총중량 **`≤ 5.75 kg`**, `can0~can3` 12축 동시 `1 kHz` 지터 **`< 0.25 ms`**, `can4` 종단/루프백 정상, **E-Stop 차단 시 회생 스파이크 `VBUS < 30.5 V`** 및 RPi 5 유지 | **가이드 완료 · 병렬 착수 가능** |
| **Phase 4** | 보행 제어 & Sim-to-Real | [sim/mujoco/](../sim/mujoco/guides/README.md), [noah_locomotion](../software/ros2_ws/src/noah_locomotion/guides/README.md) (`4A~4C`) | 무부하 평지 속도 **`≥ 0.6 m/s`**, 상판 **`1.0 kg` 탑재 보행(`≥ 0.35 m/s`)**, 측면 푸시 복원, `21700 4500 mAh` 기준 연속 보행 15분간 열 디레이팅 미진입 | **가이드 완료 · 병렬 착수 가능** |
| **Phase 5** | 비전 자율주행 | [noah_perception_nav](../software/ros2_ws/src/noah_perception_nav/guides/README.md) (`OAK-D Lite` / `D435i`) | 전방 장애물 `≥ 0.4 m` 전 정지/우회, 온보드 단독(`≥ 15 FPS` 비전 + `1 kHz` 제어 동시 구동, 스로틀링 `0회`) 실내 `20 m` 무충돌 완주 | **가이드 완료 · 병렬 착수 가능** |
| **Phase 6** | 모듈형 로봇팔 · 매니퓰레이션 | [cad/modules/](../cad/modules/guides/README.md) · [**`CadLearning` 3모듈**](../cad/modules/cadpilot/README.md), [noah_manipulation](../software/ros2_ws/src/noah_manipulation/guides/README.md) | 팔 장착 보행 총중량 **`≤ 6.90 kg`**(수납 보행), 정적 4발 지지 상태에서 팔 최대 신전 + **`300 g` 대상물 파지 시 피치 오차 `≤ ±3°`** 유지 및 전달 성공 | **가이드 완료 · 병렬 착수 가능** |

---

## 2. 선행 단계 대기 없는 다인 병렬 개발 구조

모든 트랙은 [contracts/](../contracts/README.md)의 고정 인터페이스(`ICD-ACT-1B`, `ICD-LEG-2`, `ICD-MODPORT`, `ICD-ROS2`)와 독립 대체 스텁을 기준으로 **동시에 착수·단독 검증**할 수 있습니다.

```mermaid
flowchart TB
    ICD["contracts/ (고정 경계 계약)<br/>system_params.yaml · 기구 볼트원 · 안전 전장/CAN · ROS 2 5-Param"]
    ICD --> T1B["Track 1B: cad/phase1b_actuator/"]
    ICD --> T1C["Track 1C: firmware/actuator_esp32s3/"]
    ICD --> T2M["Track 2-CAD: cad/phase2_leg_jig/"]
    ICD --> T3["Track 3: cad/phase3_chassis/ + hardware/pdb_estop_3/"]
    ICD --> T2S["Track 2B/3C-SW: noah_hardware (내장 vcan 데몬)"]
    ICD --> T4["Track 4: noah_description + sim/mujoco/ + noah_locomotion"]
    ICD --> T5["Track 5: noah_perception_nav (Mock odom 지원)"]
    ICD --> T6["Track 6: cad/modules/ + noah_manipulation"]
```

---

## 3. 바로 참여 가능한 오픈 기여 트랙 (Open Contribution Tracks)

### Track 0. 크로스플랫폼 CI · 툴링 · 다국어 문서 *(Good First Issues)*
* [ ] **Linux / macOS용 `grade.sh` 추가**: `firmware/actuator_esp32s3/grade.ps1`의 POSIX `sh`/`bash` 포팅 (`g++ -std=c++17` + `pio run`).
* [ ] **GitHub Actions CI (`.github/workflows/ci.yml`)**: `grade.ps1 0`, `pytest software/leg_controller/tests`, `contracts/system_params.yaml` 스키마 검증, Markdown 상대 링크 무결성, ROS 2 `colcon test` 자동 검증.
* [ ] **더미 경계 STEP 생성 (`cad/envelopes/`)**: `actuator_qdd_envelope_v24.step` (`Ø85×50 mm`, `PCD Ø76/Ø32`) 및 `modport_top_deck_v10.step` (`80×80 mm`, `40×40 M4`) 기준 솔리드 배포.
* [ ] **영문 문서 (`README.en.md`, `contracts/`)**: 해외 QDD / ROS 2 기여자를 위한 영문 가이드 번역.

### Track 1B & 2-CAD. 액추에이터 · 3-DOF 다리 · 수직 지그 CAD (`cad/`)
> **CAD 입문자 빠른 시작**: `Fusion 360` 초보자도 **[`CadLearning` 마스터 허브](../cad/cadpilot/README.md)** (14모듈 112스텝, 각 16~22분)의 화면 위 코칭과 `[시범]` 스크립트로 아래 기구 파트를 쉽고 빠르게 익히며 모델링할 수 있습니다.
* [ ] **후방 샤프트형 `5010 360KV` 실측 모델 & H2D 공차 쿠폰 (`1B-1`)**.
* [ ] **`7.0:1` 전위 헤링본 유성감속기 (`1B-2~1B-3`)**: $m_t=0.90\text{ mm}$, $x_{n,s}=+0.28$, 상/하 2분할 링기어(`PCD Ø76 mm`), `MR105ZZ ×2` 단턱 포켓, `6810-2RS ×1` 예압 허브, `XT30` 90° 피그테일 커버 (`STEP`).
* [ ] **3-DOF 다리 링크 & `MGN12H 500 mm` 수직 지그 (`Track 2-CAD`)**: `d1=39.0 mm` (`Core-A`+`S-A`), `L1=L2=160 mm` (`Calf-2`), 알루미늄 `20T:30T` 풀리 + `405-3M (9mm)` 텐셔너, `TPU 95A` 발 패드(`R=14 mm`) 및 하드스톱 범퍼.

### Track 1C & 3-HW. 펌웨어 `1C-0` 보완 · 실물 벤치 · 안전 배전 보드 (`firmware/`, `hardware/`)
* [x] **Phase `1C-0` 공용 인프라 패치** *(완료)*: `actuator_config.h`(`7.0:1 / 25A / 6.0Nm`) 갱신 및 `stage0_production_app.h` 인터럽트 기반 TWAI 수신(`twai_can_esp32` RX ISR 알림)·CLI `id 1..15`·`setEnabled(true)` 시 `DRV8323` SPI 레지스터 재초기화·소프트웨어 OCP(`tel.max_phase_abs_a` max-hold 연결) *(스타터 키트 `core/*.h` 빈칸 유지)*.
* [ ] **6S `5-Branch` 회생 브레이크 안전 PDB (`hardware/pdb_estop_3/`)**: `45A Slow-Blow` 퓨즈, `> 28.5 V` 능동 회생 저항 클램프, 듀얼 `5.1V/5A + 5.0V/3A` 동기식 벅, `can4` `PESD1CAN` ESD 및 종단 회로 설계.
* [ ] **`Board1 v1.0` 실물 Stage 1~5 벤치 측정 리포트** 및 차기 `Board1 v1.1` 개선안(켈빈 센싱, `PESD1CAN` 내장).

### Track 2B ~ 5. `ROS 2 Jazzy` 하드웨어 브릿지 · MuJoCo 트윈 · 보행 · 비전 (`software/ros2_ws/`, `sim/`)
* [ ] **`noah_hardware` & 독립 `vcan0~vcan4` 멀티노드 데몬 (`Track 2B/3C-SW`)**: `1 kHz` 파이프라인 SocketCAN `SystemInterface` 및 무릎 `1.5:1` 벨트 스케일링.
* [ ] **`noah_description` & `noah_mujoco_sim` (`Track 4`)**: 파라메트릭 캡슐/박스 Xacro, `URDF → MJCF` 동기화 스크립트, 커스텀 5-파라미터(`stiffness, damping`) MuJoCo 3.x 플러그인.
* [ ] **`noah_leg_controllers` · `noah_state_estimator` · `noah_locomotion` (`Track 2C / 3C / 4`)**: LPF 하드스톱 호밍, 3-DOF FK/IK, `1 kHz` IMU 상태추정기, Raibert/VMC Trot 및 페이로드 랜덤화 ONNX RL 제어기.
* [ ] **`noah_perception_nav` (`Track 5`)**: `OAK-D Lite` / `D435i` 지형 높이맵 및 실내 장애물 회피 주행.

### Track 6. 상판 모듈형 로봇팔 & 모바일 매니퓰레이션 (`cad/modules/`, `noah_manipulation`)
* [ ] **`Noah-Arm` 5/6-DOF 경량 하이브리드 로봇팔 CAD (`≤ 1.05 kg`)** 및 오픈소스 **`SO-101` `Noah-ModPort` 볼트온 어댑터 플레이트**.
* [ ] **`NoahWristServoHardware` (`AUX_USB` 시리얼 서보) + `MoveIt 2` + 정적 4발 지지 몸통 피치 역보상 제어기**.

---

## 4. 새 단계 시작 & 머지 프로토콜 (`Public-First` Workflow)

1. 공용 가이드·경계 계약(`contracts/`)·스켈레톤·로드맵 갱신은 먼저 `main` 브랜치에서 검증 후 **`git push origin main`** 으로 공개합니다.
2. 개인 작업 브랜치(`my-progress` 등)에서는 `git merge main`으로 최신 기준선을 흡수해 구현·실험을 이어가며, 학습용 빈칸 풀이 답안과 개인 일일 로그는 `main`에 포함하지 않습니다.

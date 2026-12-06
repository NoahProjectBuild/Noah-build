# 레고 설명서 4A~4C (`Track 4`): 6-DOF 자세 제어 · Raibert/VMC Trot · ONNX RL Sim-to-Real 가이드

목표: **Phase 4A(기립·자세) → 4B(해석적 Raibert/VMC Trot) → 4C(페이로드 랜덤화 ONNX RL 보행)** 순서로 보행 제어기를 단계별 구현하고, [../../../../../sim/mujoco/guides/README.md](../../../../../sim/mujoco/guides/README.md) 디지털 트윈에서 검증한 뒤 수정 없이 실물 12-DOF 본체로 전이(Sim-to-Real)합니다.

> 상위 경계 계약: [../../../../../contracts/system_params.yaml](../../../../../contracts/system_params.yaml) · [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) · 패키지 개요: [../README.md](../README.md) · 통합 허브: [../../../../../docs/GUIDES_INDEX.md](../../../../../docs/GUIDES_INDEX.md)

---

## 1. 매 단계 진행 루틴

1. **0단계 (시뮬 연동)**: `noah_mujoco_sim` 실행 환경에서 `noah_state_estimator` 또는 시뮬 Ground-Truth `odom`을 연결합니다.
2. **1단계 (기하·게인 확인)**: 표준 서기 높이 **`226.3 mm`** (`Knee -90°`), `High-Stance` **`262.1 mm`** (`Knee -70°`), 보행 내전 트림 스탠스 폭 **`250 mm`** ($d_{\text{eff}} = 55\text{ mm}$) 수치를 확인합니다.
3. **2단계 (단계별 제어기 구현)**: 자세 제어(`4A`) → 해석적 Trot(`4B`) → ONNX RL(`4C`) 순으로 구현합니다.
4. **3단계 (정량 DoD 검증)**: 평지 속도 `≥ 0.6 m/s`, `1.0 kg` 상판 탑재 `≥ 0.35 m/s`, 측면 외란 복원, 15분 연속 보행 열 여유를 검증합니다.

---

## 2. 단계별 목차 & 익히는 기술

| 단계 | 가이드 | 대상 모듈 (`noah_locomotion`) | 이번 단계에서 익히는 핵심 제어 기술 | 합격 기준 (DoD) |
| :-: | :--- | :--- | :--- | :--- |
| **4A** | [GUIDE_4A_STAND_AND_POSE_CONTROL.md](GUIDE_4A_STAND_AND_POSE_CONTROL.md) | `src/stand_pose_controller.cpp` | 크라우치→표준(`226.3 mm`)/`High-Stance`(`262.1 mm`) 전환 궤적, `/body_pose_cmd` 추종 6-DOF 자세 제어, 상부 페이로드 질량·피치 피드포워드 | `1.15 kg` 상판 탑재 정적 기립·스쿼트 시 발산/진동 없음 |
| **4B** | [GUIDE_4B_RAIBERT_VMC_TROT.md](GUIDE_4B_RAIBERT_VMC_TROT.md) | `src/vmc_trot_controller.cpp` | 내전 트림(`250 mm`) `Hip_AA` 피크 토크 `27%` 저감, 스윙 궤적 + Raibert 발착지 + VMC(Virtual Model Control) 대각 2발 지지력 분배 | MuJoCo 및 실차 무부하 평지 속도 **`≥ 0.6 m/s`**, 발끝 슬립 억제 |
| **4C** | [GUIDE_4C_ONNX_RL_SIM2REAL.md](GUIDE_4C_ONNX_RL_SIM2REAL.md) | `src/rl_policy_controller.cpp` · `policy/` | `0 ~ 1.15 kg` 상판 페이로드·지면 마찰·통신 지연 도메인 랜덤화 학습, `ONNX Runtime C++`(`50~100 Hz` 추론 → `1 kHz` 5-파라미터 임피던스 출력) | 상판 **`1.0 kg` 탑재 보행(`≥ 0.35 m/s`)**, 측면 푸시 복원, `21700 4500 mAh` 연속 **15분 열 디레이팅 미진입** |

---

## 3. 절대 불변 보행 안전 수칙

* 실차 첫 보행 시험 시에는 상부 안전 스트랩(Gantry/Tether)과 즉시 접근 가능한 물리 E-Stop 스위치를 반드시 확보합니다.
* 모든 출력 명령은 `5-파라미터` 임피던스(`Kp, Kd, tau_ff`) 형태로 전송하며 과도한 순수 위치 게인(`Kp`)만으로 지면을 타격하지 않도록 스윙/스탠스 게인을 분리합니다.

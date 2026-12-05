# Noah 전 Phase 2계층 가이드 집필 표준 & 템플릿 (`GUIDE_AUTHORING_TEMPLATE`)

이 문서는 **Noah** 프로젝트의 모든 Phase(0~6)에서 새 **Tier 1 기술 레퍼런스(`docs/`)** 또는 **Tier 2 '레고 설명서'(`<track>/guides/GUIDE_*.md`)**를 작성할 때 일관된 품질, 안전 경고, 스타터 키트 보호, 상대 경로 무결성을 유지하기 위한 공식 집필 템플릿입니다.

> 전 Phase 통합 목차: [GUIDES_INDEX.md](GUIDES_INDEX.md) · 단일 기준 파라미터: [../contracts/system_params.yaml](../contracts/system_params.yaml) (`v2.3.0`)

---

## 1. 파일 명명 규칙 및 디렉터리 소유권

1. **Tier 1 기술 레퍼런스 (`docs/`)**:
   * 명명: `docs/<DOMAIN>_<PHASE>_<TOPIC>.md` (예: [HARDWARE_1A_ACTUATOR_PCB.md](HARDWARE_1A_ACTUATOR_PCB.md), [FIRMWARE_1C_ACTUATOR.md](FIRMWARE_1C_ACTUATOR.md))
   * 역할: 아키텍처, 물리/제어 수식, 핀맵·볼트원·ICD 매핑, 안전 임계값(`VBUS`, 온도, 전류, 토크 제한), 전체 브링업 게이트 정의.
2. **Tier 2 '레고 설명서' (`<track>/guides/`)**:
   * 목차: `<track>/guides/README.md` *(예외: 1A는 기존 [../hardware/easyeda/README.md](../hardware/easyeda/README.md))*
   * 단계별 가이드: `GUIDE_<STAGE>_<TOPIC>.md` (예: `GUIDE_1B2_HERRINGBONE_GEAR.md`, `GUIDE_2C1_HARDSTOP_HOMING.md`, `GUIDE_3A2_ESTOP_BRAKE_CHOPPER.md`)
   * 역할: 선행 하드웨어 미완성 시 쓸 수 있는 **Zero-Wait 스텁**, 부품/상수/문법 상자, 직접 채우는 실습(`___` 빈칸 또는 단계별 CAD/PCB/CLI 절차), 자가 채점/실측 DoD, 트러블슈팅.
3. **병렬 트랙 격리 준수 ([../CONTRIBUTING.md](../CONTRIBUTING.md) §1)**:
   * 각 가이드 작성 PR은 가급적 소유 트랙 디렉터리 내부 파일과 [GUIDES_INDEX.md](GUIDES_INDEX.md) 링크 업데이트만 포함합니다.
   * **`main` 스타터 키트 절대 보호**: `firmware/actuator_esp32s3/include/core/*.h` 및 `software/leg_controller/*.py`의 학습용 `TODO` / `___` 빈칸은 합의 없이 완성 코드로 덮어쓰지 않습니다.

---

## 2. Tier 1 기술 레퍼런스 표준 템플릿 (`docs/<DOMAIN>_<PHASE>_<TOPIC>.md`)

```markdown
# Phase <N> <영역> 설계 및 검증 레퍼런스 (`<컴포넌트/버전>`)

이 문서는 **Noah** 프로젝트 Phase <N>의 아키텍처, [contracts/system_params.yaml](../contracts/system_params.yaml) 연계 제원, 핵심 수식·안전 인터록, 그리고 단계별 검증 기준(DoD)을 정리한 Tier 1 기술 레퍼런스입니다.

> 단계별 실습 가이드(레고 설명서): [../<track>/guides/README.md](../<track>/guides/README.md) · 경계 계약: [../contracts/<icd>.md](../contracts/<icd>.md)

---

## 1. 시스템 개요 및 확정 제원
| 항목 | 확정 사양 | 비고 / ICD 근거 |
| :--- | :--- | :--- |
| ... | ... | `system_params.yaml` (`v2.3.0`) |

## 2. 아키텍처 및 신호/동력 흐름
*(Mermaid `flowchart`로 전원·통신·기구·제어 루프 흐름을 시각화)*

## 3. 핵심 설계 수식 및 파라미터
*(LaTeX 수식 `$$...$$`, 기어비/질량/토크/전류/전압/TF 좌표 표)*

## 4. 절대 불변 안전 수칙 및 인터록
> [!CAUTION]
> 고전압(`24V`, `< 30.5 V`), 회생 브레이크 초퍼(`> 28.5 V`), 전류 제한 PSU 조건, E-Stop 차단 시나리오, Cold-Swap 원칙 등 위반 시 소손 위험이 있는 항목을 명시합니다.

## 5. 단계별 검증 절차 (Bring-up / CI / DoD)
| 단계 | 조건 / 스텁 | 검증 명령 또는 계측 방법 | 합격 기준 (Pass Criteria) |
| :--- | :--- | :--- | :--- |
| ... | ... | ... | ... |
```

---

## 3. Tier 2 '레고 설명서' 표준 템플릿 (`<track>/guides/GUIDE_<STAGE>_<TOPIC>.md`)

기존 `GUIDE_1A1~1A5` 및 `GUIDE_1C1~1C6` 스타일을 그대로 계승합니다.

```markdown
# 레고 설명서 <단계코드>: <사람이 바로 이해하는 목표 제목>

목표: <이 가이드를 끝내면 무엇을 직접 설계·구현·검증하게 되는지 한 문장으로 요약>

> 상위 기술 레퍼런스: [관련 Tier 1 문서 또는 ICD](...) · 트랙 목차: [README.md](README.md)
> **선행 하드웨어 없이 진행하기 (Zero-Wait Stub)**: <더미 STEP / `vcan` / MuJoCo / Mock odom / 벤치 플레이트 등>

---

## 0단계: 작업 파일 및 불변 영역 확인

1. 👉 **[수정할 대상 파일 또는 CAD/EasyEDA 작업공간](상대경로#L시작-L끝)**
2. **건드리지 않을 영역 (불변식)**: `contracts/` 치수·핀맵, 상수 헤더, 보호된 `TODO` 스켈레톤 등

---

## 1단계: 부품 상자 / 상수 & 오늘 쓸 핵심 원리 (3~5가지)

| 항목 / 부품 / 상수 | 사양 / 값 | 용도 및 근거 (`system_params.yaml`) |
| :--- | :--- | :--- |
| ... | ... | ... |

1. **핵심 원리/문법/치수 규칙 1**: *(검산 예시 포함)*
2. **핵심 원리/문법/치수 규칙 2**: *(부호·단위·공차 주의점 포함)*
3. **핵심 원리/문법/치수 규칙 3**: ...

---

## 2단계: 순서대로 직접 따라 해보기

### ① 쉬운 단계부터 시작 (<부분 1>)
*(예: `___` 빈칸 코드 스니펫, EasyEDA 배선 순서, Fusion 360 스케치/구속 조건, ROS 2 노드/launch 파라미터)*
*(반드시 **손계산/치수 검산 예시** 1개 이상 포함)*

### ② 핵심 단계 (<부분 2>)
...

### ③ 통합 및 경계 간섭 확인 (<부분 3>)
...

---

## 3단계: 저장 및 자가 검증 (DoD)

1. 작업물을 저장(`Ctrl + S` / `STEP` 내보내기 / `colcon build`)합니다.
2. 아래 명령 또는 실측 절차로 합격 여부를 확인합니다:
   ```bash
   # 예: pytest / colcon test / grade.ps1 / python 검증 스크립트
   ```
   *(합격 기준: 구체적인 정량 수치 — 예: 오차 `≤ ±0.5°`, 지터 `< 0.25 ms`, 중량 `≤ 305 g`, DRC `0건`)*

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
> 흔한 조립/배선/단위(예: 무릎 `1.5:1` 벨트비, `VREF_DIV=1`, `M4 ≤ 6.0 mm`) 실수와 증상별 원인·해결표를 표로 정리합니다.
```

---

## 4. PR 제출 전 품질 체크리스트 (Pre-PR Quality Gate)

새 가이드를 작성하거나 수정한 뒤 `srain0626/Noah`에 PR을 올리기 전에 아래 5가지를 반드시 확인하세요.

1. **단일 기준선 정합성 (`contracts/system_params.yaml`)**: 질량, 치수, 기어비, 전류/전압 한계, CAN ID, 관절명/부호, `ModPort` 좌표가 `v2.3.0`과 100% 일치하는가?
2. **안전 불변식 보존**: `Board1 v1.0` 실물 핀맵(`ENC_CS=21`, `STAT_LED=14`), `DRV8323RS` `VREF_DIV=1` (`0x0243`), `XT30APB(2+2)` 핀배열, `> 28.5 V` 회생 클램프(`VBUS < 30.5 V`), `AUX_XT30` Cold-Swap 및 `AUX_USB ≤ 500 mA` 전력 분리 원칙을 위반하거나 생략하지 않았는가?
3. **죽은 링크 0건**: 아직 작성되지 않은 향후 가이드는 `[이름](파일.md)` 링크 대신 인라인 코드 `` `파일.md` *(작성 예정)* ``로 적었는가?
4. **스타터 키트 미침범**: `firmware/actuator_esp32s3/include/core/*.h` 및 `software/leg_controller/*.py`의 빈칸을 수정하지 않았는가?
5. **업스트림 PR 규칙 준수 ([../AGENTS.md](../AGENTS.md) §2)**: 제작 레포나 포크에서 작성한 공용 가이드·트러블슈팅도 개인 답안·개체별 캘리브레이션을 제외하고 `srain0626/Noah` `main`에 PR로 제출할 준비가 되었는가?

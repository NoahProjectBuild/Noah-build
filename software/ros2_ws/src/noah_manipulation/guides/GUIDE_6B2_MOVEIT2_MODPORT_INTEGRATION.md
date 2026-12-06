# 레고 설명서 6B-2: `MoveIt 2` × `ModPort` 통합 — `can4` + `AUX_USB` 결합 플래닝

목표: `can4` QDD(`NoahCanHardware`) + `AUX_USB` 서보(`NoahWristServoHardware`)를 결합한 SRDF/OMPL `MoveIt 2` 플래닝을 구성해 수납(`stow`) ↔ 작업(`ready`) 자세 전환을 구현하고, 수납 보행 총중량 **`≤ 6.90 kg`**과 자기 충돌 검사(`ACM`) 통과를 달성합니다.

> 상위 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§3`) · [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) (`§3.2`) · 트랙 목차: [README.md](README.md) · 선행: [GUIDE_6B1_WRIST_SERVO_HARDWARE.md](GUIDE_6B1_WRIST_SERVO_HARDWARE.md)
> **Zero-Wait**: 실물 로봇 없이도 `noah_description (payload:=arm_5dof)` + `MoveIt 2` Mock 하드웨어(또는 MuJoCo 트윈)로 `stow ↔ ready` 플래닝과 자기 충돌(`ACM`)을 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[README.md](README.md)** `§1` — 드라이버 소유권 분리·운용 모드 구분
2. 👉 **[icd_mechanical.md](../../../../../contracts/icd_mechanical.md)** `§3` — ModPort 하중·자세 예산
3. 대상: `config/moveit2/` · `launch/`

---

## 1단계: 핵심 원리 3가지 — 하드웨어 결합 · SRDF/ACM · 모드 인터록

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 하드웨어 체인 | `can4` QDD `J1~J3` (`noah_hardware`) + `AUX_USB` 서보 `J4~J5+G` (본 패키지) | 소유권 분리 |
| 플래너 | SRDF (+self collision) + OMPL | 궤적 생성 |
| 운용 모드 | 동적 보행 = 수납 (`Gross ≤ 6.90 kg`) / 파지·최대 신전 = 정적 4발 지지 (`Gross ≤ 7.35 kg`) | 안전 규칙 |
| 인터록 | 보행(`Trot`) 중 팔 신전 금지 — 정적 지지 확인 후 허용 | README §3 |

1. **결합 원리**: `ros2_control`은 두 `SystemInterface`를 하나의 컨트롤러 체인으로 묶습니다 — `MoveIt 2`는 6개 조인트(팔 5-DOF `J1~J5` + 그리퍼 1축)를 하나의 플래닝 그룹으로 다룹니다.
2. **SRDF/ACM 원리**: 팔 링크가 몸통·다리·서로 부딪히지 않으려면 자기 충돌 쌍을 SRDF에 선언하고, 플래닝 시 ACM으로 걸러냅니다 — 수납 자세에서 특히 본체 외곽선 검사가 중요합니다.
3. **모드 인터록 원리**: 보행 중 팔 신전은 CoM 이동을 키워 전도로 직결됩니다 — `noah_locomotion` 상태(`Stance` vs `Trot`)를 인터록으로 읽어 정적 지지에서만 최대 신전을 허용합니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① MoveIt 구성

1. `noah_description` (`payload:=arm_5dof`) SRDF 생성 — 그룹 `arm` (J1~J5+G), self-collision 쌍 선언
2. OMPL 설정: RRTConnect + 목표 허용 오차
3. 컨트롤러: `joint_trajectory_controller` + 그리퍼 액션

### ② 자세 전환 구현

1. `stow`: 수납 포즈 (6A-1 CAD 수납 자세) — 보행 전 기본 자세
2. `ready`: 작업 준비 자세 — 정적 지지 확인 후 전환
3. 전환궤적: ACM 통과 확인 후 실행

### ③ 검증 시나리오

| 시나리오 | 방법 | 합격 기준 |
| :--- | :--- | :--- |
| 궤적 플래닝 | 책상 클램프 지그 + Mock | 성공률 안정 |
| 수납 보행 중량 | 총중량 계측 | `≤ 6.90 kg` |
| ACM | 수납/작업 자세 전 검사 | 자기 충돌 `0건` |
| 인터록 | Trot 중 신전 시도 | 거부 동작 |

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): 수납 보행 총중량 **`≤ 6.90 kg`**, 자기 충돌 검사(`ACM`) 통과.
2. 검산 문제: 보행 중 `ready` 자세로 팔을 신전시키면 어떤 리스크가 있는가? → 팔 자중이 CoM를 앞으로 이동시켜 정적 안정 마진을 잃음 — 정적 4발 지지 인터록으로 차단.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 플래닝 성공률 낮음 | goal 허용 오차 과소 | 오차 완화 + 시작 자세 개선 |
> | 수납 자세 충돌 | ACM 쌍 누락 | SRDF self-collision 재선언 |
> | 보행 중 넘어짐 | 인터록 미동작 | `Stance` 상태 확인 로직 |
> | 그리퍼 미동작 | 액션 매핑 오류 | 컨트롤러 이름 재확인 |
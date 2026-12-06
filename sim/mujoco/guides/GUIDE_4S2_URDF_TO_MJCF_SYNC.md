# 레고 설명서 4S-2: `URDF → MJCF` 자동 동기화 · 반사 관성 · 구형 발 접촉

목표: `noah_description` URDF를 `sim/mujoco/` MJCF로 자동 변환하는 스크립트를 구축해, MuJoCo XML 로드 에러 `0건`과 반사 관성(`armature="0.00137 / 0.00309"`)·구형 발 접촉·CAD 메쉬 드롭인 파이프라인을 완성합니다.

> 상위 레퍼런스: [../../../docs/SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md) (`§1~4`) · 트랙 목차: [README.md](README.md) · 선행: [GUIDE_4S1_PARAMETRIC_XACRO.md](GUIDE_4S1_PARAMETRIC_XACRO.md)

---

## 0단계: 파일 열기

1. 👉 **[SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md)** `§2` — 반사 관성·물리 스텝 사양
2. 👉 **[icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md)** `§2.3` — `URDF → MJCF` 반사관성(`0.00137/0.00309`) 계약
3. 대상: `sim/mujoco/` — 변환 스크립트 + `noah_twin.xml`

---

## 1단계: 핵심 원리 3가지 — 변환 · armature · 접촉 모델

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 변환 방향 | `URDF → MJCF` (단방향, 스크립트 생성) | 수작업 MJCF 유지 금지 |
| 반사 관성 | Hip `armature="0.00137"`, Knee `armature="0.00309"` kg·m² | 기어박스/로터 관성 등가 |
| 발 접촉 | 구형 발 `R_foot = 0.014 m` — `solref/solimp` 튜닝 | 슬립·통통 방지 |
| 물리 스텝 | `dt = 0.0005 ~ 0.001 s` | 임피던스 직접 연산 |
| 메쉬 드롭인 | `<visual>`만 STL/OBJ 교체, `<collision>`·관절 불변 | 무대기 원칙 |

1. **armature 원리**: 로터·기어의 관성은 출력축에 `기어비²`로 반영되어 Motor에 그대로 반영되지 않습니다. MJCF에는 이 등가 관성을 `armature`로 심어야 고관절 축 적분이 안정됩니다 — 누락 시 `Hip`에서 수치 발산이 흔히 발생합니다.
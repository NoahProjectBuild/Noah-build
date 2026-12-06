# 레고 설명서 4S-2: `URDF → MJCF` 자동 동기화 · 반사 관성 · 구형 발 접촉

목표: `noah_description` URDF를 `sim/mujoco/` MJCF로 자동 변환하는 스크립트를 구축해, MuJoCo XML 로드 에러 `0건`과 반사 관성(`armature="0.00137 / 0.00309"`)·구형 발 접촉·CAD 메쉬 드롭인 파이프라인을 완성합니다.

> 상위 레퍼런스: [../../../docs/SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md) (`§1~4`) · [../../../contracts/icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md) (`§2.3`) · 트랙 목차: [README.md](README.md) · 선행: [GUIDE_4S1_PARAMETRIC_XACRO.md](GUIDE_4S1_PARAMETRIC_XACRO.md)
> **Zero-Wait**: CAD 메쉬(`STL/OBJ`) 완성 전에도 `4S-1`의 원시 도형 Xacro와 Python `mujoco` 패키지만 있으면 즉시 변환·물리 검증을 수행할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[SIM_4_MUJOCO_TWIN.md](../../../docs/SIM_4_MUJOCO_TWIN.md)** `§2~4` — 반사 관성·물리 스텝·정합성 검증 사양
2. 👉 **[icd_ros2_interfaces.md](../../../contracts/icd_ros2_interfaces.md)** `§2.3` — `URDF → MJCF` 반사관성(`0.00137 / 0.00309 kg·m²`) 계약
3. 👉 **[system_params.yaml](../../../contracts/system_params.yaml)** — `inertia_estimate_kg_m2`, `joints_per_leg`, `foot_sphere_radius: 0.014`
4. 대상: `sim/mujoco/` — 변환 스크립트(`urdf_to_mjcf.py`) + `noah_twin.xml`

---

## 1단계: 핵심 원리 4가지 — 단방향 동기화 · 반사 관성 · 구형 발 접촉 · 메쉬 드롭인

| 항목 | 확정 값 | 근거 (`system_params.yaml`) |
| :--- | :--- | :--- |
| 변환 방향 | **`URDF → MJCF` (단방향 스크립트 생성)** | 수작업 MJCF 편집 시 기하/질량 불일치 차단 |
| 로터 관성 | $J_{\text{rotor}} \approx 0.000028\text{ kg}\cdot\text{m}^2$ | `rotor_plus_sun_inertia` |
| Hip 반사 관성 | **`armature="0.00137"`** $\text{kg}\cdot\text{m}^2$ ($7.0^2 \times 2.8\times 10^{-5}$) | `reflected_armature_hip_7_0` |
| Knee 반사 관성 | **`armature="0.00309"`** $\text{kg}\cdot\text{m}^2$ ($10.5^2 \times 2.8\times 10^{-5}$) | `reflected_armature_knee_10_5` |
| 발 접촉 모델 | 구형 발 **`R_foot = 0.014 m`**, `solref`/`solimp`, `friction="0.8 0.005 0.0001"` | 슬립·바운싱 억제 |
| 물리 스텝 & 토크 | `dt = 0.0005 ~ 0.001 s`, 토크 모터 `±3.85 Nm` (Hip) / `±5.49 Nm` (Knee) | 임피던스 직접 연산 (`4S-3`) |

1. **반사 관성(`armature`) 원리**: 모터 로터와 선기어 관성 $J_{\text{rotor}}$는 감속기 출력축에서 기어비 제곱($i^2$)으로 증폭됩니다:
   $$J_{\text{ref}} = J_{\text{rotor}} \cdot i^2 \implies \text{Hip: } 2.8\times 10^{-5}\times 7.0^2 = 0.001372 \approx \mathbf{0.00137},\quad \text{Knee: } 2.8\times 10^{-5}\times 10.5^2 = 0.003087 \approx \mathbf{0.00309}\text{ kg}\cdot\text{m}^2$$
   `armature`를 누락하면 경량 다리 링크 대비 적분 안정성이 떨어져 고관절 축에서 수치 발산이 발생합니다.
2. **구형 발 접촉 원리**: 발끝을 메쉬 대신 단일 `<geom type="sphere" size="0.014"/>`로 유지하면 접촉점이 1개로 해석되어 지면 반력 계산이 빠르고 부드럽습니다.
3. **메쉬 드롭인 원리**: 실물 CAD 메쉬(`STL/OBJ`)가 준비되면 `<visual>` 지오메트리만 교체하고, `<collision>` 원시 도형·관절 축·`0 rad` 영점은 그대로 유지합니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① `URDF → MJCF` 변환 스크립트 스켈레톤 (`urdf_to_mjcf.py`)

1. `xacro`로 `noah.urdf`를 먼저 전개한 뒤, MuJoCo의 URDF 로더(`mujoco.MjModel.from_xml_path`)가 읽을 수 있도록 `<mujoco><compiler discardvisual="false" balanceinertia="true"/></mujoco>` 태그를 주입하거나 Python `xml.etree.ElementTree`로 후처리합니다.
2. 생성된 MJCF에 아래 3가지 필수 요소를 자동 주입합니다:

```python
# sim/mujoco/urdf_to_mjcf.py (스켈레톤 — 핵심 후처리 규칙)
import xml.etree.ElementTree as ET
import mujoco

ARMATURE_MAP = {
    "hip_aa": "0.00137",
    "hip_fe": "0.00137",
    "knee_fe": "0.00309",
}
TORQUE_LIMIT_MAP = {
    "hip_aa": "-3.85 3.85",
    "hip_fe": "-3.85 3.85",
    "knee_fe": "-5.49 5.49",
}

def patch_mjcf(mjcf_path: str):
    tree = ET.parse(mjcf_path)
    root = tree.getroot()
    # 1) <option timestep="0.001" integrator="implicitfast"/> 설정
    # 2) 모든 12축 <joint>에 armature 주입 (hip_aa/hip_fe -> 0.00137, knee_fe -> 0.00309)
    # 3) <actuator> 블록에 12축 <motor joint="..." ctrllimited="true" ctrlrange="..."/> 추가
    # 4) base_link 내부에 <site name="imu_site" .../> + <sensor><gyro/><accelerometer/></sensor> 추가
    tree.write(mjcf_path, encoding="unicode")
    model = mujoco.MjModel.from_xml_path(mjcf_path)  # 로드 에러 0건 검증
    return model
```

### ② 정적 지지 반력 & 총질량 일치 검증

```bash
python3 - <<'PY'
import mujoco, numpy as np
m = mujoco.MjModel.from_xml_path("sim/mujoco/noah_twin.xml")
d = mujoco.MjData(m)
total_mass = float(np.sum(m.body_mass))
print(f"Total MJCF mass = {total_mass:.3f} kg (<= 5.650 kg)")
assert total_mass <= 5.65
# 12축 정적 기립 후 지면 수직 반력 합 == total_mass * 9.81 확인
PY
```

### ③ 자유낙하 `dt` 수렴 테스트 (`0.001 s` vs `0.0005 s`)

* 초기 높이 `z = 0.50 m`에서 `0.25 s`간 자유낙하를 `dt = 0.001 s`와 `dt = 0.0005 s`로 각각 실행해 발끝 낙하 거리 오차가 `< 1 mm` 이내로 수렴하는지 확인합니다.

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (`SIM_4_MUJOCO_TWIN.md` §4):
   * `URDF → MJCF` 변환 스크립트 실행 시 **MuJoCo XML 로드 에러 `0건`**
   * 12축 `armature` (`0.00137` / `0.00309`) 및 토크 한계(`±3.85` / `±5.49 Nm`) 자동 주입 확인
   * 정적 지지 반력 합 $= m \cdot g$, `payload:=none` 총질량 **`≤ 5.75 kg`** 및 자유낙하 `dt` 수렴 통과
2. 검산 문제: `Knee_FE`의 감속비가 `10.5:1`이고 로터 관성이 `0.000028 kg·m²`일 때 MJCF `armature` 값은? → $0.000028 \times 10.5^2 = 0.003087 \approx \mathbf{0.00309\text{ kg}\cdot\text{m}^2}$.

---

## 4단계: 자주 겪는 실수 & 안전/트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 고관절(`Hip`) 축이 시뮬 시작 직후 수치 발산 | `<joint armature="..."/>` 누락 | 변환 스크립트에서 `0.00137` / `0.00309` 자동 주입 확인 |
> | `MjModel.from_xml_path` 로드 시 관성 행렬 비대칭/음수 에러 | URDF `<inertial>` 미정렬 | `<compiler balanceinertia="true"/>` 추가 및 Xacro 관성 텐서 점검 |
> | 발끝이 바닥을 뚫고 들어가거나 과도하게 튐 | 구형 발 `R_foot=0.014` 누락 또는 `solref` 과유연 | `<geom type="sphere" size="0.014"/>` + `solref="0.01 1"` 튜닝 |
> | `URDF`와 `MJCF` 질량 합 불일치 | MJCF 파일을 수작업으로 수정함 | 수작업 편집 금지 — 항상 `URDF → MJCF` 스크립트로 재생성 |

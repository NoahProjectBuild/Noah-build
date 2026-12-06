# 레고 설명서 5A: 스테레오 뎁스 카메라(`OAK-D Lite` / `D435i`) 연결 · TF 캘리브레이션

목표: 전방 `Cam-B` 150 mm 1515 붐(`front_camera_link`, `X = +0.270 m`)의 **`OAK-D Lite` / `RealSense D435i`** 를 `Rail B` 전원형 USB 3.0 허브로 연결하고, `front_camera_link` 정적/동적 TF 캘리브레이션을 마쳐 포인트클라우드 `≥ 15 FPS` 안정 수신을 달성합니다.

> 상위 계약: [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) (`§3`) · [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) (`§2.3` Rail B) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 실물 로봇/카메라 조립 전에도 `noah_perception_nav` 내장 Mock `odom → base_link` 퍼블리셔와 MuJoCo 가상 뎁스 포인트클라우드로 TF 정합 및 스트림 레이트를 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md)** `§2.3` — 카메라는 `Rail B (5.0 V / 3.0 A)` 외부 전원형 허브 전용 (온보드 USB `1.6 A` 직결 금지)
2. 👉 **[README.md](README.md)** — 5A DoD: `≥ 15 FPS` + USB 과전류 경고 `0건`
3. 대상: `launch/camera.launch.py` · `config/`

---

## 1단계: 핵심 원리 3가지 — 전원 · TF · 프레임 레이트

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 카메라 | `OAK-D Lite` / `RealSense D435i` | Phase 5 비전 표준 |
| 마운트 | `front_camera_link @ (+0.270, 0.0, +0.018) m` (`Cam-B` 붐) | `system_params.yaml` |
| 전원 | `Rail B` 전원형 USB 3.0 허브 경유 | 과전류/리셋 방지 |
| TF | 정적 TF(`base_link → front_camera_link`) + 캘리브레이션 보정 | 포인트클라우드 정합 |
| 레이트 | 포인트클라우드 `≥ 15 FPS` 안정 | 5B 높이맵 선행 조건 |

1. **전원 분리 원리**: 뎁스 카메라는 스트리밍 중 피크 전류가 큽니다 — 온보드 USB(`1.6 A`)에 직결하면 RPi 5 전체가 리셋될 수 있어, 외부 전원 허브(`Rail B`)가 필수입니다.
2. **정적 TF 원리**: 포인트클라우드를 `base_link` 좌표계로 변환하려면 카메라 mounting 위치/각도가 정확해야 합니다 — 3B-3의 `Cam-B` 붐 치수(`+0.270, 0.0, +0.018 m`)를 그대로 TF에 쓰고, 렌즈 왜곡은 캘리브레이션으로 보정합니다.
3. **MuJoCo 전환 원리**: 트윈에서는 가상 카메라 토픽이 같은 인터페이스(`point cloud + camera_info`)를 발행하므로, 노드 코드는 실물/트윈 전환 시 한 줄도 바뀌지 않습니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 하드웨어 연결

1. 카메라를 `Rail B` 전원형 USB 3.0 허브의 포트에 연결 (허브 자체는 `pdb_estop_3` Rail B에서 급전)
2. `lsusb`로 인식 확인 → UVC/Depth 드라이버 로드

### ② 드라이버·TF 구성

1. `camera.launch.py`: depth + point cloud 스트림 파라미터(레이트·해상도) 설정
2. 정적 TF: `base_link → front_camera_link` (`(+0.270, 0.0, +0.018) m`, `Cam-B` 붐 마운트 각도)
3. 캘리브레이션: 체커보드/내장 캘리브레이션으로 intrinsics 갱신 → `config/` 반영

### ③ 수신 검증

```bash
ros2 topic hz /camera/depth/points   # ≥ 15 FPS 안정
ros2 run tf2_ros tf2_echo base_link front_camera_link
# dmesg에서 USB 과전류 경고 0건 확인
```

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): 포인트클라우드 **`≥ 15 FPS`** 안정 수신, `RPi 5` USB 과전류 경고 **`0건`**.
2. 검산 문제: 카메라를 온보드 USB에 직결했을 때 관찰될 수 있는 증상은? → 스트리밍 중 피크 전류로 RPi 5 brown-out 리셋 — 반드시 `Rail B` 외부 전원 허브 경유.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 스트리밍 중 RPi 리셋 | 온보드 USB 직결 | `Rail B` 전원형 허브로 이동 |
> | 포인트클라우드 위치 빗나감 | 정적 TF 오기입 | `Cam-B` 붐 `(+0.270, 0.0, +0.018) m` 재확인 |
> | 레이트 미달 | 해상도/레이트 과다 설정 | 5B 요구(`≥15 FPS`) 기준 재설정 |
> | 상판 모듈 장착 후 시야 가림 | FOV 간섭 미확인 | 3B-3 `±38°` FOV 검사 재수행 |
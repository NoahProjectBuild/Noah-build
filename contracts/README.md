# Noah Interface Control Documents (`contracts/`)

이 디렉터리는 **Noah** 프로젝트의 각 단계(Phase 1B ~ Phase 6)를 여러 기여자가 선행 하드웨어·CAD 완성 대기 없이 **동시에 병렬 개발**할 수 있도록 고정한 **모듈 간 경계 계약(ICD, Interface Control Documents)** 단일 기준선입니다.

## 파일 구성

| 파일 | 적용 트랙 | 핵심 정의 내용 |
| :--- | :--- | :--- |
| [system_params.yaml](system_params.yaml) | 전 트랙 공통 | 체급·질량 예산, 몸통/링크 기구학 치수, `7.0:1`/`10.5:1` 감속기 및 반사 관성(`armature`), 12축 관절 부호·ROM·하드스톱 각도, `can0~can4` ID 매핑, `mount_top_front` TF 좌표 |
| [icd_mechanical.md](icd_mechanical.md) | Track `1B`, `2-CAD`, `3-CAD`, `6-CAD` | 액추에이터 외곽(`Ø85×68 mm`) 및 볼트원(`PCD Ø76 / Ø32 mm`), 다리-몸통 결합부, 수직 지그(`MGN12H 500 mm`), 상판 `Noah-ModPort`(`40×40 mm M4`), H2D 출력 공차 |
| [icd_electrical_can.md](icd_electrical_can.md) | Track `1A`, `1C`, `3-HW`, `2B/3C-SW`, `6` | `XT30APB(2+2)` 핀맵, `>28.5V` 회생 브레이크 클램프 내장 `5-Branch` PDB, 듀얼 `5V`(`5A+3A`) 전원, `can0~can4` 종단·ESD·Cold-Swap 규칙, Phase 1C 선행 패치 요건 |
| [icd_ros2_interfaces.md](icd_ros2_interfaces.md) | Track `2B/3C-SW`, `4`, `5`, `6-SW` | `REP-103` 좌표계, 커스텀 5-파라미터 `ros2_control` MIT 인터페이스(`stiffness`, `damping`), `mujoco_ros2_control` 플러그인 수식, 패키지별 단일 소유권, TF·토픽 계약 |

## 경계 계약 변경 원칙 (RFC Rule)

1. 각 병렬 트랙 작업자는 자기 담당 디렉터리(`cad/phase1b_actuator/`, `software/ros2_ws/src/noah_locomotion/` 등) 내부 구현을 자유롭게 변경할 수 있으나, **`contracts/`에 정의된 볼트원(PCD), 커넥터 핀맵, CAN ID, 관절명/부호, TF 좌표는 임의로 변경하지 않습니다.**
2. 실측이나 조립 검증 과정에서 경계 치수·인터페이스 수정이 불가피할 경우, 제목에 `[ICD]` 접두어를 붙인 별도 PR로 영향받는 트랙과 먼저 합의한 뒤 `main`에 반영합니다.

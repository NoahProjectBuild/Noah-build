# Noah 마스터 플랜

> 아래 예상 완성도는 현재 확정 사양(`Board1 v1.0` + `5010 360KV` + 1단 유성감속기 + `HTD-3M` 무릎 벨트)을 기준으로 시각화한 목표 형상입니다.

| 12-DOF 4족 본체 예상 완성도 | 액추에이터 1호기 (Phase 1A/1B) 예상 분해도 |
| :---: | :---: |
| ![Noah 12-DOF QDD 4족보행 로봇 예상 완성도](assets/noah_quadruped_concept.png) | ![Noah QDD 액추에이터 모듈 예상 분해도](assets/noah_actuator_exploded.png) |

## 1. 시스템 사양 & 토크 예산 (5010 360KV + QDD)

- 모터: $K_v = 360$ RPM/V → $K_t = 60/(2\pi K_v) \approx 0.0265$ Nm/A (이론값). 실측 시 약 0.023~0.026 Nm/A로 가정.
- 전원: 6S LiPo(25.2V max) 또는 24V SMPS.
- 1단 유성감속기 (링 고정, 선기어 입력, 캐리어 출력): 감속비 $i = 1 + Z_r/Z_s$, 조립 조건 $(Z_s+Z_r)/N_p \in \mathbb{Z}$, $Z_r = Z_s + 2Z_p$

| 안 | 모듈 | $Z_s/Z_p/Z_r$ | 감속비 | 유성기어 수 | 조립 조건 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| A | 1.0 | 12 / 24 / 60 | 6.0:1 | 3 | (12+60)/3 = 24 ✓ |
| B | 0.9 | 12 / 33 / 78 | 7.5:1 | 3 | (12+78)/3 = 30 ✓ |

  인접 유성기어 간섭(피치원 기준 이격)은 Fusion 모델링 단계에서 반드시 재검증합니다.
- 무릎: 고관절 동축 배치 + HTD-3M(9 mm) 타이밍 벨트 1.33~1.5:1 추가 감속 → 총 약 8~11:1. 다리 말단 관성 최소화.
- 피크 토크 추정 (전류 25A, 효율 ≈ 0.88, $K_t \approx 0.025$):

$$\tau_{out} \approx K_t \cdot I \cdot i \cdot \eta$$

  - 힙(6:1): 약 3.3 Nm / 힙(7.5:1): 약 4.1 Nm
  - 무릎(×1.33 추가): 약 4.4 ~ 5.5 Nm
  - 링크 160 mm 기준 발끝 수직력 대략 20~30 N (실측으로 확인 필요, 프린팅 기어 강도가 먼저 한계가 될 수 있음)
- 제어: MIT Mini Cheetah 임피던스 법칙을 액추에이터 온보드에서 실행

$$\tau_{cmd} = K_p (q_{des} - q) + K_d (\dot q_{des} - \dot q) + \tau_{ff}$$

  FOC 루프 10~20 kHz, CAN 1 Mbps 상위 명령 500 Hz~1 kHz.
- 메인 호스트 컨트롤러: **Raspberry Pi 5** (온보드 상위 제어·보행·비전 담당, Linux `socketcan` `1 Mbps`로 12축 `ESP32-S3` 액추에이터 제어; Phase 1C~2 단일/다리 벤치 단계는 PC + `CANable 2.0` 병행, 본체 탑재 시 전용 `5V/5A` 벅 레귤레이터 + IMU 구성).

## 2. Bambu Lab H2D 출력 가이드

- 구조/기어/모터 마운트: `PA6-CF` / `PETG-CF` / `ASA` (모터 발열 60~80°C 고려, 기어에 PLA 금지).
- 서포트: 듀얼 노즐로 전용 서포트 필라멘트 사용 → 베어링 포켓·단턱 품질 확보.
- 발끝 패드: `TPU 95A`.
- 치수 기준(`fusion-cad-guide` 실전 규격):
  - M3 열압 인서트 Ø4.6×5.7 → 보스 홀 Ø4.0 × 7.0 mm + 0.5 mm 모따기, 보스 외경 ≥ Ø8.0
  - M3 관통 Ø3.4, 카운터보어 Ø6.0 × 3.3
  - 베어링 포켓 = 외경 + 0.15 mm, 외륜 단턱 0.8~1.0 mm, 출력축 빠짐 방지 립
  - 평행핀 소켓 = 핀 지름 + 0.06~0.08 mm
- 첫 출력 시 반드시 **공차 테스트 쿠폰**(베어링 포켓, 핀 홀, 인서트 홀)을 먼저 뽑아 보정합니다.

## 3. 로드맵

| 단계 | 목표 | 산출물 | 상태 |
| :--- | :--- | :--- | :---: |
| Phase 0 | 사양 확정·발주 | BOM, 장바구니 | 완료 |
| **Phase 1A** | FOC 드라이버 PCB v1.0 | [HARDWARE_1A_ACTUATOR_PCB.md](HARDWARE_1A_ACTUATOR_PCB.md), [JLCPCB 발주 패키지](../hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md) | **완료 (DRC 0건)** |
| **Phase 1B** | 액추에이터 1호기 기구 CAD | QDD 모듈(Fusion 360), H2D 출력 | 예정 |
| **Phase 1C** | 펌웨어 & PC CAN 벤치 | [FIRMWARE_1C_ACTUATOR.md](FIRMWARE_1C_ACTUATOR.md), [GUIDE_1C](../firmware/actuator_esp32s3/guides/README.md), `grade.ps1` | **골격·채점기·가이드 완료 (`1C-1` 진행 대기)** |
| **Phase 2** | 3-DOF 다리 + 수직 지그 | 백드라이브, IK, 점프 테스트 | 예정 |
| Phase 3 | 4족 조립 | 액추에이터 ×12, 몸통, **Raspberry Pi 5**, 배터리, IMU | 예정 |
| Phase 4 | 보행 | MuJoCo, trot 제어 / RL | 예정 |
| Phase 5 | 비전 자율주행 | **Raspberry Pi 5** + 뎁스 카메라 | 예정 |

CAN 프로토콜(MIT 패킷)을 처음부터 유지하여 Phase 3~5에서 그대로 확장합니다.

## 4. 공동 개발 역할 분담 (게이트마다 사용자 확인 후 진행)

> 프로젝트 전역 에이전트 규칙은 [AGENTS.md](../AGENTS.md) 및 [.agents/rules/co-development.md](../.agents/rules/co-development.md)에 등록되어 있습니다. 오픈소스 기여 트랙은 [ROADMAP.md](ROADMAP.md)와 [CONTRIBUTING.md](../CONTRIBUTING.md)를 참고하며, **새 단계 진입 시 공용 산출물을 `main`에 먼저 푸시한 뒤 로컬 작업 브랜치에 반영**합니다.

| 단계 | 사용자 직접 작업 | Antigravity 역할 |
| :--- | :--- | :--- |
| **1A** EasyEDA FOC 드라이버 | 구성안(A/B) 결정, 회로도 검토·수정, PCB 부품 배치와 전원/게이트 라우팅, JLCPCB 주문 | LCSC 부품 검증, 핀맵/넷리스트 사양, 요청 시 보조 작성, ERC/DRC·켈빈 센싱·열 리뷰 |
| **1B** Fusion 360 액추에이터 1호기 | CadPilot 가이드를 따라 직접 모델링, H2D 출력, 캘리퍼 측정, 조립 | 기어 수식·레시피 생성, 화면 캡처 리뷰, 간섭 검사, PCB↔하우징 정합 |
| **1C** 펌웨어 & 벤치 테스트 | 전원/모터/자석 배선, 캘리브레이션, 게인 튜닝, 손으로 백드라이브 체감 | PlatformIO+SimpleFOC 골격, 단계별 테스트 스크립트(센서→오픈루프→전류센싱→토크 FOC→CAN) |
| **2** 다리 + 지그 | 링크 모델링·출력, 벨트 장력, 2020+MGN12H 지그 조립, 스쿼트/점프 | IK, MuJoCo 트윈, PC 제어 프로그램 |

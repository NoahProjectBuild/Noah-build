# 레고 설명서 0C: 크로스플랫폼 개발환경 세팅 · Phase 1 BOM 발주 점검

목표: `1C` 펌웨어(PlatformIO) · 호스트 CLI(Python `pytest`) · PCB(EasyEDA Pro) · ROS 2/MuJoCo 툴체인을 설치하고, Phase 1/2 부품 BOM을 발주 가능 상태로 최종 점검합니다.

> 상위 레퍼런스: [../BOM_PHASE1_LEG.md](../BOM_PHASE1_LEG.md) · [../MASTER_PLAN.md](../MASTER_PLAN.md) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 환경 설치와 발주 점검만 다루면 PCB/실물 없이도 완료할 수 있습니다.

---

## 0단계: 작업 대상 확인

1. 👉 [../../firmware/actuator_esp32s3/platformio.ini](../../firmware/actuator_esp32s3/platformio.ini) (`pioarduino` + SimpleFOC 의존성 확인)
2. 👉 [BOM_PHASE1_LEG.md](../BOM_PHASE1_LEG.md) §A~C 및 [ORDER_GUIDE_JLCPCB.md](../../hardware/jlcpcb/ORDER_GUIDE_JLCPCB.md)
3. **건드리지 않을 영역**: `platformio.ini`의 플랫폼 URL·`lib_deps`(SimpleFOC `^2.3.5`)는 재현성 검증을 위해 합의 없이 변경 금지

---

## 1단계: 준비물 · 툴체인 상자 & 핵심 원리

| 항목 | 확정 사양 | 용도 / 근거 |
| :--- | :--- | :--- |
| PlatformIO Core | `python -m platformio --version` ≥ 6.x | ESP32-S3 빌드 (`pioarduino` ESP-IDF 5.5 + Arduino-ESP32 3.3.x) |
| C++ 툴체인 (호스트 채점) | Windows: VS 2022 BuildTools (`cl /std:c++17`) | `grade.ps1`의 호스트 테스트 컴파일 |
| Python | 3.10+ (`pytest`) | `software/leg_controller/` 호스트 코덱·가상 액추에이터 테스트 |
| EasyEDA Pro (선택) | Direct Bridge 확장 ([../EASYEDA_AI_AUTOMATION.md](../EASYEDA_AI_AUTOMATION.md)) | `Board1` PCB 설계·DRC 자동화 |
| `CadLearning` (`CadPilot Overlay`, 선택/CAD 입문 권장) | Windows 10/11 + Node.js 20+ + Fusion 360 (`../CadLearning` 클론) | 전 트랙 14모듈(112스텝) 화면 위 CAD 코칭 ([../../cad/cadpilot/README.md](../../cad/cadpilot/README.md)) |
| ROS 2 Jazzy + MuJoCo 3.x (Phase 2+ 선행 설치) | `colcon`, `mujoco` Python bindings | `software/ros2_ws/`, `sim/mujoco/` 트윈 |
| 벤치 PSU | `24 V`, 전류 제한 `0.5~3 A` 가능 실험실 PSU | 1C 브링업 5단계 전류 제한 ([GUIDE_1C7_HARDWARE_BRINGUP.md](../../firmware/actuator_esp32s3/guides/GUIDE_1C7_HARDWARE_BRINGUP.md)) |

1. **재현성 원칙**: 펌웨어 빌드는 반드시 `platformio.ini`에 고정된 플랫폼 URL로 재현됩니다. 로컬 전역 설치가 아닌 `python -m platformio run -d firmware/actuator_esp32s3` 사용 권장.
2. **전류 제한 원칙**: 벤치 PSU는 항상 전류 제한모드(CC)로 설정합니다. `VBUS < 6 V`에서는 펌웨어가 아밍을 차단하지만, 단락 시 MOSFET 보호를 위해 PSU 측 제한이 1차 안전장치입니다.
3. **검산 예시 — MOSFET 발열 예산**: 연속 `10 A` 상전류에서 `5 mΩ` 션트 손실 `I²R = 10² × 0.005 = 0.5 W`/상 — 분산 전해캡 `100~220 µF`와 함께 열 시험(DoD: `< 75 °C`)의 기준값입니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 펌웨어 툴체인 설치 및 빌드 확인

```powershell
python -m pip install platformio
python -m platformio run -d firmware/actuator_esp32s3 -e noah_esp32s3
```

* 첫 빌드는 플랫폼 다운로드 때문에 수 분 걸립니다. `SUCCESS`가 출력되면 툴체인 완료.

### ② 호스트 테스트 환경 확인

```powershell
python -m pip install pytest
.\firmware\actuator_esp32s3\grade.ps1 0
python -m pytest software/leg_controller/tests -v --collect-only
```

* `grade.ps1 0`은 `3/3 PASS`면 OK. `pytest`는 **`TODO(1C-6)` 빈칸 3건이 FAIL로 수집되는 것이 정상 상태**입니다(학습용 빈칸 — [GUIDE_1C6_HOST_BENCH.md](../../firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md) 따라 채우면 PASS).

* **CAD 입문자 빠른 시작 (`CadLearning` 오버레이)**: `https://github.com/srain0626/cadpilot-overlay`를 `../CadLearning`에 클론·빌드(`npm install && npm run build`)한 뒤 아래 명령으로 14모듈(112스텝) 레시피 검증 및 첫 모듈(`env1`)을 바로 띄워 16~22분 단위로 CAD를 익힐 수 있습니다:
  ```powershell
  pytest cad/cadpilot/test_recipes_icd.py -v
  python cad/cadpilot/build_all_recipes.py --track all --sync-cadlearning --launch env1
  ```

### ③ BOM 발주 최종 점검 (Phase 1)

[BOM_PHASE1_LEG.md](../BOM_PHASE1_LEG.md) §B의 LCSC ID 8종(`ESP32-S3-WROOM-1-N8 C2913198`, `DRV8323RSRGZR C545497`, `AON6262E C431185`, 션트 `C728298`, `MT6701CT-ACD-R C3202694`, `SN65HVD230DR C12084`, `XT30APB(2+2)-M C53065086`, `AP2112K-3.3 C51118`)을 JLCPCB 장바구니에 담고:

1. `Extended` 부품 실시간 재고·수수료 재확인 (주문 직전 필수)
2. §A 기구류 수량 확인: **1호기 단품**(`5010 360KV` 후방 샤프트형 1개, `6810-2RS ×1`, `MR105ZZ ×6`)과 **다리 1세트**(`405-3M` 벨트+`20T/30T` 알루미늄 풀리, `MGN12H 500 mm` 지그) 구분 확인
3. 필라멘트 소재: 기어/하우징 `PA6-CF`·`PETG-CF`·`ASA`만 — **`PLA` 금지** (내열 `80 °C` 이상), 발패드 `TPU 95A`

---

## 3단계: 자가 검증 (DoD)

1. 아래 3개 명령이 모두 기대값을 반환하는지 확인합니다:
   ```powershell
   python -m platformio run -d firmware/actuator_esp32s3 -e noah_esp32s3   # -> SUCCESS
   .\firmware\actuator_esp32s3\grade.ps1 0                                 # -> 3/3 PASS
   python -m pytest software/leg_controller/tests -v --collect-only        # -> 3 tests collected
   ```
2. **합격 기준**: 빌드 `SUCCESS` + `grade.ps1 0` **`3/3 PASS`** + BOM §B LCSC 8종 재고 확인 완료.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `grade.ps1`이 `vcvars64.bat not found` | VS BuildTools 미설치 | VS Installer에서 `VC++ 빌드 도구` 설치 (`cl` C++17 지원) |
> | PlatformIO 빌드가 다른 ESP-IDF 버전 사용 | 전역 `pio`와 다른 설치 혼용 | 항상 `python -m platformio`로 실행해 프로젝트 고정 플랫폼 사용 |
> | `pytest` 3건 FAIL | `1C-6` 빈칸 미완성 (정상 초깃값) | [GUIDE_1C6_HOST_BENCH.md](../../firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md) 따라 구현 |
> | JLCPCB 발주 후 `Extended` 부품 품절 통보 | 재고 확인 시점 차이 | 주문 직전 재고 재확인 + BOM §B의 대체 부품(`LR2512-23R005F4 C154688` 등) 활용 |

* **안전 remind**: PSU 전류 제한 없이는 절대 VM(`24 V`)를 인가하지 마세요. 본체 통합(Phase 3) 이후에는 `> 28.5 V` 회생 클램프 내장 PDB(`hardware/pdb_estop_3/`) 사용이 필수입니다. ([../../SECURITY.md](../../SECURITY.md))
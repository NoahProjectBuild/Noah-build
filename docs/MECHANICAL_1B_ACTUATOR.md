# Phase 1B 기구 설계 및 검증 레퍼런스 (`QDD 액추에이터 1호기 v2.3`)

이 문서는 **Noah** 프로젝트 Phase 1B(`7.0:1` 전위 헤링본 QDD 액추에이터 기구)의 아키텍처, [contracts/system_params.yaml](../contracts/system_params.yaml) 연계 제원, 통합 Z축 스택업 예산, ISO 21771 기어 설계 수식·안전 인터록, 그리고 단계별 검증 기준(DoD)을 정리한 Tier 1 기술 레퍼런스입니다.

> 단계별 실습 가이드(레고 설명서): [../cad/phase1b_actuator/guides/README.md](../cad/phase1b_actuator/guides/README.md) · 경계 계약: [../contracts/icd_mechanical.md](../contracts/icd_mechanical.md) (`§1 ICD-ACT-1B`) · Fusion 360 파라메트릭 스크립트: [../cad/phase1b_actuator/scripts/generate_noah_herringbone_gears.py](../cad/phase1b_actuator/scripts/generate_noah_herringbone_gears.py)

---

## 1. 시스템 개요 및 확정 제원

| 항목 | 확정 사양 | 비고 / ICD 근거 |
| :--- | :--- | :--- |
| 외곽 엔벨로프 | **`Ø85.0 mm × 68.0 mm`** (`Z ∈ [0.0, +68.0]`, 출력 파일럿 보스 `+2.0 mm` 돌출 → **`Z_max = +70.0 mm`**) | `icd_mechanical.md` §1.1 |
| 원점 정의 | 후면 커버 장착 기준면 `Z = 0.0 mm`, 출력축 회전 중심 `(X = 0, Y = 0)`, 출력 방향 `+Z` | `icd_mechanical.md` §1.1 |
| 단품 질량 상한 | **`≤ 305 g`** (고정부 약 `215 g` + 회전부 약 `90 g`), $J_{\text{rotor}} \approx 2.8 \times 10^{-5}\text{ kg}\cdot\text{m}^2$ | `system_params.yaml` `actuator_unit_max: 0.305` |
| 모터 | 후방 돌출 샤프트형 `5010 360KV` (`K_t = 0.025 Nm/A`, 연속 `10 A` / 피크 `25 A`, `7PP`) | `system_params.yaml` `actuator_qdd` |
| 감속기 | **`7.0:1` 전위 헤링본 1단 유성** (`12 / 30 / 72`, $\eta_p = 0.88$, $b = 5+5\text{ mm}$) | `system_params.yaml` `planetary_gear` |
| 스테이터 & 링 체결 | `6× M3 @ PCD Ø76.0 mm` (`0°+60°k`) + 상/하 2분할 링기어 하우징 | `icd_mechanical.md` §1.2 |
| 출력 플랜지 | `6× M3 @ PCD Ø32.0 mm` (`30° + 60°k` 위상) + `Ø20.0 × 2.0 mm` 파일럿 보스 (`-0.02/-0.08`) | `icd_mechanical.md` §1.2 |
| 캐리어 핀 PCD | `3× Ø5 × 16 mm` 평행핀 @ **`PCD Ø38.24 mm`** ($2a' = 38.25\text{ mm}$, `0°/120°/240°`) | `icd_mechanical.md` §1.2 |
| 관절 성능 스펙 | 연속 **`1.54 Nm`** / 피크 **`3.85 Nm`** / 무부하 최대 속도 **`118.9 rad/s`** (`Hip_AA`/`Hip_FE`) | `system_params.yaml` `joints_per_leg` |
| 소재 규격 | 기어·하우징 **`PA6-CF` / `PETG-CF` / `ASA` 전용**, **`PLA` 절대 금지** | `icd_mechanical.md` §4 |

---

## 2. 아키텍처, 동력 흐름 및 Z축 스택업 예산

### 2.1 동력 및 신호 흐름

```mermaid
flowchart LR
    M["5010 360KV 모터 (후방 돌출 샤프트)"] --> S["썬기어 12T (D컷+M3 세트스크류)"]
    S --> P["유성기어 30T x3 (MR105ZZ x2/기어)"]
    P --> C["더블시어 유성 캐리어 (3x D5 핀 @ PCD 38.24)"]
    P --> R["링기어 72T (Z=+46.0 기준 상/하 2분할)"]
    C --> H["출력 허브 (6708-2RS x2 예압 + D47.0 이탈방지 립)"]
    H --> F["출력 플랜지 (6x M3 @ PCD 32 + D20x2 파일럿 보스)"]
    B["Board1 v1.0 (4x M3 @ +-16.263, Z=+12.0..+13.6)"] -.->|"U4 MT6701 <-> 자석 D6x2.5 (에어갭 0.80 mm)"| M
```

* **동력 경로**: 모터 샤프트 → 썬기어(`12T`) → 유성기어(`30T` ×3) → 더블시어 캐리어(`3× Ø5` 핀) → 출력 허브/플랜지. 고정측 링기어(`72T`)는 스테이터 하우징과 `6× M3 @ PCD Ø76.0 mm`로 직결되어 반력 경로를 닫습니다.
* **분해·조립 경로**: 헤링본(더블 헬리컬) 치형은 축방향 삽입 조립이 불가능하므로, V자 치형 정점인 **`Z = +46.0 mm`** 평면에서 링기어 하우징을 **하부(`Ring_Lower`, `Z = +38..+46`)**와 **상부(`Ring_Upper`, `Z = +46..+54`)**로 2분할해 조립합니다.

### 2.2 통합 Z축 스택업 예산 (`Z = 0.0 mm → +70.0 mm`)

| Z 구간 (`mm`) | 서브어셈블리 / 부품 | 세부 치수 및 축방향 구속 설계 | 기준 파일 / 비고 |
| :---: | :--- | :--- | :--- |
| **`0.0 .. +18.0`** | **후면 PCB 커버** | 후면 벽두께 `2.5 mm` (`Z = 0.0..+2.5`), `CN1/CN2` 포켓 `Z ∈ [2.0, 16.0]`, `-X` 측면 `USBC1` 접근 슬롯 `12 × 7 mm`, `Board1 v1.0` 스탠드오프(`4× M3 @ (±16.263, ±16.263) mm`), PCB 두께 `1.6 mm` (**`Z = +12.0..+13.6`**), `U4 MT6701` 상면 `Z ≈ +15.1 mm`, 자석(`Ø6×2.5`) **`Z = +15.9..+18.4 mm`** → **공칭 에어갭 `0.80 mm`** | `rear_pcb_cover.step` (`1B-4`) |
| **`+18.0 .. +38.0`** | **모터 스테이터 하우징** | 격벽 두께 `4.0 mm` (`Z = +18.0..+22.0`), `5010 360KV` 스테이터 및 로터 벨 안착 구간 `Z = +22.0..+37.5 mm` (`4× M3 @ PCD Ø30.0 / 25×19 mm`) | `motor_housing.step` (`1B-1`) |
| **`+37.0 .. +41.0`** | **썬기어 하부 클램핑 칼라** | `Sun 12T` 하부 일체형 칼라(`Ø13.0 × 4.0 mm`), `Ø5.0` 샤프트 D컷 플랫 + 반경방향 `M3` 무두볼트(Set-Screw) 고정 | `sun_12t.step` (`1B-2`) |
| **`+38.0 .. +54.0`** | **2분할 헤링본 링기어 하우징** | `Ring_Lower` **`Z = +38.0..+46.0 mm`**, `Ring_Upper` **`Z = +46.0..+54.0 mm`** (V자 정점 `Z = +46.0 mm` 분할, `2× Ø2.0 mm` 위치결정 핀 + `6× M3 @ PCD Ø76.0 mm`). 유효 치폭 구간 **`Z = +41.0..+51.0 mm`** (`5.0 + 5.0 = 10.0 mm`). `Planet 30T` 내부: `MR105ZZ` (`+41..+45`) + 중앙 `Ø8.4 × 2.0 mm` 외륜 단턱 (`+45..+47`) + `MR105ZZ` (`+47..+51`) | `ring_72t_lower/upper.step`, `planet_30t.step` (`1B-2`) |
| **`+54.0 .. +68.0`** (`+70.0`) | **출력 베어링 캡 & 더블시어 캐리어/허브** | 더블시어 캐리어(`3× Ø5 × 16 mm` 핀 @ `PCD Ø38.24`, `0°/120°/240°`) + **`6708-2RS ×2`** (`Z = +54.5..+67.5 mm`, 내·외륜 `1.0 mm` 예압 스페이서 포함) + 전면 **이탈방지 리테이닝 립(`Ø47.0 mm`, `Z = +67.5..+68.0`)** + 출력 허브(`6× M3 @ PCD Ø32.0`, `30°+60°k` + `Ø20.0 × 2.0 mm` 파일럿 보스 → **`Z_max = +70.0 mm`**) | `carrier_output_hub.step`, `output_cap.step` (`1B-3`) |

---

## 3. 핵심 설계 수식 및 파라미터

### 3.1 기어 치수 계통 (`ISO 21771` 축직각 vs 법선 계)

헤링본 치형은 축직각(Transverse) 모듈 $m_t = 0.90\text{ mm}$를 기준으로 법선(Normal) 치형과 헬릭스각 $\beta = 22^\circ$가 다음 관계로 연결됩니다:

$$m_n = m_t \cos\beta = 0.90 \times \cos 22^\circ = \mathbf{0.8345\text{ mm}}, \qquad \alpha_t = \arctan\!\left(\frac{\tan\alpha_n}{\cos\beta}\right) = \arctan\!\left(\frac{\tan 20^\circ}{\cos 22^\circ}\right) = \mathbf{21.433^\circ}$$

`5.0 mm` 반치폭(Half-face, $b/2 = 5.0\text{ mm}$) 당 비틀림각 $\Delta\theta_{5\text{mm}}$는 피치원 지름 $d = m_t Z$에 반비례하며, **외접 쌍(`Sun ↔ Planet`)은 반대 헬릭스 방향, 내접 쌍(`Planet ↔ Ring`)은 동일 헬릭스 방향**을 가져야 공액 접촉이 성립합니다:

$$\Delta\theta_{5\text{mm}} = \pm \frac{2 \cdot (b/2) \cdot \tan\beta}{d} \cdot \frac{180^\circ}{\pi}$$

| 기어 | 잇수 $Z$ | 피치원 $d = m_t Z$ | 기초원 $d_b = d\cos\alpha_t$ | 이끝원 $d_a$ | 이뿌리원 $d_f$ | 법선/축직각 전위 $(x_n / x_t)$ | `5 mm` 반치폭 회전각 (헬릭스 방향) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **썬 (`Sun`)** | 12 | `10.800 mm` | `10.053 mm` | `12.936 mm` | `9.181 mm` | $+0.28 / +0.3020$ | **`+21.434°`** (반시계, R-hand) |
| **유성 (`Planet ×3`)** | 30 | `27.000 mm` | `25.133 mm` | `28.669 mm` | `24.914 mm` | $0.00 / 0.0000$ | **`-8.574°`** (시계, L-hand — 썬과 반대) |
| **링 (`Ring`, 내치)** | 72 | `64.800 mm` | `60.319 mm` | `63.598 mm` | `67.354 mm` *(출력 공차 반영 `Ø67.52`)* | $+0.28 / +0.3020$ | **`-3.572°`** (시계, L-hand — **유성과 동일**) |

> [!IMPORTANT]
> **헬릭스 방향 규칙 (Helix Hand Rule)**:
> 1. **외접 (`Sun ↔ Planet`)**: 치형 회전각 부호가 **반대**(`+21.434°` vs `-8.574°`, 비례비 $30/12 = 2.5$).
> 2. **내접 (`Planet ↔ Ring`)**: 유성기어가 링기어 내부에서 맞물리므로 치형 회전각 부호가 **동일**(`-8.574°` vs `-3.572°`, 비례비 $72/30 = 2.4$). 이 부호가 반대로 모델링되면 하부/상부 출력물 조립 시 치면이 교차 간섭합니다.

### 3.2 감속비 · 조립 조건 · 유효 중심거리 · 인접 유성 간섭

$$i = 1 + \frac{Z_r}{Z_s} = 1 + \frac{72}{12} = \mathbf{7.0}, \qquad \frac{Z_s + Z_r}{N_{\text{planet}}} = \frac{12 + 72}{3} = 28 \in \mathbb{Z} \;(\text{3등분 조립 조건 만족})$$

썬기어 잇수 $Z_s = 12$는 헬리컬 최소 언더컷 한계 잇수($Z_{\min,\text{helical}} \approx 13.89$) 미만이므로 법선 전위 $x_{n,s} = +0.28$을 부여합니다. 이때 작동 압력각 $\alpha_{wt}$와 유효 중심거리 $a'$는 다음과 같습니다:

$$\text{inv}\,\alpha_{wt} = \text{inv}\,\alpha_t + \frac{2(x_{n,s}+x_{n,p})\tan\alpha_n}{Z_s+Z_p} = 0.018483 + \frac{2(0.28+0)\tan 20^\circ}{12+30} = 0.023336 \Rightarrow \alpha_{wt} = \mathbf{23.09^\circ}$$

$$a' = a_{\text{std}}\,\frac{\cos\alpha_t}{\cos\alpha_{wt}} = 18.90 \times \frac{\cos 21.433^\circ}{\cos 23.091^\circ} = \mathbf{19.125\text{ mm}} \;\;(\text{설계 기준 } a' = 19.12\text{ mm},\; \text{캐리어 핀 PCD } \mathbf{\varnothing 38.24\text{ mm}})$$

* **동축 조건 (Coaxiality)**: $Z_s + Z_p = 42$ 이고 $Z_r - Z_p = 42$ 로 동일하며, $x_{n,s} + x_{n,p} = +0.28$ 과 $x_{n,r} - x_{n,p} = +0.28$ 이 일치하므로 **썬–유성 중심거리($19.125\text{ mm}$)와 유성–링 중심거리($19.125\text{ mm}$)가 수학적으로 완벽히 동축**을 이룹니다.
* **인접 유성기어 이끝 간섭 여유**: 3개 유성기어 중심 간 직선 거리는 $\sqrt{3}\,a' = \sqrt{3}\times 19.125 = \mathbf{33.13\text{ mm}}$ 이고 유성 이끝원 직경 $d_{a,p} = \mathbf{28.67\text{ mm}}$ 이므로, 인접 이끝 간 여유는 $33.13 - 28.67 = \mathbf{4.46\text{ mm}}$로 충분합니다.

### 3.3 볼트원 간섭 & 벽두께 검증 (`ICD-ACT-1B` §1.2)

| 검증 항목 | 계산식 | 결과 및 판정 |
| :--- | :--- | :--- |
| 링기어 이뿌리 반경 | 이론 `Ø67.354 / 2 = 33.68 mm` (출력 반경 클리어런스 포함 `Ø67.52 / 2`) | **`33.76 mm`** |
| 스테이터 볼트(`PCD Ø76`) 내측 끝 반경 | $76.0/2 - 3.4/2 = 38.00 - 1.70$ | **`36.30 mm`** |
| **링–볼트홀 실체 살두께** | $36.30 - 33.76$ (이론치 기준 $36.30 - 33.68 = 2.62\text{ mm}$) | **`2.54 mm` 확보** ✔ |
| 출력 플랜지(`PCD Ø32`) 위상 이격 | 핀 반경 `19.12 mm` vs `PCD Ø32`(`16.0 mm`) 헤드 간섭 회피 | **`30° + 60°k`** 위상 + 단차 ✔ |
| `Board1 v1.0` 실물 마운트 홀 | 대각 대칭 `4× M3` 스탠드오프 (`Ø46.0 mm` 원상 $45^\circ + 90^\circ k$) | **`(±16.263, ±16.263) mm`** ✔ |

### 3.4 토크 · 속도 · 반사 관성 · 질량 예산

$$\tau_{\text{out}} = K_t \cdot I \cdot i \cdot \eta_p = 0.025 \times \begin{cases} 10\text{ A} \\ 25\text{ A} \end{cases} \times 7.0 \times 0.88 = \begin{cases} \mathbf{1.54\text{ Nm}} \;(\text{연속}) \\ \mathbf{3.85\text{ Nm}} \;(\text{피크}) \end{cases}$$

$$J_{\text{reflected}} = J_{\text{rotor}} \cdot i^2 = 2.8\times 10^{-5} \times 7.0^2 = \mathbf{0.00137\text{ kg}\cdot\text{m}^2}\;(\text{Hip}), \qquad \omega_{\max} = \frac{360 \times 24 \times 0.92 \times 2\pi / 60}{7.0} = \mathbf{118.9\text{ rad/s}}$$

| 구분 | 구성 부품 | 예상 질량 (`g`) | 비고 |
| :--- | :--- | :---: | :--- |
| **고정부 (~215 g)** | `5010 360KV` 스테이터·벨, `Board1 v1.0` PCB, 후면 커버, 스테이터 하우징, 2분할 링기어, 전면 캡, `M3` 볼트/인서트 | `~215 g` | `5010` 모터 단품 ~`100 g` 포함 |
| **회전부 (~90 g)** | `Sun 12T`, `Planet 30T ×3`, `MR105ZZ ×6`, `Ø5×16 mm` 핀 ×3, 더블시어 캐리어, `6708-2RS ×2`, 출력 허브 | `~90 g` | 썬+로터 관성 $2.8\times10^{-5}\text{ kg}\cdot\text{m}^2$ |
| **단품 합계** | **`system_params.yaml` `actuator_unit_max: 0.305 kg`** | **`≤ 305 g`** | **예산 준수** ✔ |

### 3.5 베어링 예압 및 이탈 방지 스택업

| 어셈블리 | 베어링 및 스페이서 구성 | 축방향 구속 및 이탈 방지 원리 |
| :--- | :--- | :--- |
| **유성기어 내부** | `MR105ZZ (5×10×4) ×2` + 중앙 **`2.0 mm` `Ø8.4` 외륜 지지 단턱** + 캐리어 양측 **`Ø6.6 × 0.5 mm` 내륜 트러스트 보스** | `4 + 2 + 4 = 10.0 mm` = 치폭 $b$. 내·외륜 간섭 없이 유성기어 축방향 유격 `0` 구속 |
| **출력 허브** | **`6708-2RS (40×50×6) ×2`** (`Z = +54.5..+67.5`) + 내·외륜 **`1.0 mm` 예압 스페이서** + 전면 **`Ø47.0 mm` 이탈방지 리테이닝 립** (`Z = +67.5..+68.0`) | 배압(Back-to-back) 예압으로 모멘트 강성 확보 및 전면 립으로 외륜 축방향 이탈 원천 차단 |

---

## 4. 절대 불변 안전 수칙 및 인터록

> [!CAUTION]
> * **소재 금지**: 기어·모터 마운트에 `PLA` 사용을 절대 금지합니다 — 모터 발열(`60~80 °C`) 및 부하 시 크립 변형으로 백래시와 엔코더 에어갭이 즉시 무너집니다(`PA6-CF`/`PETG-CF`/`ASA` 전용).
> * **링기어 이뿌리 관통 금지**: 스테이터 볼트홀(`PCD Ø76`)이 링기어 이뿌리(`Ø67.52 mm`)를 관통하면 치형이 파괴됩니다. `2.54 mm` 실체 살두께는 모든 수정 시 재검증해야 합니다.
> * **`MT6701` 에어갭 `0.8 ± 0.3 mm`**: 자석(`Z = +15.9..+18.4 mm`)과 센서 상면(`Z ≈ +15.1 mm`) 간격을 조립 후 심(shim)/단턱으로 반드시 구속하세요. 갭 이탈 시 각도 유실 → 전류 스파이크·제어 발산이 발생합니다.
> * **외곽 엔벨로프 위반 금지**: `CN1/CN2` 커넥터(`Z ∈ [2.0, 16.0]`)가 `Ø85.0 mm` 반경 밖으로 돌출하면 몸통 격벽과 간섭합니다 — 90° 피그테일 포켓을 유지하세요.
> * **고출력 구동 전제 조건**: 기어 검수(백래시 `≤ 0.5°`, 역구동 마찰 `≤ 0.25 Nm`) 통과 전 고토크 FOC 구동을 금지하며, 펌웨어 안전 인터록(`VBUS < 6 V` 아밍 차단, `200 ms` 워치독)은 [FIRMWARE_1C_ACTUATOR.md](FIRMWARE_1C_ACTUATOR.md)를 준용합니다.

---

## 5. 단계별 검증 절차 (Bring-up / DoD)

| 단계 | 가이드 / 스크립트 | 검증 명령 또는 계측 방법 | 합격 기준 (Pass Criteria) |
| :--- | :--- | :--- | :--- |
| **`1B-1`** | [GUIDE_1B1_MOTOR_AND_COUPON.md](../cad/phase1b_actuator/guides/GUIDE_1B1_MOTOR_AND_COUPON.md) | 공차 쿠폰 실측 (캘리퍼 `0.01 mm`), 베어링 압입 손감 | `MR105ZZ`/`6708-2RS` 유격/크랙 없음, `Ø5` 핀 손압입·`M3` 인서트 직각 고정 |
| **`1B-2`** | [GUIDE_1B2_HERRINGBONE_GEAR.md](../cad/phase1b_actuator/guides/GUIDE_1B2_HERRINGBONE_GEAR.md)<br/>[generate_noah_herringbone_gears.py](../cad/phase1b_actuator/scripts/generate_noah_herringbone_gears.py) | `python cad/phase1b_actuator/scripts/generate_noah_herringbone_gears.py --verify`<br/>CAD 간섭 검사 + 헤링본 치형 출력 시험 | `a' = 19.125 mm`, 인접 유성 간섭 여유 `4.46 mm`, `PCD Ø76` 살두께 `≥ 2.54 mm`, 3유성 동시 원활 회전 |
| **`1B-3`** | [GUIDE_1B3_CARRIER_AND_HUB.md](../cad/phase1b_actuator/guides/GUIDE_1B3_CARRIER_AND_HUB.md) | 핀-볼트 간섭 검사, 다이얼 게이지 축방향 유격 측정 | 핀(`Ø38.24`, `0°/120°/240°`) ↔ `PCD Ø32`(`30°+60°k`) 간섭 `0건`, 출력축 유격 `0` |
| **`1B-4`** | [GUIDE_1B4_PCB_COVER_AND_QA.md](../cad/phase1b_actuator/guides/GUIDE_1B4_PCB_COVER_AND_QA.md) | 전자저울(`0.01 g`), 토크 게이지, 필러 게이지, 피그테일 조립 | 외곽 `≤ Ø85.0 × 68.0 mm` (`+2.0` 보스), 질량 `≤ 305 g`, 역구동 `≤ 0.25 Nm`, 백래시 `≤ 0.5°`, 에어갭 `0.8 ± 0.3 mm` |

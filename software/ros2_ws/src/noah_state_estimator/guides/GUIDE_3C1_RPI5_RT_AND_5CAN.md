# 레고 설명서 3C-1: RPi 5 `PREEMPT_RT` OS + `can0~can4` 5채널 `1 Mbps` 버스 구성

목표: **Raspberry Pi 5 (`Ubuntu 24.04` + `PREEMPT_RT`)** 에 `MCP2518FD` SPI/PCIe HAT 또는 USB 2.0 HS 멀티채널 CAN으로 `can0~can4` 버스를 구성하고, 12축 동시 `1 kHz` 지터 `< 0.25 ms`를 달성합니다.

> 상위 계약: [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) (`§3` 호스트 어댑터) · [../../../../../contracts/icd_ros2_interfaces.md](../../../../../contracts/icd_ros2_interfaces.md) · 트랙 목차: [README.md](README.md)
> **Zero-Wait**: 12축 실물 로봇 조립 전에도 `RPi 5` + `MCP2518FD` 루프백 또는 `vcan0~4` 환경에서 `cyclictest` 및 udev/CAN 버스 구성을 먼저 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md)** `§3` — SPI/PCIe HAT 권장 근거 (USB Full-Speed 허브 지터 회피)
2. 👉 **[README.md](README.md)** — 채널 매핑 `can0(FL) / can1(FR) / can2(RL) / can3(RR) / can4(AUX)`
3. 대상: RPi 5 OS 이미지 + `noah_hardware` CAN 설정

---

## 1단계: 핵심 원리 3가지 — RT 커널 · 버스 매핑 · 지터 측정

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| OS | `Ubuntu 24.04` + 커스텀 `PREEMPT_RT` 커널 | `1 kHz` 제어 루프 결정성 |
| CAN 어댑터 | `MCP2518FD` SPI/PCIe HAT 또는 USB 2.0 HS 멀티채널 | 버스 점유 `0.228~0.276 ms`/축 여유 |
| 채널 매핑 | `can0=FL(0x01~03)`, `can1=FR(0x04~06)`, `can2=RL(0x07~09)`, `can3=RR(0x0A~0C)`, `can4=AUX(1..15)` | ICD 토폴로지 |
| 종단 규칙 | bus 양 끝만 `120 Ω` ON — 말단 무릎 보드(`0x03/0x06/0x09/0x0C`) `R17` ON | 반사 방지 |
| RMW | `rmw_cyclonedds_cpp` | DDS QoS·지연 특성 |

1. **PREEMPT_RT 원리**: 기본 커널은 커널 영역에서 수 ms 단위로 양보하며 스케줄됩니다 — `1 kHz` 루프에서 이 양보가 지터로 그대로 드러납니다. RT 패치는 모든 인터럽트 스레드를 우선순위로 올려 최악성 지연을 수백 µs 수준으로 낮춥니다.
2. **어댑터 선택 원리**: USB Full-Speed 허브는 SOF(1 ms) 동기 지터가 누적되어 `1 kHz` 다축 동시 수신에서 프레임이 밀립니다 — SPI/PCIe HAT는 이 경로를 제거합니다.
3. **udev 고정 원리**: USB 어댑터는 재부팅 시 `canN` 번호가 뒤바뀝니다 — `/etc/systemd/network` 또는 udev 규칙으로 MAC/시리얼 기반 이름을 고정해야 다리 매핑이 어긋나지 않습니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① RT 커널 설치

1. `Ubuntu 24.04` 서버 이미지 플래시 → `rpi-rt` 커널 설치 스크립트 실행
2. `uname -a`에 `PREEMPT_RT` 확인 → 부팅 옵션(`isolcpus`, `irqaffinity`) 설정

### ② CAN 버스 구성

1. HAT/USB 어댑터 연결 → `ip link`로 인터페이스 확인
2. 각 버스 `1 Mbps` + 종단 설정: `sudo ip link set can0 up type can bitrate 1000000`
3. udev 규칙으로 `can0~can4` 이름 고정 → 재부팅 후 동일 이름 확인

### ③ 지터 측정

```bash
# RT 지터 기본 측정
cyclictest -m -p 90 -i 1000 -l 10000
# 12축 동시 수신 후 can0~can3 프레임 도착 간격 히스토그램 확인
```

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): `can0~can3` 12축 동시 `1 kHz` 지터 **`< 0.25 ms`**, `can4` 종단/루프백 정상.
2. 검산 문제: 버스 점유가 축당 `0.276 ms`(최악)라면 12축 4버스는 각 버스에 얼마만큼 잡히는가? → 버스가 3축씩 분리되어 있으므로 버스당 `3 × 0.276 = 0.828 ms` — `1 ms` 주기에서 대부분 여유, `can4`(AUX)는 별도 대역 확인.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 재부팅 후 CAN 번호 변경 | udev 미고정 | MAC/시리얼 기반 이름 고정 규칙 추가 |
> | 다축 동시 수신 시 프레임 밀림 | USB Full-Speed 허브 지터 | SPI/PCIe HAT로 교체 |
> | 지터 초과 | RT 커널 미적용 | `PREEMPT_RT` 커널 확인 + `isolcpus` 설정 |
> | 무릎 보드만 통신 오류 | 종단 중복/누락 | 말단 `R17` ON, 중앙 보드 OFF 재확인 |
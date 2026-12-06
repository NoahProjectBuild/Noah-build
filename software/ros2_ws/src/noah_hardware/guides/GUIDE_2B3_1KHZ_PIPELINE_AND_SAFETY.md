# 레고 설명서 2B-3: `1 kHz` 파이프라인 전송 · 특수 프레임 전환 · `200 ms` 워치독

목표: 3축 TX를 **연속 파이프라인 전송 후 RX 수거**(`0.68~0.83 ms`)하는 SocketCAN 버스를 구현하고, `0xFC/0xFD/0xFE/0xFB` 상태 전환과 `200 ms` 워치독·폴트 핸들링으로 **지터 `< 0.25 ms` · 손실 `< 0.05%`** 게이트를 통과합니다.

> 상위 레퍼런스: [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) (`§3~4`) · 패키지 목차: [README.md](README.md)
> **Zero-Wait**: 선행 산출물 [GUIDE_2B1_VCAN_MOCK_DAEMON.md](GUIDE_2B1_VCAN_MOCK_DAEMON.md) + [GUIDE_2B2_SYSTEM_INTERFACE_5PARAM.md](GUIDE_2B2_SYSTEM_INTERFACE_5PARAM.md) 기반 `vcan0~4` 환경에서 실물 보드 없이 파이프라인과 워치독 로직을 검증합니다.

---

## 0단계: 파일 열기

1. 👉 **[icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md)** — 버스 점유율 계산(`1 Mbps`, 8B 왕복 `0.228~0.276 ms`/축, 3축 합계 `0.684~0.828 ms`), 특수 프레임 정의
2. 👉 대상 모듈: `src/socketcan_bus.cpp` · 상태 전환은 `NoahCanHardware` 연동
3. **불변식**: 워치독 `200 ms`, 패시브 댐핑 `200 ms` 후 디폴드 — 임의 변경 금지 ([SECURITY.md](../../../../../SECURITY.md))

---

## 1단계: 핵심 원리 3가지 — 파이프라인 · 상태 전이 · 워치독

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 전송 패턴 | 3축 TX 프레임(`0x00N`) **3개 연속 전송** → RX 3개 수거 | 버스 점유 `0.684~0.828 ms` < `1 ms` 주기 |
| 특수 프레임 | `0xFC` Arm · `0xFD` Disarm · `0xFE` Zero · `0xFB` Clear Faults | 전이 시 브로드캐스트(또는 버스별 순차) |
| 워치독 | 명령 단절 `200 ms` → `kPassiveDamp` → `200 ms` 후 `kDisarmed` | 펌웨어 `SafetySupervisor`와 동일 규칙 |
| 지터 게이트 | `1 kHz` 루프 실행 간격 **`< 0.25 ms`** (표준 deviation) | `colcon test` 타이머 측정 |
| 손실 게이트 | 10분 스트림 유실 **`< 0.05%`** (`≤ 30` 프레임) | 펌웨어 DoD와 동일 기준 |

1. **파이프라인 원리**: TX 1개→RX 대기→TX 다음 축의 순차 방식은 RX 왕복 지연(`≈ 0.25 ms`+)을 3배로 누적시킵니다. 3개를 **버퍼에 넣고 먼저 모두 내보낸 뒤** RX를 비우면 버스 대역이 연속 사용되어 지터가 분산됩니다 — 이게 `0.68~0.83 ms` 예산이 가능한 이유입니다.
2. **상태 전이 순서**: Arm(`0xFC`)은 `kp=0, kd=0.35` + Bumpless 초기화 **후**에 보냅니다. Disarm(`0xFD`)은 `kd`를 유지한 채 토크만 0으로 — 급격한 강성이 남지 않게 하는 순서입니다.
3. **워치독 검증 원리**: 데몬을 `250 ms` 주기로 종료(kill)하면 호스트는 `200 ms` 내 디폴드로 전이해야 합니다. 이 타이밍은 데몬 종료 시점과 `candump` 타임스탬프로 교차 검증합니다.

---

## 2단계: 순서대로 직접 따라 해보기

### ① 버퍼드 TX → RX 수거 루프 (스켈레톤)

```cpp
// src/socketcan_bus.cpp (핵심 로직만)
void SocketCanBus::run_cycle() {
  // 1) 버스별 3축 명령을 can_msg_buf_에 push (ID = node_id, 8B MIT)
  for (int node : bus_nodes_[bus_id_]) {
    can_frame f = make_mit_frame(node, cmd_for(node));
    write(bus_sock_[bus_id_], &f, sizeof(f));   // non-blocking, 3개 연속
  }
  // 2) RX 수거: read() 루프 → 노드별 최신 상태에 덮어쓰기
  can_frame rx;
  while (read(bus_sock_[bus_id_], &rx, sizeof(rx)) == sizeof(rx)) {
    store_state(rx.can_id, rx.data);            // 0x100+node → 해당 축
  }
  // 3) watchdog_tick: 마지막 커맨드 수신 시각 기록, 200 ms 검사
}
```

### ② 특수 프레임 전환 테스트

```bash
# Node 1 (0x001) 대상 Arm -> Zero -> Clear Faults -> Disarm 특수 프레임 시퀀스:
cansend vcan0 001#FFFFFFFFFFFFFFFC   # Enter Motor Mode (Arm)
cansend vcan0 001#FFFFFFFFFFFFFFFE   # Zero Position
cansend vcan0 001#FFFFFFFFFFFFFFFB   # Clear Faults
cansend vcan0 001#FFFFFFFFFFFFFFFD   # Exit Motor Mode (Disarm)
candump vcan0                        # 0x101 응답의 fault nibble 전이 확인
```

### ③ 지터 · 손실 계측

```bash
# 10분 스트림 후 candump 통계:
candump -t e vcan0,0:100+ | awk '{print $1}' | ... # 타임스탬프 diff 분포
# 또는 테스트 코드에서 std::chrono steady_clock deviation 측정:
#   mean(1 ms 주기) 기준 |dev| < 0.25 ms, 10분 손실 <= 30 프레임
```

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일):
   * `1 kHz` 루프 지터 **`< 0.25 ms`**
   * 프레임 손실 **`< 0.05%`** (10분 스트림)
   * 폴트 전파 테스트: 데몬 kill → **`200 ms` 내** 디폴드 전이 + `fault_code` 갱신
2. 검산 문제: 3축 파이프라인이 `1 ms` 주기에 모자라는 조건은? → 3×`0.276` = `0.828 ms` + OS 지터가 예산 초과 시 `can0`버스 분리를 재검토 (ICD `can_topology` 유지).

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | 지터 `> 0.25 ms` | TX-RX 교차 대기에 블록킹 | ①의 push-all-first 패턴 확인, 자기 송신 에코 차단을 위해 `CAN_RAW_RECV_OWN_MSGS = 0` 유지 |
> | 손실 게이트 실패 | RX 버퍼 오버플로 | 소켓 `SO_RCVBUF` 확대(`≥ 1 MB`), 수거 루프를 매 사이클 전수 소진 |
> | Arm 직후 발작 | 전이 순서 역행 | Bumpless 초기화 후 `0xFC` 전송 (2B-2 ①) |
> | 워치독 미동작 | 데몬 종료만 하고 타이머 미확인 | `candump -t e` 타임스탬프로 전이 시점 교차 검증 |
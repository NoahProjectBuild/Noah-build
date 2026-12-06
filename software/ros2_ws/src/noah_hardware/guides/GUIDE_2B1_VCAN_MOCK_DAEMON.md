# 레고 설명서 2B-1: `vcan0~vcan4` 멀티노드 가상 응답 데몬 (실물 보드 없는 CI 검증)

목표: Linux SocketCAN `vcan0~vcan4` 가상 버스를 띄우고, MIT 8-바이트 CAN 프레임을 응답하는 **독립 모의 데몬**을 만들어 실물 `Board1` 없이 `noah_hardware` 12+축 왕복 테스트와 CI 검증을 통과시킵니다.

> 상위 레퍼런스: [../../../../../contracts/icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md) · 패키지 목차: [README.md](README.md)
> **Zero-Wait**: 이 가이드가 `Track 2B`의 출발점입니다 — 데몬이 있어야 `2B-2`/`2B-3`와 `Track 2C` 전체를 실물 없이 검증할 수 있습니다.

---

## 0단계: 파일 열기

1. 👉 **[icd_electrical_can.md](../../../../../contracts/icd_electrical_can.md)** — `tx_id = node_id`, `rx_id = 0x100 + node_id`, 특수 프레임(`0xFC/0xFD/0xFE/0xFB`)
2. 👉 학습용 참고: [../../../../leg_controller/mit_can.py](../../../../leg_controller/mit_can.py) — 코덱 원리 이해용. **단, ROS 2 패키지는 이 파일에 런타임 의존 금지** ([../../../../../AGENTS.md](../../../../../AGENTS.md) 스타터 키트 분리)
3. 대상 위치: `noah_hardware/test/` 아래 데몬 스크립트/노드 (패키지 단독 소유)

---

## 1단계: 핵심 원리 3가지 — `vcan` · 프레임 레이아웃 · 다중 버스

| 항목 | 확정 값 | 근거 |
| :--- | :--- | :--- |
| 가상 버스 | `vcan0 ~ vcan4` (5개) | `can0~3` = 다리 4본(각 3축), `can4` = `ModPort` AUX |
| 명령 프레임 | `id = node_id` (`0x001~0x00F`), **8바이트 빅엔디안 MIT 비트패킹** (`p_des 16b`, `v_des 12b`, `kp 12b`, `kd 12b`, `t_ff 12b`) | `icd_electrical_can.md` `§4` |
| 응답 프레임 | `id = 0x100 + node_id`, **8바이트** (`Byte 0 = (fault<<4)\|node_id`, `pos 16b`, `vel 12b`, `tau 12b`, `Byte 6 = VBUS 0.2V/LSB`, `Byte 7 = NTC 1°C/LSB`) | `FIRMWARE_1C_ACTUATOR.md` `§3` |
| 특수 프레임 | `0xFC` Arm, `0xFD` Disarm, `0xFE` Zero, `0xFB` Clear Faults | 상태 전이 시뮬레이션 |
| 워치독 시뮬 | 명령 단절 `200 ms` 후 디폴드 동작 | `2B-3` 폴트 전파 테스트용 |

1. **`vcan` 특성**: `vcan`은 물리 인터페이스가 없는 SoftwareLoopback이므로 ACK 에러가 발생하지 않고, 바이트 순서·ID 필터 로직만 검증하면 됩니다. **타이밍 정밀도는 보장되지 않으므로** `2B-3`의 지터 측정(`< 0.25 ms`)은 최종적으로 실물/`can-gateway`에서 재검증합니다.
2. **다중 버스 원리**: 한 데몬 프로세스가 소켓 5개를 열고(`CAN_RAW` + `CAN_RAW_FILTER`), 버스별로 노드 테이블을 유지합니다. 각 노드는 `(q, dq, τ)` 상태를 가지고, 명령 1수신 시 `MIT 임피던스 적분`으로 다음 상태를 갱신해 응답합니다.
3. **검증 분리 원칙**: 데몬은 "프로토콜 에코잉"만 담당하고, 임피던스 제어 루프의 진짜 구현체는 `NoahCanHardware`입니다 — 데몬이 너무 영리해지면 테스트가 자기 검증 능력을 잃습니다. 데몬 상태 갱신은 단순 1차 반응(`τ → dq → q`) 수준으로 유지하세요.

---

## 2단계: 순서대로 직접 따라 해보기

### ① `vcan` 5개 생성 (Ubuntu 24.04)

```bash
sudo modprobe vcan
for i in 0 1 2 3 4; do
  sudo ip link add dev vcan$i type vcan
  sudo ip link set up vcan$i
done
ip link show | grep vcan   # 5줄이 보여야 합니다
```

* 재부팅마다 사라지므로 테스트 셸 스크립트(또는 systemd-oneshot)로 자동화하세요.

### ② 데몬 스켈레톤 — 빈칸을 스스로 채우기

```python
# noah_hardware/test/vcan_daemon.py (스켈레톤 — software/leg_controller/ import 금지)
import can

BUS_NODES = {
    0: [1, 2, 3],            # vcan0: FL
    1: [4, 5, 6],            # vcan1: FR
    2: [7, 8, 9],            # vcan2: RL
    3: [10, 11, 12],         # vcan3: RR
    4: list(range(1, 16)),   # vcan4: AUX ModPort (1..15)
}

def uint_to_float(x_int: int, x_min: float, x_max: float, bits: int) -> float:
    span = x_max - x_min
    return (x_int & ((1 << bits) - 1)) * span / ((1 << bits) - 1) + x_min

def float_to_uint(x: float, x_min: float, x_max: float, bits: int) -> int:
    x_c = max(x_min, min(x_max, x))
    return int(((x_c - x_min) * ((1 << bits) - 1)) / (x_max - x_min) + 0.5)

def unpack_mit_cmd(data: bytes):
    p_int = (data[0] << 8) | data[1]
    v_int = (data[2] << 4) | (data[3] >> 4)
    kp_int = ((data[3] & 0x0F) << 8) | data[4]
    kd_int = (data[5] << 4) | (data[6] >> 4)
    t_int = ((data[6] & 0x0F) << 8) | data[7]
    return (
        uint_to_float(p_int, -12.5, 12.5, 16),
        uint_to_float(v_int, -45.0, 45.0, 12),
        uint_to_float(kp_int, 0.0, 500.0, 12),
        uint_to_float(kd_int, 0.0, 5.0, 12),
        uint_to_float(t_int, -18.0, 18.0, 12),
    )

def pack_mit_reply(node_id: int, fault: int, q: float, dq: float, tau: float, vbus_v=24.0, ntc_c=25) -> bytes:
    p_i = float_to_uint(q, -12.5, 12.5, 16)
    v_i = float_to_uint(dq, -45.0, 45.0, 12)
    t_i = float_to_uint(tau, -18.0, 18.0, 12)
    b0 = ((fault & 0x0F) << 4) | (node_id & 0x0F)
    return bytes([
        b0, (p_i >> 8) & 0xFF, p_i & 0xFF,
        (v_i >> 4) & 0xFF, ((v_i & 0x0F) << 4) | ((t_i >> 8) & 0x0F), t_i & 0xFF,
        int(max(0.0, min(51.0, vbus_v)) / 0.2) & 0xFF, int(ntc_c) & 0xFF,
    ])

def step_node(state, p_des, v_des, kp, kd, t_ff, dt=0.001):
    # ___ : 1차 임피던스 반응 (tau = kp*(p_des-q) + kd*(v_des-dq) + t_ff -> q, dq 갱신)
    pass
```

### ③ 왕복 테스트 스크립트 실행

1. 데몬 실행 후 `candump -e vcan0` 로 리스닝 확인
2. `cansend vcan0 001#0000000000000000` → `0x101` 응답 확인
3. 12축 전수: 버스별 3노드씩 `0x101~0x10C` 응답 커버리지 확인

---

## 3단계: 자가 검증 (DoD)

1. **합격 기준** (트랙 DoD와 동일): 실물 보드 없이 `vcan0~4` 동시 **12+축 왕복 테스트 가능** — 각 버스의 전체 노드가 `≤ 10 ms` 내 응답.
2. 검산 문제: `rr_knee_fe_joint`(node `12`)의 응답 ID는? → `0x10C`. 노드 `13~15`(AUX)는 `can4`에서 `0x10D~0x10F`로 확장 — AUX 노드도 데몬에 포함시키면 `2B-2`의 `id <1..15` CLI와 정합합니다.

---

## 4단계: 자주 겪는 실수 & 트러블슈팅

> [!WARNING]
>
> | 증상 | 원인 | 해결 |
> | :--- | :--- | :--- |
> | `socketcan` 인터페이스 없음 | `vcan` 모듈 미로딩 | ①의 `modprobe vcan` 재실행 |
> | 응답이 오지 않음 | ID 필터가.rx만 허용 | `CAN_RAW_FILTER`를 `0x000~0x0FF` 전체 허용으로 완화 |
> | float 인코딩 불일치 | `<5f`/14B 등 임의 포맷 사용 | MIT 8-Byte 빅엔디안 비트패킹(`16/12/12/12/12b`, `0xFF×7 + 0xFC..0xFB`) 준수 |
> | `vcan`에서 ACK 에러 폭주 | 데몬 미실행 | 데몬 프로세스 확인 (`vcan`은 루프백이라도 수신 소켓 필요) |
"""Virtual QDD actuator twin for offline MIT-CAN bench testing."""

from dataclasses import dataclass, field
from mit_can import (
    MITCommand,
    MITReply,
    MITSpecialFrame,
    can_rx_id,
    can_tx_id,
    detect_special_frame,
    pack_mit_reply,
    unpack_mit_cmd,
)


@dataclass
class VirtualQDDActuator:
    node_id: int = 1
    gear_ratio: float = 6.0
    efficiency: float = 0.88
    kt_nm_per_a: float = 0.025
    i_limit_a: float = 12.0
    tau_limit_nm: float = 5.0
    inertia_kg_m2: float = 0.008
    viscous_damping: float = 0.015
    vbus_v: float = 24.0
    temp_c: float = 28.0
    watchdog_s: float = 0.200
    passive_damp_kd: float = 0.35

    armed: bool = False
    passive_damp: bool = False
    fault_nibble: int = 0
    pos_rad: float = 0.0
    vel_rad_s: float = 0.0
    torque_nm: float = 0.0
    sim_time_s: float = 0.0
    last_cmd_time_s: float = 0.0
    cmd: MITCommand = field(default_factory=MITCommand)

    def handle_can_frame(self, arb_id: int, data: bytes) -> tuple[int, bytes] | None:
        raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")

    def step(self, dt_s: float, external_load_nm: float = 0.0) -> None:
        raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")

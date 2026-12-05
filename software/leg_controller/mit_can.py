"""Bit-exact Python codec for Noah QDD FOC v1.0 MIT Mini Cheetah CAN protocol."""

from dataclasses import dataclass
from enum import IntEnum


@dataclass(frozen=True)
class MITLimits:
    p_min: float = -12.5
    p_max: float = 12.5
    v_min: float = -45.0
    v_max: float = 45.0
    kp_min: float = 0.0
    kp_max: float = 500.0
    kd_min: float = 0.0
    kd_max: float = 5.0
    t_min: float = -18.0
    t_max: float = 18.0


class MITSpecialFrame(IntEnum):
    ENTER_MOTOR_MODE = 0xFC
    EXIT_MOTOR_MODE = 0xFD
    ZERO_POSITION = 0xFE
    CLEAR_FAULTS = 0xFB


@dataclass
class MITCommand:
    p_des: float = 0.0
    v_des: float = 0.0
    kp: float = 0.0
    kd: float = 0.0
    t_ff: float = 0.0


@dataclass
class MITReply:
    node_id: int = 1
    fault_nibble: int = 0
    pos: float = 0.0
    vel: float = 0.0
    torque: float = 0.0
    vbus_v: float = 0.0
    temp_c: float = 0.0


def float_to_uint(x: float, x_min: float, x_max: float, bits: int) -> int:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def uint_to_float(x_int: int, x_min: float, x_max: float, bits: int) -> float:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def pack_special_frame(cmd: MITSpecialFrame) -> bytes:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def detect_special_frame(data: bytes) -> MITSpecialFrame | None:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def pack_mit_cmd(cmd: MITCommand, lim: MITLimits = MITLimits()) -> bytes:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def unpack_mit_cmd(data: bytes, lim: MITLimits = MITLimits()) -> MITCommand:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def pack_mit_reply(st: MITReply, lim: MITLimits = MITLimits()) -> bytes:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def unpack_mit_reply(data: bytes, lim: MITLimits = MITLimits()) -> MITReply:
    raise NotImplementedError("TODO(1C-6): firmware/actuator_esp32s3/guides/GUIDE_1C6_HOST_BENCH.md 참고")


def can_rx_id(node_id: int) -> int:
    return node_id & 0x0F


def can_tx_id(node_id: int) -> int:
    return 0x100 + (node_id & 0x0F)

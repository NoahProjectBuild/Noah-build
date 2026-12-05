"""PC bench CLI for Noah QDD actuator (Virtual twin or CANable 2.0 slcan @ 1 Mbps)."""

import argparse
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mit_can import (
    MITCommand,
    MITReply,
    MITSpecialFrame,
    can_rx_id,
    pack_mit_cmd,
    pack_special_frame,
    unpack_mit_reply,
)
from virtual_actuator import VirtualQDDActuator


class VirtualCanTransport:
    def __init__(self, node_id: int) -> None:
        self.actuator = VirtualQDDActuator(node_id=node_id)
        self.dt_s = 0.002

    def exchange(self, arb_id: int, data: bytes) -> MITReply | None:
        res = self.actuator.handle_can_frame(arb_id, data)
        self.actuator.step(self.dt_s)
        if res is None:
            return None
        return unpack_mit_reply(res[1])

    def close(self) -> None:
        pass


class SlcanTransport:
    def __init__(self, channel: str, bitrate: int) -> None:
        import can  # type: ignore

        self.bus = can.interface.Bus(interface="slcan", channel=channel, bitrate=bitrate)

    def exchange(self, arb_id: int, data: bytes) -> MITReply | None:
        import can  # type: ignore

        msg = can.Message(arbitration_id=arb_id, data=data, is_extended_id=False)
        self.bus.send(msg)
        rx = self.bus.recv(timeout=0.02)
        if rx is None or len(rx.data) != 8:
            return None
        return unpack_mit_reply(bytes(rx.data))

    def close(self) -> None:
        self.bus.shutdown()


def run_bench(args: argparse.Namespace) -> int:
    if args.interface == "virtual":
        transport = VirtualCanTransport(args.node_id)
    else:
        transport = SlcanTransport(args.channel, args.bitrate)

    rx_id = can_rx_id(args.node_id)
    try:
        transport.exchange(rx_id, pack_special_frame(MITSpecialFrame.ENTER_MOTOR_MODE))
        steps = int(args.duration / 0.002)
        print(f"Running mode={args.mode} on interface={args.interface} node={args.node_id} ({steps} steps)")

        last_reply: MITReply | None = None
        for i in range(steps):
            t = i * 0.002
            if args.mode == "backdrive":
                cmd = MITCommand(p_des=0.0, v_des=0.0, kp=0.0, kd=0.02, t_ff=0.0)
            elif args.mode == "step":
                cmd = MITCommand(p_des=1.0 if t >= 0.1 else 0.0, v_des=0.0, kp=12.0, kd=0.4, t_ff=0.0)
            elif args.mode == "sine":
                target = 0.8 * math.sin(2.0 * math.pi * 0.8 * t)
                cmd = MITCommand(p_des=target, v_des=0.0, kp=15.0, kd=0.4, t_ff=0.0)
            else:  # hold
                cmd = MITCommand(p_des=0.0, v_des=0.0, kp=10.0, kd=0.3, t_ff=0.0)

            reply = transport.exchange(rx_id, pack_mit_cmd(cmd))
            if reply is not None:
                last_reply = reply
            if i % 100 == 0 and last_reply is not None:
                print(
                    f"t={t:5.2f}s | pos={last_reply.pos:+6.3f} rad | "
                    f"vel={last_reply.vel:+6.2f} rad/s | tau={last_reply.torque:+5.2f} Nm | "
                    f"VBUS={last_reply.vbus_v:4.1f}V | T={last_reply.temp_c:4.0f}C"
                )
            if args.interface != "virtual":
                time.sleep(0.002)

        transport.exchange(rx_id, pack_special_frame(MITSpecialFrame.EXIT_MOTOR_MODE))
    finally:
        transport.close()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Noah QDD MIT-CAN Bench CLI")
    parser.add_argument("--interface", choices=["virtual", "slcan"], default="virtual")
    parser.add_argument("--channel", default="COM3")
    parser.add_argument("--bitrate", type=int, default=1000000)
    parser.add_argument("--node-id", type=int, default=1)
    parser.add_argument("--mode", choices=["backdrive", "step", "sine", "hold"], default="sine")
    parser.add_argument("--duration", type=float, default=1.0)
    return run_bench(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())

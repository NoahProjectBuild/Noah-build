import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mit_can import (
    MITCommand,
    MITReply,
    MITSpecialFrame,
    can_rx_id,
    can_tx_id,
    detect_special_frame,
    pack_mit_cmd,
    pack_mit_reply,
    pack_special_frame,
    unpack_mit_cmd,
    unpack_mit_reply,
)
from virtual_actuator import VirtualQDDActuator


def test_golden_parity_with_cpp_codec():
    # Matches C++ test_core_suite.cpp [GOLDEN CMD] 8F 5C 76 E1 71 40 09 11
    cmd = MITCommand(p_des=1.5, v_des=-3.2, kp=45.0, kd=1.25, t_ff=2.4)
    raw = pack_mit_cmd(cmd)
    assert raw == bytes.fromhex("8F5C76E171400911")

    decoded = unpack_mit_cmd(raw)
    assert decoded.p_des == pytest.approx(1.5, abs=1e-3)
    assert decoded.v_des == pytest.approx(-3.2, abs=3e-2)
    assert decoded.kp == pytest.approx(45.0, abs=0.2)
    assert decoded.kd == pytest.approx(1.25, abs=5e-3)
    assert decoded.t_ff == pytest.approx(2.4, abs=2e-2)


def test_special_frames_and_reply_roundtrip():
    for sf in MITSpecialFrame:
        raw = pack_special_frame(sf)
        assert detect_special_frame(raw) == sf

    rep = MITReply(node_id=3, fault_nibble=0x5, pos=-2.1, vel=4.5, torque=-1.8, vbus_v=24.2, temp_c=42.0)
    raw_rep = pack_mit_reply(rep)
    dec = unpack_mit_reply(raw_rep)
    assert dec.node_id == 3
    assert dec.fault_nibble == 0x5
    assert dec.pos == pytest.approx(-2.1, abs=1e-3)
    assert dec.vel == pytest.approx(4.5, abs=3e-2)
    assert dec.torque == pytest.approx(-1.8, abs=2e-2)
    assert dec.vbus_v == pytest.approx(24.2, abs=0.2)
    assert dec.temp_c == pytest.approx(42.0, abs=1.0)
    assert can_rx_id(3) == 0x003
    assert can_tx_id(3) == 0x103


def test_virtual_actuator_step_and_backdrive_and_watchdog():
    act = VirtualQDDActuator(node_id=1)
    act.handle_can_frame(can_rx_id(1), pack_special_frame(MITSpecialFrame.ENTER_MOTOR_MODE))
    assert act.armed

    # Step to 1.0 rad
    cmd_bytes = pack_mit_cmd(MITCommand(p_des=1.0, v_des=0.0, kp=12.0, kd=0.5, t_ff=0.0))
    for _ in range(500):  # 1.0 s @ 500 Hz
        act.handle_can_frame(can_rx_id(1), cmd_bytes)
        act.step(0.002)
    assert abs(act.pos_rad - 1.0) < 0.03

    # Zero-torque backdrive under external push
    zero_cmd = pack_mit_cmd(MITCommand(p_des=0.0, v_des=0.0, kp=0.0, kd=0.0, t_ff=0.0))
    pos_before = act.pos_rad
    for _ in range(100):
        act.handle_can_frame(can_rx_id(1), zero_cmd)
        act.step(0.002, external_load_nm=0.5)
    assert act.pos_rad > pos_before + 0.1

    # Watchdog timeout (>200 ms without CAN frame) -> passive damp
    for _ in range(150):  # 300 ms
        act.step(0.002)
    assert not act.armed
    assert act.passive_damp
    assert (act.fault_nibble & 0x04) != 0

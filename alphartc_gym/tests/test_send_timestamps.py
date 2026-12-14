import json
import subprocess
import uuid
from pathlib import Path

import zmq

from alphartc_gym.gym import Gym


TRACE_PATH = Path(__file__).resolve().parent / "data" / "rtt" / "trace_rtt_drop_reorder.json"
GYM_BINARY = Path(__file__).resolve().parents[2] / "target" / "gym"


def test_rtt_drop_preserves_reordered_send_times():
    gym = Gym()
    gym.reset(str(TRACE_PATH), report_interval_ms=200, duration_time_ms=0)
    gym.gym_conn.zmq_sock.setsockopt(zmq.RCVTIMEO, 10_000)
    packets = []
    while True:
        batch, done = gym.step(1_000_000)
        if done:
            break
        packets.extend(batch)

    send_times = [packet["send_time_ms"] for packet in packets]
    assert send_times
    assert any(earlier > later for earlier, later in zip(send_times, send_times[1:]))
    assert all(packet["arrival_time_ms"] >= packet["send_time_ms"] for packet in packets)


def test_standalone_reports_packet_timestamps():
    gym_id = uuid.uuid4().hex
    socket_path = Path("/tmp") / gym_id
    try:
        result = subprocess.run(
            [str(GYM_BINARY), "--standalone_test_only=true", "--duration_time_ms=5000",
             "--gym_id=" + gym_id],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            timeout=15,
            check=True,
        )
    finally:
        if socket_path.exists():
            socket_path.unlink()

    packets = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
    assert packets
    assert all(packet["arrival_time_ms"] >= packet["send_time_ms"] for packet in packets)

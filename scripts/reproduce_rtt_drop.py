#!/usr/bin/env python3
"""Run a fixed-rate Gym simulation and summarize packet delay timestamps."""

import json
import os
import sys
from pathlib import Path

import zmq


SCRIPT_ROOT = Path(__file__).resolve().parents[1]
GYM_ROOT = Path(os.environ.get("GYM_ROOT", SCRIPT_ROOT)).resolve()
TRACE_PATH = SCRIPT_ROOT / "alphartc_gym/tests/data/rtt/trace_rtt_drop_reorder.json"
sys.path.insert(0, str(GYM_ROOT))

from alphartc_gym.gym import Gym  # noqa: E402


def main():
    gym = Gym()
    gym.reset(str(TRACE_PATH), report_interval_ms=200, duration_time_ms=0)
    gym.gym_conn.zmq_sock.setsockopt(zmq.RCVTIMEO, 10_000)

    packets = []
    while True:
        batch, done = gym.step(1_000_000)
        if done:
            break
        packets.extend(batch)

    if not packets:
        raise RuntimeError("The simulation returned no packets")

    send_times = [packet["send_time_ms"] for packet in packets]
    delays_ms = [
        packet["arrival_time_ms"] - packet["send_time_ms"] for packet in packets
    ]
    print(
        json.dumps(
            {
                "packet_count": len(packets),
                "negative_delay_count": sum(delay < 0 for delay in delays_ms),
                "minimum_delay_ms": min(delays_ms),
                "send_time_decreases_in_receive_order": sum(
                    earlier > later for earlier, later in zip(send_times, send_times[1:])
                ),
            },
            indent=2,
        )
    )
    del gym


if __name__ == "__main__":
    main()

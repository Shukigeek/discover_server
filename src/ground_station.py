# pylint: disable=logging-fstring-interpolation, missing-module-docstring

import json
import logging
import socket
import threading
import time
from typing import Any, Dict, Set, Tuple

from config_data import (BROADCAST_IP, GROUND_BUFFER_SIZE, JSON_PORT,
                         PING_INTERVAL, PING_PORT)

EXPECTED_DRONES: Set[str] = {
    "A01",
    "A02",
    "A03",
    "A04",
    "A05",
    "A06",
    "A07",
    "A08",
    "A09",
    "A10",
}


class GroundStation:
    """Managing all aircraft communications"""

    def __init__(self):
        self.received: Set[str] = set()
        self.running: bool = True

        try:
            self.ping_sock: socket.socket = socket.socket(
                socket.AF_INET, socket.SOCK_DGRAM
            )
            self.ping_sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        except OSError as e:
            logging.error(f"Failed to create ping socket: {e}")
            raise

        try:
            self.json_sock: socket.socket = socket.socket(
                socket.AF_INET, socket.SOCK_DGRAM
            )
            self.json_sock.bind(("0.0.0.0", JSON_PORT))
        except OSError as e:
            logging.error(f"Failed to bind JSON socket on port {JSON_PORT}: {e}")
            raise

    def start(self):
        """Opening a thread to receive data from server"""
        threading.Thread(target=self.listen_json, daemon=True).start()
        self.send_pings()

    def send_pings(self) -> None:
        """Sending broadcast pings"""
        while self.running:
            if self.received == EXPECTED_DRONES:
                logging.info("All drones reported! Stopping ping loop.")
                break
            try:
                logging.info(f"Sending broadcast PING → {BROADCAST_IP}:{PING_PORT}")
                self.ping_sock.sendto(b"PING:DISCOVER", (BROADCAST_IP, PING_PORT))
            except OSError as e:
                logging.error(f"Failed to send ping: {e}")
                time.sleep(1)
                continue
            time.sleep(PING_INTERVAL)

    def listen_json(self) -> None:
        """Receiving data from server"""
        logging.info(f"Listening for JSON reports on port {JSON_PORT}...")
        while self.running:
            try:
                data_bytes, addr = self.json_sock.recvfrom(GROUND_BUFFER_SIZE)
            except OSError as e:
                logging.error(f"Socket error while receiving JSON: {e}")
                time.sleep(1)
                continue

            try:
                packet: Dict[str, Any] = json.loads(data_bytes.decode())
                drone_id: str = packet.get("aircraft_id", "")
                logging.info(f"JSON from {drone_id}: {packet}\n on addr: {addr}")
                if drone_id:
                    self.received.add(drone_id)
                if self.received == EXPECTED_DRONES:
                    logging.info("Completed receiving data from ALL drones.")
                    self.running = False
            except json.JSONDecodeError:
                logging.error("Invalid JSON received.")
            except Exception as e:
                logging.error(f"Unexpected error while processing packet: {e}")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )
    GroundStation().start()

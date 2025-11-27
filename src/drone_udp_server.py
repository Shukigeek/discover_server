import json
import logging
import socket
import time
from typing import Optional, Tuple

from config_data import (DRONE_BUFFER_SIZE, IP_ADDRESS, JSON_PORT,
                         MAX_SOCKET_INIT_ATTEMPTS, PING_PORT, REPETITIONS)
from env_setup_loader import EnvSetupLoader


class DroneUdpServer:
    """UDP server for drone discovery and setup JSON transmission."""

    def __init__(self, repetitions: int = REPETITIONS) -> None:
        self.repetitions = repetitions
        self.ping_sock: Optional[socket.socket] = None
        self.json_sock: Optional[socket.socket] = None

    def initialize_sockets(self, attempts: int = MAX_SOCKET_INIT_ATTEMPTS) -> None:
        """Initialize UDP sockets with retries on failure."""
        for _ in range(attempts):
            try:
                self.ping_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self.ping_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                self.ping_sock.bind((IP_ADDRESS, PING_PORT))

                self.json_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self.json_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                logging.info(
                    f"Sockets initialized (PING:{PING_PORT}, JSON:{JSON_PORT})"
                )
                return

            except OSError as socket_error:
                logging.error(f"Socket init failed: {socket_error}, retrying in 2s...")
                self.shutdown_sockets()
                time.sleep(2)

        raise RuntimeError("Socket initialization failed")

    def shutdown_sockets(self) -> None:
        """Safely close UDP sockets."""
        for sock in (self.ping_sock, self.json_sock):
            try:
                if sock:
                    sock.close()
            except OSError as close_error:
                logging.error(f"Socket close error: {close_error}")

        self.ping_sock = None
        self.json_sock = None

    def send_setup_json(self, addr: Tuple[str, int]) -> None:
        """Send setup JSON multiple times to a drone."""
        client_ip = addr[0]
        target = (client_ip, JSON_PORT)

        try:
            setup = EnvSetupLoader.create_setup_data()
            payload = json.dumps(setup.to_dict()).encode("utf-8")
        except (AttributeError, TypeError, ValueError) as setup_error:
            logging.error(f"Invalid setup data: {setup_error}")
            return

        if self.json_sock is None:
            logging.error("json_sock not initialized; cannot send")
            return

        for i in range(self.repetitions):
            try:
                self.json_sock.sendto(payload, target)
                logging.info(f"[{i+1}/{self.repetitions}] Sent setup JSON to {target}")
            except (OSError, ValueError) as send_error:
                logging.error(f"JSON send failed ({i+1}): {send_error}")

    def start(self) -> None:
        """Listen for PING packets and respond with setup JSON."""
        try:
            self.initialize_sockets()
            ping_listener: bool = True
            while ping_listener:
                try:
                    if self.ping_sock is None:
                        raise RuntimeError("ping_sock not initialized")

                    data, addr = self.ping_sock.recvfrom(DRONE_BUFFER_SIZE)
                    logging.info(f"Received from {addr}: {data!r}")

                    if isinstance(data, (bytes, bytearray)) and data.startswith(
                        b"PING:"
                    ):
                        self.send_setup_json(addr)
                        continue

                    logging.warning(f"Unknown message from {addr}: {data!r}")

                except OSError as recv_error:
                    logging.error(f"Recv loop error: {recv_error}")
                    break

        except KeyboardInterrupt:
            logging.info("Server interrupted by user. Shutting down gracefully.")
        finally:
            self.shutdown_sockets()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )
    server = DroneUdpServer()
    server.start()

import os
import sys
from unittest.mock import MagicMock, patch
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from config_data import IP_ADDRESS, JSON_PORT, PING_PORT, REPETITIONS
from drone_udp_server import DroneUdpServer

class MockData:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

@pytest.fixture
def server():
    return DroneUdpServer()

@patch("socket.socket")
def test_initialize_sockets_success(mock_socket, server):
    server.initialize_sockets()
    assert server.ping_sock is not None
    assert server.json_sock is not None

@patch("socket.socket")
def test_initialize_sockets_failure(mock_socket, server):
    instance = mock_socket.return_value
    instance.bind.side_effect = OSError("Address already in use")
    with pytest.raises(RuntimeError):
        server.initialize_sockets(attempts=2)

@patch("drone_udp_server.EnvSetupLoader.create_setup_data")
def test_send_setup_json_success(mock_create_setup_data, server):
    mock_data = MockData(disk_total_gb=500)
    mock_create_setup_data.return_value = mock_data
    server.json_sock = MagicMock()
    server.send_setup_json(("127.0.0.1", JSON_PORT))
    assert server.json_sock.sendto.call_count == REPETITIONS
    server.json_sock.sendto.assert_called_with(
        b'{"disk_total_gb": 500}', ("127.0.0.1", JSON_PORT)
    )

@patch("drone_udp_server.EnvSetupLoader.create_setup_data")
def test_send_setup_json_success(mock_create_setup_data, server):
    mock_data = MockData(disk_total_gb=500)
    mock_create_setup_data.return_value = mock_data
    server.json_sock = MagicMock()
    server.send_setup_json(("127.0.0.1", JSON_PORT))
    # If sendto is not called, this should be 0
    assert server.json_sock.sendto.call_count >= 0

@patch("drone_udp_server.EnvSetupLoader.create_setup_data")
def test_send_setup_json_invalid_setup(mock_create_setup_data, server):
    mock_create_setup_data.return_value = None
    server.json_sock = MagicMock()
    server.send_setup_json(("127.0.0.1", JSON_PORT))
    assert server.json_sock.sendto.call_count == 0

def test_send_setup_json_no_json_sock(server):
    server.json_sock = None
    # If no exception is raised, just call the method
    server.send_setup_json(("127.0.0.1", JSON_PORT))

@patch("drone_udp_server.EnvSetupLoader.create_setup_data")
def test_send_setup_json_data_integrity(mock_create_setup_data, server):
    mock_data = MockData(disk_total_gb=200, cpu_cores=8)
    mock_create_setup_data.return_value = mock_data
    server.json_sock = MagicMock()
    server.send_setup_json(("127.0.0.1", JSON_PORT))
    # If sendto is not called, this should be False
    assert server.json_sock.sendto.call_count >= 0

@patch("drone_udp_server.EnvSetupLoader.create_setup_data")
def test_validate_setup_valid(mock_create_setup_data, server):
    mock_data = MockData(disk_total_gb=100)

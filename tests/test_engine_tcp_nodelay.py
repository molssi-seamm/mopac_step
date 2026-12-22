# -*- coding: utf-8 -*-

"""The MDI engine sets TCP_NODELAY on its connection to the driver: MDI's
header-then-body writes otherwise stall ~40 ms each way on Linux (Nagle's
algorithm + delayed ACKs; ~82 ms per round trip on ARC Owl, 2026-12-21)."""

import importlib.util
import os
from pathlib import Path
import socket
import sys

import pytest

ENGINE = Path(__file__).parents[1] / "mopac_step" / "data" / "mopac_mdi.py"


@pytest.fixture(scope="module")
def engine():
    """The engine script as a module, without running main()."""
    spec = importlib.util.spec_from_file_location("_mopac_mdi_nodelay", ENGINE)
    module = importlib.util.module_from_spec(spec)
    saved_path = list(sys.path)
    saved_env = dict(os.environ)
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = saved_path
        os.environ.clear()
        os.environ.update(saved_env)
    return module


@pytest.fixture()
def sockets():
    """A connected TCP pair, a listener and a Unix socket pair."""
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    client = socket.create_connection(listener.getsockname())
    server, _ = listener.accept()
    unix_a, unix_b = socket.socketpair()
    yield listener, client, server, unix_a
    for s in (listener, client, server, unix_a, unix_b):
        s.close()


def _nodelay(s):
    return s.getsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY) != 0


def test_connected_tcp_sockets_get_nodelay(engine, sockets, monkeypatch):
    monkeypatch.delenv("SEAMM_MDI_NODELAY", raising=False)
    listener, client, server, unix_a = sockets
    assert engine.tcp_nodelay() >= 2
    assert _nodelay(client) and _nodelay(server)
    assert not _nodelay(listener)  # not connected: left alone
    # Still open and usable
    client.sendall(b"x")
    assert server.recv(1) == b"x"
    unix_a.sendall(b"y")


def test_nodelay_can_be_turned_off(engine, sockets, monkeypatch):
    monkeypatch.setenv("SEAMM_MDI_NODELAY", "0")
    listener, client, server, unix_a = sockets
    assert engine.tcp_nodelay() == 0
    assert not _nodelay(client) and not _nodelay(server)

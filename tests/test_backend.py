"""Tests for the vendored BLE backend (requires only pytest and bleak packages)."""

import asyncio
import struct

import pytest

from ooni_connect_bluetooth import client as client_module
from ooni_connect_bluetooth.exceptions import DecodeError
from ooni_connect_bluetooth.packets import PacketNotify, TemperatureUnit


def _payload(flag: int, temperatures=(240, 250, 60, 70)) -> bytes:
    """Build a packet; temperatures are ordered ambient B, ambient A, P1, P2."""
    return bytes([flag, 0]) + struct.pack("<HHHH", *temperatures) + bytes([80])


def test_decode_values() -> None:
    packet = PacketNotify.decode(_payload(0x10))
    assert (packet.ambient_a, packet.ambient_b) == (250, 240)
    assert (packet.probe_p1, packet.probe_p2) == (60, 70)
    assert packet.battery == 80


@pytest.mark.parametrize(
    ("flag", "p1", "p2", "eco", "unit"),
    [
        (0x00, False, False, False, TemperatureUnit.FARENHEIT),
        (0x14, True, False, False, TemperatureUnit.CELCIUS),
        (0x18, False, True, False, TemperatureUnit.CELCIUS),
        (0x90, False, False, True, TemperatureUnit.CELCIUS),
    ],
)
def test_decode_flags(flag, p1, p2, eco, unit) -> None:
    packet = PacketNotify.decode(_payload(flag))
    assert packet.probe_p1_connected is p1
    assert packet.probe_p2_connected is p2
    assert packet.eco_mode is eco
    assert packet.temperature_unit is unit


def test_display_unit_does_not_change_values() -> None:
    """The device sends Celsius even when its display is set to Fahrenheit."""
    fahrenheit = PacketNotify.decode(_payload(0x04, (23, 23, 27, 23)))
    celsius = PacketNotify.decode(_payload(0x14, (23, 23, 27, 23)))
    assert fahrenheit.temperature_unit is TemperatureUnit.FARENHEIT
    assert fahrenheit.probe_p1 == celsius.probe_p1 == 27


def test_decode_no_reading() -> None:
    packet = PacketNotify.decode(_payload(0x1C, (31868, 9999, 10000, 0xFFFF)))
    assert packet.ambient_b is None
    assert packet.ambient_a == 9999
    assert packet.probe_p1 is None
    assert packet.probe_p2 is None


def test_decode_unplugged_ambient() -> None:
    packet = PacketNotify.decode(_payload(0x1C, (0, 0, 0, 23)))
    assert packet.ambient_a is None
    assert packet.ambient_b is None
    # Probes have their own connected flag, so 0 stays a valid reading.
    assert packet.probe_p1 == 0


@pytest.mark.parametrize("length", [0, 6, 10])
def test_decode_too_short(length: int) -> None:
    with pytest.raises(DecodeError):
        PacketNotify.decode(bytes(length))


def test_cancelled_connect_releases_link(monkeypatch) -> None:
    """A connection attempt cancelled during setup must not leave the link open."""

    class FakeBleakClient:
        is_connected = True

        def __init__(self) -> None:
            self.notifying = asyncio.Event()

        async def start_notify(self, *_args) -> None:
            self.notifying.set()
            await asyncio.Event().wait()

        async def disconnect(self) -> None:
            self.is_connected = False

    async def run() -> None:
        fake = FakeBleakClient()

        async def establish(*_args, **_kwargs):
            return fake

        monkeypatch.setattr(client_module, "establish_connection", establish)
        task = asyncio.create_task(client_module.Client.connect(device=None))
        await fake.notifying.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        assert not fake.is_connected

    asyncio.run(run())

from __future__ import annotations

import struct
from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import Self

from .exceptions import DecodeError

# --- Minimum bytes the notify payload must contain ---------------------------
# decode() reads flag=data[0], ambient_b=data[2:4], ambient_a=data[4:6],
# probe_p1=data[6:8], probe_p2=data[8:10], battery=data[10].
# The highest index accessed is 10, so we need at least 11 bytes.
_MIN_NOTIFY_LEN = 11

# Raw temperatures at or above this limit mean "no reading": a captured sample
# contained 31868 (0x7C7C). The limit is far above anything the device can
# measure (even 950 °F at ten raw units per degree is only 9500).
_NO_READING_LIMIT = 10000


def _decode_temperature(data: bytes) -> int | None:
    """Decode a raw little-endian temperature; None if there is no reading."""
    value = struct.unpack("<H", data)[0]
    return value if value < _NO_READING_LIMIT else None


def from_scaled_nullable(data: bytes, scale: float, null: int) -> float | None:
    if (value := from_nullable(data, null)) is None:
        return None
    return value / scale


def to_scaled_nullable(
    data: float | None, length: int, scale: float, null: int
) -> bytes:
    if data is None:
        return null.to_bytes(length, "big")
    return round(data * scale).to_bytes(length, "big")


def from_nullable(data: bytes, null: int) -> int | None:
    value = int.from_bytes(data, "big")
    if value == null:
        return None
    return value


def from_nullable_enum(data: bytes, enum: type[IntEnum], null: int) -> int | None:
    if (value := from_nullable(data, null)) is None:
        return None
    try:
        return enum(value)
    except ValueError:
        return value


def to_nullable(data: int | None, length: int, null: int) -> bytes:
    if data is None:
        return null.to_bytes(length, "big")
    return data.to_bytes(length, "big")


@dataclass
class Packet:
    @classmethod
    def decode(cls, data: bytes) -> Self:
        raise NotImplementedError()

    def encode(self) -> bytes:
        raise NotImplementedError()


# FIX: `@dataclass` on an Enum is a no-op (and conceptually wrong); a plain
# str/Enum is what's intended here.
class TemperatureUnit(str, Enum):
    CELCIUS = "C"
    FARENHEIT = "F"


@dataclass
class PacketNotify(Packet):
    battery: int
    ambient_a: int | None
    ambient_b: int | None
    probe_p1: int | None
    probe_p2: int | None
    probe_p1_connected: bool = False
    probe_p2_connected: bool = False
    eco_mode: bool = False
    temperature_unit: TemperatureUnit = field(
        default_factory=lambda: TemperatureUnit.CELCIUS
    )

    @classmethod
    def decode(cls, data: bytes) -> Self:
        # FIX: the previous check was `< 6`, but decode reads up to data[10].
        # A 6–10 byte payload raised struct.error / IndexError instead of a
        # DecodeError, which then crashed the notify handler in client.py.
        if len(data) < _MIN_NOTIFY_LEN:
            raise DecodeError("Packet too short")

        flag = data[0]  # e.g. 0x14
        # Sensor B comes first in the payload (verified on a real device).
        ambient_b = _decode_temperature(data[2:4])
        ambient_a = _decode_temperature(data[4:6])
        probe_p1 = _decode_temperature(data[6:8])
        probe_p2 = _decode_temperature(data[8:10])
        battery = data[10]  # battery percentage

        probe_p1_connected = (flag & 0x04) >> 2
        probe_p2_connected = (flag & 0x08) >> 3
        eco_mode = (flag & 0x80) >> 7
        temperature_unit = (
            TemperatureUnit.CELCIUS
            if (flag & 0x10) >> 4
            else TemperatureUnit.FARENHEIT
        )

        # Temperatures are passed on unscaled, in the unit given by
        # `temperature_unit`; the sensor platform converts them to Celsius.
        return cls(
            battery=battery,
            ambient_a=ambient_a,
            ambient_b=ambient_b,
            probe_p1=probe_p1,
            probe_p2=probe_p2,
            probe_p1_connected=bool(probe_p1_connected),
            probe_p2_connected=bool(probe_p2_connected),
            eco_mode=bool(eco_mode),
            temperature_unit=temperature_unit,
        )

    @classmethod
    def request(cls) -> bytes:
        raise NotImplementedError

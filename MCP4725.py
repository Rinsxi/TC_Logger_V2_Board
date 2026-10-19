input('Test')

import time

from adafruit_bus_device import i2c_device
from micropython import const

try:
    import typing

    from busio import I2C
except ImportError:
    pass

_MCP4725_DEFAULT_ADDRESS = 0b01100010
_MCP4725_WRITE_FAST_MODE = const(0b00000000)
_MCP4725_WRITE_DAC_EEPROM = const(0b01100000)


class MCP4725:
    _BUFFER = bytearray(3)

    def __init__(self, i2c: I2C, *, address: int = _MCP4725_DEFAULT_ADDRESS) -> None:
        self._i2c = i2c_device.I2CDevice(i2c, address)
        self._address = address

    def _write_fast_mode(self, val: int) -> None:
        assert 0 <= val <= 4095
        # Build bytes to send to device with updated value.
        val &= 0xFFF
        self._BUFFER[0] = _MCP4725_WRITE_FAST_MODE | (val >> 8)
        self._BUFFER[1] = val & 0xFF
        with self._i2c as i2c:
            i2c.write(self._BUFFER, end=2)

    def _read(self) -> int:
        with self._i2c as i2c:
            i2c.readinto(self._BUFFER)
        dac_high = self._BUFFER[1]
        dac_low = self._BUFFER[2] >> 4
        return ((dac_high << 4) | dac_low) & 0xFFF

    @property
    def value(self) -> int:
        raw_value = self._read()
        return raw_value << 4

    @value.setter
    def value(self, val: int) -> None:
        assert 0 <= val <= 65535
        raw_value = val >> 4
        self._write_fast_mode(raw_value)

    @property
    def raw_value(self) -> int:
        return self._read()

    @raw_value.setter
    def raw_value(self, val: int) -> None:
        self._write_fast_mode(val)

    @property
    def normalized_value(self) -> float:
        return self._read() / 4095.0

    @normalized_value.setter
    def normalized_value(self, val: float) -> None:
        assert 0.0 <= val <= 1.0
        raw_value = int(val * 4095.0)
        self._write_fast_mode(raw_value)

    def save_to_eeprom(self) -> None:
        current_value = self._read()
        self._BUFFER[0] = _MCP4725_WRITE_DAC_EEPROM
        self._BUFFER[1] = (current_value >> 4) & 0xFF
        self._BUFFER[2] = (current_value << 4) & 0xFF
        with self._i2c as i2c:
            i2c.write(self._BUFFER)
        self._BUFFER[0] = 0x00
        while not self._BUFFER[0] & 0x80:
            time.sleep(0.05)
            with self._i2c as i2c:
                i2c.readinto(self._BUFFER, end=1)
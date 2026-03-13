import struct
import time
from micropython import const


class ColorSensorNlcs11:
    """
    Driver for the Nlcs11 color sensor.
    """

    DEFAULT_I2C_ADDRESS: int = const(0x43)
    VERSION_MAJOR: int = const(2)
    VERSION_MINOR: int = const(0)
    VERSION_PATCH: int = const(1)

    INTEGRATION_10MS: int = const((0x00, 10))
    INTEGRATION_20MS: int = const((0x01, 20))
    INTEGRATION_40MS: int = const((0x02, 40))
    INTEGRATION_80MS: int = const((0x03, 80))
    INTEGRATION_100MS: int = const((0x04, 100))
    INTEGRATION_200MS: int = const((0x05, 200))
    INTEGRATION_400MS: int = const((0x06, 400))
    INTEGRATION_800MS: int = const((0x07, 800))

    GAIN_1X: int = const(0x00)
    GAIN_1_5X: int = const(0x01)
    GAIN_2X: int = const(0x02)
    GAIN_2_5X: int = const(0x03)

    def __init__(
        self,
        i2c,
        gain=GAIN_1X,
        integration_time=INTEGRATION_100MS,
        i2c_address=DEFAULT_I2C_ADDRESS,
    ):
        self.i2c = i2c
        self._i2c_address = i2c_address
        self._gain = gain
        self._integration_time = integration_time[0]
        self._integration_time_ms = integration_time[1]
        self._last_read_time = 0
        self.i2c.writeto(self._i2c_address, b"\x80\x03")
        time.sleep_ms(10)
        self.i2c.writeto_mem(
            self._i2c_address,
            0x81,
            bytes([(self._gain << 4) | (self._integration_time)]),
        )
        time.sleep_ms(10)

    def get_color(self):
        """
        Get the color of the object in RGB format.
        """
        if self._last_read_time == 0:
            self._last_read_time = time.ticks_ms()
            return None
        if (
            time.ticks_diff(time.ticks_ms(), self._last_read_time)
            < self._integration_time_ms
        ):
            return None
        self._last_read_time = time.ticks_ms()

        value = struct.unpack(
            "<HHHH", self.i2c.readfrom_mem(self._i2c_address, 0xA0, 8)
        )
        if value[3] == 0:
            return None

        return (
            round(value[0] / value[3] * 255),
            round(value[1] / value[3] * 255),
            round(value[2] / value[3] * 255),
        )

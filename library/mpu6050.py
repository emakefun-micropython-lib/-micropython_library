import struct
from accelerometer import Accelerometer


class Mpu6050(Accelerometer):

    def __init__(self, i2c, i2c_address=0x68) -> None:
        super().__init__()
        self._i2c = i2c
        self._i2c_address = i2c_address
        self._i2c.writeto_mem(self._i2c_address, 0x6B, b'\x00')

    def tick(self):
        data = struct.unpack(">hhh",
                             self._i2c.readfrom_mem(self._i2c_address, 0x3B, 6))
        self.update(data[0] >> 4, data[1] >> 4, data[2] >> 4)

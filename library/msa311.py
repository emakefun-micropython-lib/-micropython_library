import machine
import time
import struct

i2c = machine.I2C(0, sda=21, scl=22)
# print(i2c.scan())
i2c.writeto_mem(98, 0x00, b'\x04')
print('0x0F:', i2c.readfrom_mem(98, 0x0F, 1))
print('0x10:', i2c.readfrom_mem(98, 0x10, 1))
print('0x11:', i2c.readfrom_mem(98, 0x11, 1))
i2c.writeto_mem(98, 0x10, b'\x0F')
i2c.writeto_mem(98, 0x11, b'\x00')

while True:
    data = list(struct.unpack("<hhh", i2c.readfrom_mem(98, 0x02, 6)))
    data[0] >>= 4
    data[1] >>= 4
    data[2] >>= 4

    print(data)
    # print(i2c.readfrom_mem(98, 0x0A, 1))
    time.sleep_ms(100)

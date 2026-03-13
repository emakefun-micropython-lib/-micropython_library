import machine
import mfrc522_i2c

i2c = machine.I2C(0, sda=21, scl=22)
mrfc = mfrc522_i2c.Mfrc522I2c(i2c)

print('start')

while True:
    uuid = mrfc.read_uuid()
    if uuid is not None:
        print([hex(byte) for byte in uuid])
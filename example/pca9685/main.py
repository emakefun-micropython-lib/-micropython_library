import machine
import time
from pca9685 import PCA9685

i2c = machine.I2C(0, scl=22, sda=23)
pca9685 = PCA9685(i2c)
pca9685.frequency = 50

while True:
    print('forward')
    pca9685.pwm(0, 0, 2048)
    pca9685.pwm(1, 0, 0)
    time.sleep(1)
    print('backward')
    pca9685.pwm(1, 0, 2048)
    pca9685.pwm(0, 0, 0)
    time.sleep(1)

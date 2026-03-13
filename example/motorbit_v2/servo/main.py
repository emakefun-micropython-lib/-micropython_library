from motorbit_v2 import MotorBitV2
import machine
import time

motorbit = MotorBitV2(machine.I2C(0, scl=22, sda=23))

motorbit.pca9685.frequency_hz = 50

while True:
    angle = 0
    motorbit.servo(MotorBitV2.S1).angle = angle
    motorbit.servo(MotorBitV2.S2).angle = angle
    motorbit.servo(MotorBitV2.S3).angle = angle
    motorbit.servo(MotorBitV2.S4).angle = angle
    motorbit.servo(MotorBitV2.S5).angle = angle
    motorbit.servo(MotorBitV2.S6).angle = angle
    motorbit.servo(MotorBitV2.S7).angle = angle
    motorbit.servo(MotorBitV2.S8).angle = angle
    print('angle:', angle)
    time.sleep(1)

    angle = 90
    motorbit.servo(MotorBitV2.S1).angle = angle
    motorbit.servo(MotorBitV2.S2).angle = angle
    motorbit.servo(MotorBitV2.S3).angle = angle
    motorbit.servo(MotorBitV2.S4).angle = angle
    motorbit.servo(MotorBitV2.S5).angle = angle
    motorbit.servo(MotorBitV2.S6).angle = angle
    motorbit.servo(MotorBitV2.S7).angle = angle
    motorbit.servo(MotorBitV2.S8).angle = angle
    print('angle:', angle)
    time.sleep(1)

    angle = 180
    motorbit.servo(MotorBitV2.S1).angle = angle
    motorbit.servo(MotorBitV2.S2).angle = angle
    motorbit.servo(MotorBitV2.S3).angle = angle
    motorbit.servo(MotorBitV2.S4).angle = angle
    motorbit.servo(MotorBitV2.S5).angle = angle
    motorbit.servo(MotorBitV2.S6).angle = angle
    motorbit.servo(MotorBitV2.S7).angle = angle
    motorbit.servo(MotorBitV2.S8).angle = angle
    print('angle:', angle)
    time.sleep(1)

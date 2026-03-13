import machine
from stepper_motor import StepperMotor
import time

stepper_motor = StepperMotor(pin_a=machine.Pin(14, machine.Pin.OUT),
                             pin_b=machine.Pin(15, machine.Pin.OUT),
                             pin_c=machine.Pin(16, machine.Pin.OUT),
                             pin_d=machine.Pin(17, machine.Pin.OUT))

stepper_motor.excitation = StepperMotor.HALF_PHASE_EXCITATION  #设置相位激励模式
stepper_motor.rpm = 10  #设置速度，速度不宜过快，否则会丢步无法转动，单位RPM

start_time = time.ticks_ms()
print_time = time.ticks_ms()
forward = True
print('run forward')

while True:
    stepper_motor.tick()

    if forward is None:
        stepper_motor.stop()
    elif forward:
        stepper_motor.run_forward()
    else:
        stepper_motor.run_backward()

    if time.ticks_ms() - start_time > 1000:  #超过1s转向或者停止
        start_time = time.ticks_ms()

        if forward is None:
            forward = True
            print('run forward')
        elif forward:
            forward = False
            print('run backward')
        else:
            forward = None
            print('stop')

    if time.ticks_ms() - print_time > 200:  #每隔一段时间打印当前位置
        print_time = time.ticks_ms()
        print(stepper_motor.current_position)

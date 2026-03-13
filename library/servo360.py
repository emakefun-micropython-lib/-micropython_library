import machine


class Servo360:

    def __init__(self, pin: int) -> None:
        self.pwm = machine.PWM(machine.Pin(pin, machine.Pin.OUT),
                               freq=50,
                               duty=0)

    def stop(self):
        self.pwm.duty(int(1.5 / 20 * 1023))

    def start_forward(self):
        self.pwm.duty(int(0.5 / 20 * 1023))

    def start_reverse(self):
        self.pwm.duty(int(2.5 / 20 * 1023))

    def run_speed(self, speed: int) -> None:
        speed = max(-100, speed)
        speed = min(100, speed)

        self.pwm.duty(int((1.5 + speed / 100) / 20 * 1023))

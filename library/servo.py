import machine


class Servo:

    def __init__(self,
                 pin: int,
                 max_rotation_angle: int = 180,
                 min_pulse_width_us=500,
                 max_pulse_width_us=2500,
                 pwm_frequency=50) -> None:
        self._max_rotation_angle = float(max_rotation_angle)
        self._min_pulse_width_ns = min_pulse_width_us * 1000
        self._pulse_width_range_ns = max_pulse_width_us * 1000 - self._min_pulse_width_ns
        self._pwm = machine.PWM(machine.Pin(pin),
                                freq=round(pwm_frequency),
                                duty=0)

    @property
    def angle() -> None:
        raise NotImplementedError()

    @angle.setter
    def angle(self, angle):
        if angle < 0 or angle > self._max_rotation_angle:
            raise ValueError(
                f'{angle} is out of range for angle (0 - {self._max_rotation_angle})'
            )

        self._pwm.duty_ns(
            round(self._min_pulse_width_ns + angle / self._max_rotation_angle *
                  self._pulse_width_range_ns))

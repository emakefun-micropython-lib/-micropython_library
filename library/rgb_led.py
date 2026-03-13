import machine


class RgbLed:

    def __init__(self, pin_r, pin_g, pin_b) -> None:
        self._r = machine.PWM(pin_r, freq=1000)
        self._g = machine.PWM(pin_g, freq=1000)
        self._b = machine.PWM(pin_b, freq=1000)

        self._r.duty(0)
        self._g.duty(0)
        self._b.duty(0)

    def rgb(self, r, g, b) -> None:
        self._r.duty(int(r / 255.0 * 1023))
        self._g.duty(int(g / 255.0 * 1023))
        self._b.duty(int(b / 255.0 * 1023))

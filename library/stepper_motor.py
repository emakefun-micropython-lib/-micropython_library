import time
from micropython import const


class StepperMotor:

    MODE_NONE = const(0)
    MODE_RUN_FORWARD = const(1)
    MODE_RUN_BACKWARD = const(2)
    MODE_RUN_WITH_POSITION = const(3)

    SINGLE_PHASE_FULL_STEP_EXCITATION = const(0)
    TWO_PHASE_FULL_STEP_EXCITATION = const(1)
    HALF_PHASE_EXCITATION = const(2)

    STEPS = (
        (   #A, B, C, D
            (1, 0, 0, 0),
            (0, 1, 0, 0),
            (0, 0, 1, 0),
            (0, 0, 0, 1),
        ),
        (
            (1, 1, 0, 0),
            (0, 1, 1, 0),
            (0, 0, 1, 1),
            (1, 0, 0, 1),
        ),
        (
            (1, 0, 0, 0),
            (1, 1, 0, 0),
            (0, 1, 0, 0),
            (0, 1, 1, 0),
            (0, 0, 1, 0),
            (0, 0, 1, 1),
            (0, 0, 0, 1),
            (1, 0, 0, 1),
        ),
    )

    def __init__(self, pin_a, pin_b, pin_c, pin_d) -> None:
        self._pin_ins = (pin_a, pin_b, pin_c, pin_d)
        for pin in self._pin_ins:
            pin.value(1)
        self._excitation = StepperMotor.HALF_PHASE_EXCITATION
        self._current_step = 0
        self._target_step = 0
        self._mode = StepperMotor.MODE_NONE
        self._last_step_time_us = -1
        self._rpm = 10
        self._step_us = 2000
        self._step_values = StepperMotor.STEPS[self._excitation]
        self._update_step_us()

    @property
    def excitation(self):
        return self._excitation

    @excitation.setter
    def excitation(self, excitation):
        self._excitation = excitation
        self._step_values = StepperMotor.STEPS[self._excitation]
        self._update_step_us()

    @property
    def rpm(self):
        return self._rpm

    @rpm.setter
    def rpm(self, rpm):
        if self._rpm <= 0:
            raise ValueError(f'{rpm} is not positive value')

        self._rpm = float(rpm)
        self._update_step_us()

    def _update_step_us(self):
        self._step_us = (60 * 1000 * 1000) / (self._rpm * 512 *
                                              len(self._step_values))

    def _position_to_step(self, position):
        return round(position * 512.0 * len(self._step_values) / 360)

    def _step_to_position(self, step):
        return step * 360.0 / len(self._step_values) / 512

    @property
    def reached_target_position(self):
        return self._mode == StepperMotor.MODE_NONE

    @property
    def current_position(self):
        return self._step_to_position(self._current_step)

    @current_position.setter
    def current_position(self, current_position):
        self._current_step = self._position_to_step(current_position)

    @property
    def target_position(self):
        return self._target_position

    def move(self, position):
        self.target_position = self.current_position + position

    @target_position.setter
    def target_position(self, target_position):
        self._target_position = float(target_position)
        self._mode = StepperMotor.MODE_RUN_WITH_POSITION
        self._target_step = self._position_to_step(self._target_position)

    def run_forward(self):
        self._mode = StepperMotor.MODE_RUN_FORWARD

    def run_backward(self):
        self._mode = StepperMotor.MODE_RUN_BACKWARD

    def stop(self):
        self._mode = StepperMotor.MODE_NONE
        for pin in self._pin_ins:
            pin.value(1)

    def tick(self):
        if self._last_step_time_us != -1 and time.ticks_us(
        ) - self._last_step_time_us < self._step_us:
            return

        self._last_step_time_us = time.ticks_us()

        if self._mode == StepperMotor.MODE_RUN_WITH_POSITION:
            if self._target_step > self._current_step:
                self._current_step += 1
            elif self._target_step < self._current_step:
                self._current_step -= 1
            if self._current_step == self._target_step:
                self._mode = StepperMotor.MODE_NONE
        elif self._mode == StepperMotor.MODE_RUN_FORWARD:
            self._current_step += 1
        elif self._mode == StepperMotor.MODE_RUN_BACKWARD:
            self._current_step -= 1

        current_step = self._current_step % len(self._step_values)
        if current_step < 0:
            current_step += len(self._step_values)

        step_value = self._step_values[current_step]
        for i in range(4):
            self._pin_ins[i].value(step_value[i])

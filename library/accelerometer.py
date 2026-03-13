from micropython import const
import time


class Accelerometer:
    _SHAKE_TOLERANCE: int = const(500)
    _SHAKE_SAMPLE_INTERVAL: int = const(10)
    _SHAKE_SAMPLE_SIZE: int = const(10)
    _FREE_FALL_TOLERANCE: int = const(400)
    _TILT_TOLERANCE: int = const(200)

    POSTURE_NONE: int = const(0)
    POSTURE_X_POSITIVE_TILT: int = const(1)
    POSTURE_X_NEGATIVE_TILT: int = const(2)
    POSTURE_Y_POSITIVE_TILT: int = const(3)
    POSTURE_Y_NEGATIVE_TILT: int = const(4)
    POSTURE_FACE_UP: int = const(5)
    POSTURE_FACE_DOWN: int = const(6)
    POSTURE_FREE_FALL: int = const(7)
    # POSTURE_3G = const(8)
    # POSTURE_6G = const(9)
    # POSTURE_8G = const(10)
    POSTURE_SHAKE: int = const(11)

    def __init__(self) -> None:
        self._current_posture = Accelerometer.POSTURE_NONE
        self._last_posture = Accelerometer.POSTURE_NONE
        self._posture_changed_time_us = 0
        self._last_shake_detected_time = 0
        self._posture_changed = False
        self._x = 0
        self._y = 0
        self._z = 0
        self._x_samples = []
        self._y_samples = []
        self._z_samples = []
        self._sample_completed = False
        self._last_sample_time = None
        self._shake_detected = False

    def _instantaneous_posture(self, x, y, z):
        if x == 0 and y == 0 and z == 0:
            return Accelerometer.POSTURE_NONE

        if self._detect_shake(x, y, z):
            return Accelerometer.POSTURE_SHAKE

        force = x * x + y * y + z * z

        if force < Accelerometer._FREE_FALL_TOLERANCE * Accelerometer._FREE_FALL_TOLERANCE:
            return Accelerometer.POSTURE_FREE_FALL

        if x < -1000 + Accelerometer._TILT_TOLERANCE:
            return Accelerometer.POSTURE_X_POSITIVE_TILT
        elif x > 1000 - Accelerometer._TILT_TOLERANCE:
            return Accelerometer.POSTURE_X_NEGATIVE_TILT
        elif y < -1000 + Accelerometer._TILT_TOLERANCE:
            return Accelerometer.POSTURE_Y_POSITIVE_TILT
        elif y > 1000 - Accelerometer._TILT_TOLERANCE:
            return Accelerometer.POSTURE_Y_NEGATIVE_TILT
        elif z < -1000 + Accelerometer._TILT_TOLERANCE:
            return Accelerometer.POSTURE_FACE_DOWN
        elif z > 1000 - Accelerometer._TILT_TOLERANCE:
            return Accelerometer.POSTURE_FACE_UP

        return Accelerometer.POSTURE_NONE

    def _detect_shake(self, x, y, z):
        now = time.ticks_ms()

        if self._last_sample_time is None or now - self._last_sample_time > Accelerometer._SHAKE_SAMPLE_INTERVAL:
            self._x_samples.append(x)
            self._y_samples.append(y)
            self._z_samples.append(z)
            self._last_sample_time = now

            if self._sample_completed == False and len(
                    self._x_samples) == Accelerometer._SHAKE_SAMPLE_SIZE:
                self._sample_completed = True

            if self._sample_completed:
                self._shake_detected = self._detect_shake_by_samples(
                    self._x_samples) or self._detect_shake_by_samples(
                        self._y_samples) or self._detect_shake_by_samples(
                            self._z_samples)
                self._x_samples.pop(0)
                self._y_samples.pop(0)
                self._z_samples.pop(0)

        return self._shake_detected

    def update(self, x, y, z):
        self._x = x
        self._y = y
        self._z = z

        self._posture_changed = False
        posture = self._instantaneous_posture(x, y, z)

        if posture == Accelerometer.POSTURE_SHAKE:
            if self._last_posture != posture:
                self._posture_changed = True
                self._last_posture = posture
            self._current_posture = posture
            return

        if self._current_posture != posture:
            self._current_posture = posture
            self._posture_changed_time_us = time.ticks_us()
        elif self._last_posture != self._current_posture:
            if self._current_posture == Accelerometer.POSTURE_FREE_FALL:
                debounce_duration = 3000
            else:
                debounce_duration = 100000
            if time.ticks_us(
            ) - self._posture_changed_time_us > debounce_duration:
                self._posture_changed = True
                self._last_posture = self._current_posture

    def _detect_shake_by_samples(self, samples):
        max_pos = 0
        min_pos = 0
        for i in range(len(samples)):
            if samples[i] > samples[max_pos]:
                max_pos = i
            if samples[i] < samples[min_pos]:
                min_pos = i

        if samples[max_pos] - samples[min_pos] < Accelerometer._SHAKE_TOLERANCE:
            return False

        first_extremum_pos = min(min_pos, max_pos)
        second_extremum_pos = max(min_pos, max_pos)

        for i in range(0, first_extremum_pos):
            if abs(samples[i] - samples[first_extremum_pos]
                  ) > Accelerometer._SHAKE_TOLERANCE:
                return True

        for i in range(len(samples) - 1, second_extremum_pos, -1):
            if abs(samples[i] - samples[second_extremum_pos]
                  ) > Accelerometer._SHAKE_TOLERANCE:
                return True

        return False

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    @property
    def z(self):
        return self._z

    @property
    def posture(self):
        return self._last_posture

    @property
    def posture_changed(self):
        return self._posture_changed

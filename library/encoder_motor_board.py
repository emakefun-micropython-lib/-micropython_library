import struct
from micropython import const


class EncoderMotorBoard:
    DEFAULT_I2C_ADDRESS: int = const(0x09)

    _GET_VERSION: int = const(0)
    _RESET: int = const(1)
    _STOP: int = const(2)
    _RUN_PWM: int = const(3)
    _RUN_SPEED: int = const(4)
    _MOVE_POSITION_TO: int = const(5)
    _MOVE_POSITION: int = const(6)
    _SET_SPEED_PID: int = const(7)
    _SET_POSITION_PID: int = const(8)
    _SET_REDUCTION_RATIO: int = const(9)
    _SET_AB_PPR: int = const(10)
    _SET_CURRENT_POSITION: int = const(11)
    _GET_CURRENT_SPEED: int = const(12)
    _GET_CURRENT_POSITION: int = const(13)
    _QUERY_IS_TARGET_POSITION_REACHED: int = const(14)
    _GET_SPEED_PID: int = const(15)
    _GET_POSITION_PID: int = const(16)
    _GET_REDUCTION_RATION: int = const(17)
    _GET_AB_PPR: int = const(18)
    _GET_CURRENT_PWM: int = const(19)
    _SET_POSITIVE_B_LEVEL: int = const(20)
    _GET_POSITIVE_B_LEVEL: int = const(21)

    _ENCODER_MOTOR_NUM: int = const(4)

    class EncoderMotor:

        def __init__(self, id, i2c, i2c_address) -> None:
            self._id = id
            self._i2c = i2c
            self._i2c_address = i2c_address

        def reset(self) -> None:
            """重置编码电机"""
            self._i2c.writeto(self._i2c_address,
                              bytes([EncoderMotorBoard._RESET, self._id]))

        @property
        def index(self):
            return self._id

        @property
        def reduction_ratio(self):
            """获取减速比

            Returns:
                float: 减速比
            """
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._GET_REDUCTION_RATION, self._id]))
            return self._i2c.readfrom(self._i2c_address, 1)[0]

        @reduction_ratio.setter
        def reduction_ratio(self, value):
            """设置减速比

            Args:
                ratio (float): 减速比
            """
            self._i2c.writeto(
                self._i2c_address,
                bytes([
                    EncoderMotorBoard._SET_REDUCTION_RATIO, self._id,
                    int(value)
                ]))

        @property
        def ab_ppr(self):
            self._i2c.writeto(self._i2c_address,
                              bytes([EncoderMotorBoard._GET_AB_PPR, self._id]))
            return self._i2c.readfrom(self._i2c_address, 1)[0]

        @ab_ppr.setter
        def ab_ppr(self, value):
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._SET_AB_PPR, self._id,
                       int(value)]))

        @property
        def current_position(self):
            """获取当前位置

            Returns:
                int: 当前位置，单位为角度
            """
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._GET_CURRENT_POSITION, self._id]))
            return struct.unpack("<i", self._i2c.readfrom(self._i2c_address,
                                                          4))[0]

        @current_position.setter
        def current_position(self, position: int) -> None:
            """设置当前位置

            Args:
                position (int): 当前位置，单位为角度
            """
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._SET_CURRENT_POSITION, self._id]) +
                struct.pack("<i", position))

        @property
        def current_pwm(self) -> None:
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._GET_CURRENT_PWM, self._id]))
            return struct.unpack("<h", self._i2c.readfrom(self._i2c_address,
                                                          2))[0]

        def run_pwm(self, pwm) -> None:
            """以指定PWM值运行电机

            Args:
                pwm (int): PWM值
            """
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._RUN_PWM, self._id]) +
                struct.pack("<h", pwm))

        def move_position_to(self, position: int, speed: float) -> None:
            """移动到指定位置

            Args:
                position (int): 目标位置，单位为角度
                speed (float): 速度，单位为rpm
            """
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._MOVE_POSITION_TO, self._id]) +
                struct.pack("<i", position) + struct.pack("<h", int(speed)))

        def move_position(self, position: int, speed: float) -> None:
            """移动到相对位置

            Args:
                position (int): 相对位置，单位为角度
                speed (float): 速度，单位为rpm
            """
            self._i2c.writeto(
                self._i2c_address,
                bytes((EncoderMotorBoard._MOVE_POSITION, self._id)) +
                struct.pack("<i", position) + struct.pack("<h", int(speed)))

        def run_speed(self, speed: int) -> None:
            """以指定速度运动

            Args:
                speed (float): 速度，单位为rpm
            """

            if speed == 0:
                self._i2c.writeto(self._i2c_address,
                                  bytes([EncoderMotorBoard._STOP, self._id]))
            else:
                self._i2c.writeto(
                    self._i2c_address,
                    bytes([EncoderMotorBoard._RUN_SPEED, self._id]) +
                    struct.pack("<h", speed))

        @property
        def speed_pid(self) -> tuple:
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._GET_SPEED_PID, self._id]))
            pid = struct.unpack("<HHH",
                                self._i2c.readfrom(self._i2c_address, 6))
            return (pid[0] / 100.0, pid[1] / 100.0, pid[2] / 100.0)

        @speed_pid.setter
        def speed_pid(self, pid: tuple):
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._SET_SPEED_PID, self._id]) +
                struct.pack("<HHH", int(pid[0] * 100), int(pid[1] * 100),
                            int(pid[2] * 100)))

        @property
        def position_pid(self) -> tuple:
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._GET_POSITION_PID, self._id]))
            pid = struct.unpack("<HHH",
                                self._i2c.readfrom(self._i2c_address, 6))
            return (pid[0] / 100.0, pid[1] / 100.0, pid[2] / 100.0)

        @position_pid.setter
        def position_pid(self, pid):
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._SET_POSITION_PID, self._id]) +
                struct.pack("<HHH", int(pid[0] * 100), int(pid[1] * 100),
                            int(pid[2] * 100)))

        @property
        def current_speed(self) -> float:
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._GET_CURRENT_SPEED, self._id]))
            return struct.unpack("<i", self._i2c.readfrom(self._i2c_address,
                                                          4))[0] / 100.0

        @property
        def is_target_position_reached(self) -> bool:
            self._i2c.writeto(
                self._i2c_address,
                bytes([
                    EncoderMotorBoard._QUERY_IS_TARGET_POSITION_REACHED,
                    self._id
                ]))
            return self._i2c.readfrom(self._i2c_address, 1)[0]

        @property
        def positive_b_level(self):
            self._i2c.writeto(
                self._i2c_address,
                bytes([EncoderMotorBoard._GET_POSITIVE_B_LEVEL, self._id]))
            return self._i2c.readfrom(self._i2c_address, 1)[0]

        @positive_b_level.setter
        def positive_b_level(self, value):
            self._i2c.writeto(
                self._i2c_address,
                bytes(
                    [EncoderMotorBoard._SET_POSITIVE_B_LEVEL, self._id, value]))

    def __init__(self, i2c, i2c_address=DEFAULT_I2C_ADDRESS) -> None:
        self._i2c = i2c
        self._i2c_address = i2c_address
        self._encoder_motors = []
        for i in range(EncoderMotorBoard._ENCODER_MOTOR_NUM):
            encoder_motor = EncoderMotorBoard.EncoderMotor(i, i2c, i2c_address)
            encoder_motor.reset()
            self._encoder_motors.append(encoder_motor)

    def __getitem__(self, index):
        return self._encoder_motors[index]

    @property
    def version(self):
        self._i2c.writeto(self._i2c_address,
                          bytes([EncoderMotorBoard._GET_VERSION]))
        return self._i2c.readfrom(self._i2c_address, 1)[0]

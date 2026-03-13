from encoder_motor_board import EncoderMotorBoard
import machine

i2c = machine.I2C(0, sda=21, scl=22)
encoder_motor_board = EncoderMotorBoard(i2c, i2c_address=0x09)

for encoder_motor in encoder_motor_board:
    encoder_motor.ab_ppr = 12
    encoder_motor.reduction_ratio = 45
    encoder_motor.positive_b_level = 1

encoder_motor_board[0].move_position_to(360, 100)
encoder_motor_board[1].move_position_to(720, 120)
encoder_motor_board[2].move_position_to(1080, 80)
encoder_motor_board[3].move_position_to(-360, 100)

while True:
    for encoder_motor in encoder_motor_board:
        print(
            'index: %02u' % encoder_motor.index,
            'current speed:%7.2f' % encoder_motor.current_speed,
            ", current position:%8d" % encoder_motor.current_position,
            ", current pwm:%4d" % encoder_motor.current_pwm,
            ", is target position reached:%u" %
            encoder_motor.is_target_position_reached)

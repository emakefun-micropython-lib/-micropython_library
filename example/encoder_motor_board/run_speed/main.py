from encoder_motor_board import EncoderMotorBoard
import machine

i2c = machine.I2C(0, sda=21, scl=22)
encoder_motor_board = EncoderMotorBoard(i2c, i2c_address=0x09)

for encoder_motor in encoder_motor_board:
    encoder_motor.ab_ppr = 12
    encoder_motor.reduction_ratio = 45
    encoder_motor.positive_b_level = 1

while True:
    encoder_motor_board[0].run_speed(100)
    encoder_motor_board[1].run_speed(-100)
    encoder_motor_board[2].run_speed(200)
    encoder_motor_board[3].run_speed(-200)
    for encoder_motor in encoder_motor_board:
        print('index: %02u' % encoder_motor.index,
              'current speed:%7.2f' % encoder_motor.current_speed,
              ", current position:%8d" % encoder_motor.current_position,
              ", current pwm:%4d" % encoder_motor.current_pwm)

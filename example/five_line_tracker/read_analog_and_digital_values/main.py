import machine
from five_line_tracker import FiveLineTracker

i2c = machine.I2C(0, sda=21, scl=22)
five_line_tracker = FiveLineTracker(i2c, i2c_address=0x50)

five_line_tracker.sensitivity = 200

while True:
    print('digital values:', five_line_tracker.analog_values,
          ', analog values:{:#04x}'.format(five_line_tracker.digital_values))

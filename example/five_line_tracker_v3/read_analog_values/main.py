import machine
from five_line_tracker_v3 import FiveLineTrackerV3

i2c = machine.I2C(0, sda=21, scl=22)

five_line_tracker = FiveLineTrackerV3(i2c, i2c_address=0x50)

while True:
    print('analog values:', five_line_tracker.analog_values)

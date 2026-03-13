import tm1650
from micropython import const


class Tm1650FourDigitLed:
    SEGMENT_A = 0
    SEGMENT_B = 1
    SEGMENT_C = 2
    SEGMENT_D = 3
    SEGMENT_E = 4
    SEGMENT_F = 5
    SEGMENT_G = 6
    SEGMENT_DP = 7

    _NUMBER_TABLE: tuple = const((
        0x3F,  # 0
        0x06,  # 1 
        0x5B,  # 2
        0x4F,  # 3
        0x66,  # 4
        0x6D,  # 5
        0x7D,  # 6
        0x07,  # 7 
        0x7F,  # 8
        0x6F,  # 9
        0x77,  # A
        0x7C,  # b
        0x39,  # C
        0x5E,  # d
        0x79,  # e  
        0x71,  # F
    ))

    _DIGIT_NUMBER: int = const(4)

    def __init__(self, i2c) -> None:
        """Construct class, initialize display"""

        self._tm1650 = tm1650.Tm1650(i2c=i2c)

    def brightness(self, brightness: int) -> None:
        """Set display brightness 0-7"""

        self._tm1650.brightness(brightness)

    def clear(self) -> None:
        """Clear display buffer"""

        self._tm1650.clear()

    def power_on(self) -> None:
        """Turn on display power"""

        self._tm1650.power_on()

    def power_off(self) -> None:
        """Turn off display power"""

        self._tm1650.power_off()

    def show_digit_number(self,
                          position: int,
                          number: int,
                          dot: bool = False) -> None:
        """
        Show number at given position
        
        Parameters:
            position: Digit position 0-3
            number: Number to show, 0-F
            dot: Show decimal point
        """

        self._tm1650[position] = Tm1650FourDigitLed._NUMBER_TABLE[number] | (
            dot << 7)
        self._tm1650.write()

    def show_number(self,
                    number: (int, float),
                    base: int = 10,
                    fractional_part_digits: int = 2) -> None:
        """
        Show integer/float number on display
        
        Parameters:
            number: Number to show
            base: Numeric base
            fractional_part_digits: Fractional part digit count  
        
        Raises:
            TypeError if number not int/float
        """

        if not isinstance(number, (int, float)):
            raise TypeError("number be of type int or float")

        if base != 10:
            fractional_part_digits = 0

        if isinstance(number, (int)):
            fractional_part_digits = 0

        numeric_digits = Tm1650FourDigitLed._DIGIT_NUMBER

        is_negative: bool = False

        if number < 0:
            numeric_digits -= 1
            number = -number
            is_negative = True

        limit_value = 1
        for i in range(numeric_digits):
            limit_value *= base

        to_int_factor = 1.0
        for i in range(fractional_part_digits):
            to_int_factor *= base

        display_number = int(number * to_int_factor + 0.5)
        while display_number >= limit_value:
            fractional_part_digits -= 1
            to_int_factor /= base
            display_number = int(number * to_int_factor + 0.5)

        if to_int_factor < 1:
            self._show_error()
            return

        position = Tm1650FourDigitLed._DIGIT_NUMBER - 1

        index = 0
        while index <= fractional_part_digits or display_number > 0 or position == Tm1650FourDigitLed._DIGIT_NUMBER - 1:
            display_decimal = (fractional_part_digits != 0 and
                               index == fractional_part_digits)
            self._tm1650[position] = Tm1650FourDigitLed._NUMBER_TABLE[int(
                display_number % base)] | (display_decimal << 7)
            position -= 1
            display_number = int(display_number / base)
            index += 1

        if is_negative:
            self._tm1650[position] = 0x40
            position -= 1

        while position >= 0:
            self._tm1650[position] = 0x00
            position -= 1

        self._tm1650.write()

    def _show_error(self):
        """Show error state (All 'E' values)"""

        for i in range(Tm1650FourDigitLed._DIGIT_NUMBER):
            self._tm1650[i] = 0x40
        self._tm1650.write()


    def segment_on(self, position, segment):
        self._tm1650[position] |= 1 << segment
        self._tm1650.write()

    def segment_off(self, position, segment):
        self._tm1650[position] &= ~(1 << segment)
        self._tm1650.write()
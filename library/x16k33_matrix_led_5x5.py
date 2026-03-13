import x16k33
import font_5x5
import time


class X16k33MatrixLed5x5(x16k33.X16k33):

    def show_number(self, number: int) -> None:
        """
        Show integer number
        
        Parameters:
            number: Number to show  
        """

        self.show_string(str(number))

    def show_string(self, string: str) -> None:
        """
        Show text string 
        
        Parameters:
            string: String to show
        """

        length = len(string)

        if length <= 1:
            self._write(font_5x5.FONT_5X5[ord(string) - 32])
        else:
            current = (0, 0, 0, 0, 0)
            for i in range(length + 1):
                if i >= length:
                    next = (0, 0, 0, 0, 0)
                else:
                    next = font_5x5.FONT_5X5[ord(string[i]) - 32]

                for j in range(5):
                    current = current[1:5] + next[j:j + 1]
                    self._write(current)
                    time.sleep_ms(150)
            self.clear()

    def show_leds(self, leds: str) -> None:
        """
        Show LED pattern
        
        Parameters:
            leds: LED grid spec as string  
        """

        leds = leds.replace(" ", "").replace("\n", "")
        data = bytearray()
        for column in range(5):
            byte = 0
            for row in range(5):
                byte |= (1 if leds[row * 5 + column] == '#' else 0) << row
            data.append(byte)
        self._write(data)

    def show_icon(self, icon_data: bytes) -> None:
        """
        Show icon from byte array
        
        Parameters:
            icon_data: Icon data  
        """

        self._write(icon_data)

    def show_arrow(self, arrow_data: bytes) -> None:
        """
        Show arrow icon
        
        Parameters:
            arrow_data: Arrow icon data
        """

        self._write(arrow_data)

    def _write(self, data) -> None:
        for i in range(len(data)):
            self[i << 1] = (data[i] << 3) & 0xFF
            self[(i << 1) + 1] = 0x00
        self.write()

from micropython import const


class Tts:
    DEFAULT_I2C_ADDRESS: int = const(0x40)

    def __init__(self, i2c, i2c_address=DEFAULT_I2C_ADDRESS) -> None:
        self._i2c = i2c
        self._i2c_address = i2c_address

    def speak(self, text) -> None:
        text_bytes = bytes(text, "utf8")
        self._i2c.writeto(
            self._i2c_address,
            bytes([0xFD, 0x00, len(text_bytes) + 2, 0x01, 0x04]) + text_bytes)

    def speak_from_cache(self, count=1) -> None:
        count = min(max(1, count), 15)
        self._i2c.writeto(self._i2c_address,
                          bytes([0xFD, 0x00, 0x02, 0x32, (count << 4) | 0x04]))

    def push_text_to_cache(self, text, cache_index):
        text_bytes = bytes(text, "utf8")
        self._i2c.writeto(
            self._i2c_address,
            bytes([0xFD, 0x00,
                   len(text_bytes) + 2, 0x31, cache_index]) + text_bytes)

    def stop(self):
        self._i2c.writeto(self._i2c_address, bytes([0xFD, 0x00, 0x01, 0x02]))

    def pause(self):
        self._i2c.writeto(self._i2c_address, bytes([0xFD, 0x00, 0x01, 0x03]))

    def resume(self):
        self._i2c.writeto(self._i2c_address, bytes([0xFD, 0x00, 0x01, 0x04]))

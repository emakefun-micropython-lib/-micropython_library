import time
import struct

from micropython import const


class SpeechRecognizer:
    DEFAULT_I2C_ADDRESS: int = const(0x30)

    MAX_KEYWORD_DATA_BYTES: int = const(50)

    RECOGNITION_AUTO: int = const(0)
    BUTTON_TRIGGER: int = const(1)
    KEYWORD_TRIGGER: int = const(2)
    KEYWORD_OT_BUTTON_TRIGGER: int = const(3)

    EVENT_NONE: int = const(0)
    EVENT_START_WAITING_FOR_TRIGGER: int = const(1)
    EVENT_BUTTON_TRIGGERED: int = const(2)
    EVENT_KEYWORD_TRIGGERED: int = const(3)
    EVENT_START_RECOGNIZING: int = const(4)
    EVENT_SPEECH_RECOGNIZED: int = const(5)
    EVENT_SPEECH_RECOGNITION_TIMED_OUT: int = const(6)

    _MEMORY_ADDRESS_VERSION: int = const(0x00)
    _MEMORY_ADDRESS_BUSY: int = const(0x01)
    _MEMORY_ADDRESS_RESET: int = const(0x02)
    _MEMORY_ADDRESS_RECOGNITION_MODE: int = const(0x03)
    _MEMORY_ADDRESS_RESULT: int = const(0x04)
    _MEMORY_ADDRESS_EVENT: int = const(0x06)
    _MEMORY_ADDRESS_TIMEOUT: int = const(0x08)
    _MEMORY_ADDRESS_KEYWORD_INDEX: int = const(0x0C)
    _MEMORY_ADDRESS_KEYWORD_DATA: int = const(0x0D)
    _MEMORY_ADDRESS_KEYWORD_LENGTH: int = const(0x3F)
    _MEMORY_ADDRESS_ADD_KEYWORD: int = const(0x40)
    _MEMORY_ADDRESS_RECOGNIZE: int = const(0x41)

    def __init__(self, i2c, i2c_address=DEFAULT_I2C_ADDRESS):
        self._i2c = i2c
        self._i2c_address = i2c_address
        self.reset()

    def _wait_until_idle(self):
        while True:
            if self._i2c.readfrom_mem(self._i2c_address,
                                      SpeechRecognizer._MEMORY_ADDRESS_BUSY,
                                      1)[0] == 0:
                break
            time.sleep(0.001)

    def reset(self):
        self._wait_until_idle()
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_RESET,
                              bytes([1]))

    def version(self):
        return self._i2c.readfrom_mem(self._i2c_address,
                                      SpeechRecognizer._MEMORY_ADDRESS_VERSION,
                                      1)[0]

    def set_recognition_mode(self, mode):
        self._wait_until_idle()
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_RECOGNITION_MODE,
                              bytes([mode]))

    def set_timeout(self, timeout_ms):
        self._wait_until_idle()
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_RECOGNITION_MODE,
                              struct.pack("<H", timeout_ms))

    def add_keyword(self, index: int, keyword: str):
        keyword_bytes = bytes(keyword, "utf8")
        if len(keyword_bytes) > SpeechRecognizer.MAX_KEYWORD_DATA_BYTES:
            raise ValueError("the keyword length is longer than 50 bytes")

        self._wait_until_idle()
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_KEYWORD_INDEX,
                              bytes([index]))
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_KEYWORD_DATA,
                              keyword_bytes)
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_KEYWORD_LENGTH,
                              bytes([len(keyword_bytes)]))
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_ADD_KEYWORD,
                              bytes([1]))

    def recognize(self) -> int:
        self._wait_until_idle()
        self._i2c.writeto_mem(self._i2c_address,
                              SpeechRecognizer._MEMORY_ADDRESS_RECOGNIZE,
                              bytes([1]))

    def result(self) -> int:
        return struct.unpack(
            "<h",
            self._i2c.readfrom_mem(self._i2c_address,
                                   SpeechRecognizer._MEMORY_ADDRESS_RESULT,
                                   2))[0]

    def get_event(self):
        return self._i2c.readfrom_mem(self._i2c_address,
                                      SpeechRecognizer._MEMORY_ADDRESS_EVENT,
                                      1)[0]

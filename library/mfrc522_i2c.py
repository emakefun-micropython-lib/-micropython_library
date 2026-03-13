import time
from micropython import const


class Mfrc522I2c:
    STATUS_OK: int = const(1)  # Success
    STATUS_ERROR: int = const(2)  # Error in communication
    STATUS_COLLISION: int = const(3)  # Collision detected
    STATUS_TIMEOUT: int = const(4)  # Timeout in communication.
    STATUS_NO_ROOM: int = const(5)  # A buffer is not big enough.
    STATUS_INTERNAL_ERROR: int = const(
        6)  # Internal error in the code. Should not happen ;-)
    STATUS_INVALID: int = const(7)  # Invalid argument.
    STATUS_CRC_WRONG: int = const(8)  # The CRC_A does not match
    STATUS_MIFARE_NACK: int = const(9)  # A MIFARE PICC responded with NAK.

    _COMMAND_REG: int = const(0x01)
    _COM_IRQ_REG: int = const(0x04)
    _DIV_IRQ_REG: int = const(0x05)
    _ERROR_REG: int = const(0x06)
    _FIFO_DATA_REG: int = const(0x09)
    _FIFO_LEVEL_REG: int = const(0x0A)
    _CONTROL_REG: int = const(0x0C)
    _BIT_FRAMING_REG: int = const(0x0D)
    _COLL_REG: int = const(0x0E)
    _MODE_REG: int = const(0x11)
    _TX_CONTROL_REG: int = const(0x14)
    _TX_ASK_REG: int = const(0x15)
    _CRC_RESULT_REG_H: int = const(
        0x21)  # shows the MSB and LSB values of the CRC calculation
    _CRC_RESULT_REG_L: int = const(0x22)
    _T_MODE_REG: int = const(0x2A)
    _T_PRESCALER_REG: int = const(0x2B)
    _T_RELOAD_REG_H: int = const(0x2C)
    _T_RELOAD_REG_L: int = const(0x2D)

    _PCD_IDLE: int = const(0x00)
    _PCD_CALC_CRC: int = const(0x03)
    _PCD_TRANSCEIVE: int = const(0x0C)
    _PCD_SOFT_RESET: int = const(0x0F)

    _PICC_CMD_REQA: int = const(0x26)
    _PICC_CMD_CT: int = const(0x88)
    _PICC_CMD_SEL_CL1: int = const(
        0x93)  # Anti collision/Select, Cascade Level 1
    _PICC_CMD_SEL_CL2: int = const(
        0x95)  # Anti collision/Select, Cascade Level 2
    _PICC_CMD_SEL_CL3: int = const(
        0x97)  # Anti collision/Select, Cascade Level 3

    def __init__(self, i2c, i2c_address=0x28) -> None:
        self._i2c = i2c
        self._i2c_address = i2c_address
        self._uuid = None
        self._last_uuid_time = 0
        self.reset()
        self._write_register(Mfrc522I2c._T_MODE_REG, 0x80)
        self._write_register(Mfrc522I2c._T_PRESCALER_REG, 0xA9)
        self._write_register(Mfrc522I2c._T_RELOAD_REG_H, 0x03)
        self._write_register(Mfrc522I2c._T_RELOAD_REG_L, 0xE8)
        self._write_register(Mfrc522I2c._TX_ASK_REG, 0x40)
        self._write_register(Mfrc522I2c._MODE_REG, 0x3D)
        value = self._read_register(Mfrc522I2c._TX_CONTROL_REG)
        if (value & 0x03) != 0x03:
            self._write_register(Mfrc522I2c._TX_CONTROL_REG, value | 0x03)

    def reset(self):
        self._i2c.writeto_mem(self._i2c_address, Mfrc522I2c._COMMAND_REG,
                              bytes([Mfrc522I2c._PCD_SOFT_RESET]))
        time.sleep_ms(50)

        while (self._i2c.readfrom_mem(self._i2c_address,
                                      Mfrc522I2c._COMMAND_REG, 1)[0] &
               (1 << 4)) != 0:
            pass

    def _clear_register_bit_mask(self, register, mask):
        value = self._read_register(register)
        self._write_register(register, value & (~mask))

    def _set_register_bit_mask(self, register, mask):
        value = self._read_register(register)
        self._write_register(register, value | mask)

    def is_new_card_present(self):
        self._clear_register_bit_mask(Mfrc522I2c._COLL_REG, 0x80)
        result = self._communicate_with_picc(command=Mfrc522I2c._PCD_TRANSCEIVE,
                                             wait_irq=0x30,
                                             send_data=bytes(
                                                 [Mfrc522I2c._PICC_CMD_REQA]),
                                             valid_bits=7,
                                             rx_align=0)
        return result[0] == Mfrc522I2c.STATUS_COLLISION or result[
            0] == Mfrc522I2c.STATUS_OK

    def _read_register(self, register):
        return self._i2c.readfrom_mem(self._i2c_address, register, 1)[0]

    def _write_register(self, register, value):
        self._i2c.writeto_mem(self._i2c_address, register, bytes([value]))

    def _communicate_with_picc(self, command, wait_irq, send_data, valid_bits,
                               rx_align):
        tx_last_bits = valid_bits
        bit_framing = (rx_align << 4) + tx_last_bits

        self._write_register(Mfrc522I2c._COMMAND_REG,
                             Mfrc522I2c._PCD_IDLE)  # Stop any active command.
        self._write_register(Mfrc522I2c._COM_IRQ_REG,
                             0x7F)  # Clear all seven interrupt request bits

        self._set_register_bit_mask(Mfrc522I2c._FIFO_LEVEL_REG, 0x80)
        self._i2c.writeto_mem(self._i2c_address, Mfrc522I2c._FIFO_DATA_REG,
                              send_data)  # Write sendData to the FIFO
        self._write_register(Mfrc522I2c._BIT_FRAMING_REG,
                             bit_framing)  # Write sendData to the FIFO
        self._write_register(Mfrc522I2c._COMMAND_REG,
                             command)  # Execute the command

        if command == Mfrc522I2c._PCD_TRANSCEIVE:
            self._set_register_bit_mask(
                Mfrc522I2c._BIT_FRAMING_REG,
                0x80)  # StartSend=1, transmission of data starts

        i = 2000
        while True:
            n = self._read_register(Mfrc522I2c._COM_IRQ_REG)
            if (n & wait_irq) != 0:
                break

            if (n & 0x01) != 0:
                return (Mfrc522I2c.STATUS_TIMEOUT,)

            i -= 1

            if i == 0:
                return (Mfrc522I2c.STATUS_TIMEOUT,)

        error_reg_value = self._i2c.readfrom_mem(self._i2c_address,
                                                 Mfrc522I2c._ERROR_REG, 1)[0]

        if (error_reg_value & 0x13) != 0:
            return (Mfrc522I2c.STATUS_ERROR,)

        length = self._i2c.readfrom_mem(self._i2c_address,
                                        Mfrc522I2c._FIFO_LEVEL_REG, 1)[0]
        data = self._i2c.readfrom_mem(self._i2c_address,
                                      Mfrc522I2c._FIFO_DATA_REG, length)

        valid_bits = self._i2c.readfrom_mem(
            self._i2c_address, Mfrc522I2c._CONTROL_REG, 1)[0] & 0x07

        # Tell about collisions
        if (error_reg_value & 0x08) != 0:  # CollErr
            return (Mfrc522I2c.STATUS_COLLISION,)

        return (Mfrc522I2c.STATUS_OK, data, valid_bits)

    def _calculate_crc(self, data):
        self._write_register(Mfrc522I2c._COMMAND_REG, Mfrc522I2c._PCD_IDLE)
        self._write_register(Mfrc522I2c._DIV_IRQ_REG, 0x04)
        self._set_register_bit_mask(Mfrc522I2c._FIFO_LEVEL_REG, 0x80)
        self._i2c.writeto_mem(self._i2c_address, Mfrc522I2c._FIFO_DATA_REG,
                              data)
        self._write_register(Mfrc522I2c._COMMAND_REG, Mfrc522I2c._PCD_CALC_CRC)

        i = 5000
        while True:
            n = self._read_register(Mfrc522I2c._DIV_IRQ_REG)

            if n & 0x04 != 0:
                break

            i -= 1
            if i == 0:
                return (Mfrc522I2c.STATUS_TIMEOUT,)

        self._write_register(Mfrc522I2c._COMMAND_REG, Mfrc522I2c._PCD_IDLE)
        return (Mfrc522I2c.STATUS_OK,
                self._read_register(Mfrc522I2c._CRC_RESULT_REG_L),
                self._read_register(Mfrc522I2c._CRC_RESULT_REG_H))

    def read_uuid(self):
        if not self.is_new_card_present():
            if time.ticks_ms() - self._last_uuid_time > 50:
                self._uuid = None
            return self._uuid

        cascade_level = 1
        uid_index = 0
        buffer = bytearray(9)
        use_cascade_tag = False
        valid_bits = 0
        current_level_known_bits = 0
        uuid = bytearray()
        tx_last_bits = 0
        buffer_used = 0
        count = 0
        index = 0

        self._clear_register_bit_mask(Mfrc522I2c._COLL_REG, 0x80)

        uid_complete = False
        while uid_complete is False:
            if cascade_level == 1:
                buffer[0] = Mfrc522I2c._PICC_CMD_SEL_CL1
                uid_index = 0
                use_cascade_tag = (valid_bits != 0) and len(uuid) > 4
            elif cascade_level == 2:
                buffer[0] = Mfrc522I2c._PICC_CMD_SEL_CL2
                uid_index = 3
                use_cascade_tag = (valid_bits != 0) and len(uuid) > 7
            elif cascade_level == 3:
                buffer[0] = Mfrc522I2c._PICC_CMD_SEL_CL3
                uid_index = 6
                use_cascade_tag = False
            else:
                return Mfrc522I2c.STATUS_INTERNAL_ERROR

            current_level_known_bits = valid_bits - (8 * uid_index)
            if current_level_known_bits < 0:
                current_level_known_bits = 0

            index = 2
            if use_cascade_tag:
                buffer[index] = Mfrc522I2c._PICC_CMD_CT
                index += 1

            bytes_to_copy = int(current_level_known_bits / 8) + (0 if (
                current_level_known_bits % 8) == 0 else 1)

            if bytes_to_copy > 0:
                max_bytes = 3 if use_cascade_tag else 4
                if bytes_to_copy > max_bytes:
                    bytes_to_copy = max_bytes

                for count in (0, bytes_to_copy):
                    buffer[index] = uuid[uid_index + count]
                    index += 1

            if use_cascade_tag:
                current_level_known_bits += 8

            select_done = False
            while select_done is False:
                if current_level_known_bits >= 32:
                    buffer[1] = 0x70
                    buffer[6] = buffer[2] ^ buffer[3] ^ buffer[4] ^ buffer[5]
                    result = self._calculate_crc(buffer[:7])
                    if result[0] != Mfrc522I2c.STATUS_OK:
                        return None
                    else:
                        buffer[7] = result[1]
                        buffer[8] = result[2]
                    tx_last_bits = 0
                    buffer_used = 9
                    response_index = 6
                    response_length = 3
                else:
                    tx_last_bits = int(current_level_known_bits % 8)
                    count = int(current_level_known_bits / 8)
                    index = 2 + count
                    buffer[1] = (index << 4) + tx_last_bits
                    buffer_used = index + (0 if tx_last_bits == 0 else 1)
                    response_index = index
                    response_length = len(buffer) - index

                rx_align = tx_last_bits

                self._write_register(Mfrc522I2c._BIT_FRAMING_REG,
                                     (rx_align << 4) + tx_last_bits)
                result = self._communicate_with_picc(
                    command=Mfrc522I2c._PCD_TRANSCEIVE,
                    wait_irq=0x30,
                    send_data=buffer[0:buffer_used],
                    valid_bits=tx_last_bits,
                    rx_align=tx_last_bits)
                if result[0] == Mfrc522I2c.STATUS_COLLISION:
                    value = self._read_register(Mfrc522I2c._COLL_REG)
                    if (value & 0x20) != 0:
                        return None

                    collision_pos = result & 0x1F
                    if collision_pos == 32:
                        collision_pos = 0
                    if collision_pos <= current_level_known_bits:
                        return None

                    current_level_known_bits = collision_pos
                    count = (current_level_known_bits - 1) % 8
                    # The bit to modify
                    index = 1 + int(
                        current_level_known_bits / 8) + (0 if count == 0 else 1)
                    # First byte is index 0.
                    buffer[index] |= (1 << count)

                elif result[0] != Mfrc522I2c.STATUS_OK:
                    return None
                else:
                    response_length = len(result[1])
                    buffer[response_index:response_index +
                           len(result[1])] = result[1]
                    if current_level_known_bits >= 32:
                        select_done = True
                    else:
                        current_level_known_bits = 32

            index = 3 if buffer[2] == Mfrc522I2c._PICC_CMD_CT else 2
            bytes_to_copy = 3 if buffer[2] == Mfrc522I2c._PICC_CMD_CT else 4

            uuid.extend(buffer[index:index + bytes_to_copy])
            index += bytes_to_copy

            if response_length != 3 or tx_last_bits != 0:
                return None

            result = self._calculate_crc(buffer[response_index:response_index +
                                                1])
            if result[0] != Mfrc522I2c.STATUS_OK:
                return None
            buffer[2] = result[1]
            buffer[3] = result[2]

            if buffer[2] != buffer[response_index +
                                   1] or buffer[3] != buffer[response_index +
                                                             2]:
                return None

            if (buffer[response_index] & 0x04) != 0:
                cascade_level += 1
            else:
                uid_complete = True

        self._uuid = uuid
        self._last_uuid_time = time.ticks_ms()
        return self._uuid

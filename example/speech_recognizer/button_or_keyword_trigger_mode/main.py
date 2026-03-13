from speech_recognizer import SpeechRecognizer
import machine

print("setup")

speech_recognizer = SpeechRecognizer(i2c=machine.I2C(0, sda=21, scl=22),
                                     i2c_address=0x30)
speech_recognizer.set_recognition_mode(
    SpeechRecognizer.KEYWORD_OT_BUTTON_TRIGGER)
speech_recognizer.add_keyword(0, "xiao yi xiao yi")
speech_recognizer.add_keyword(1, "bei jing")
speech_recognizer.add_keyword(2, "chong qing")
speech_recognizer.add_keyword(3, "cheng du")
speech_recognizer.add_keyword(4, "shang hai")

print("loop")

while True:
    speech_recognizer.recognize()
    if speech_recognizer.result() >= 0:
        print("speech recognition result:", speech_recognizer.result())

    if speech_recognizer.get_event() != SpeechRecognizer.EVENT_NONE:
        print("event: %d" % speech_recognizer.get_event())

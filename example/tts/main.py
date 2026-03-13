from tts import Tts
import time
import machine

tts = Tts(i2c=machine.I2C(0, sda=21, scl=22), i2c_address=0x40)
tts.speak("一二三四五")

time.sleep(2)
tts.push_text_to_cache("四五六七八", 1)
tts.speak_from_cache()

time.sleep(2)
tts.speak("一二三四五")
time.sleep(1)
tts.pause()
time.sleep(1)
tts.resume()
time.sleep(2)

tts.speak("停止测试停止测试停止测试停止测试")
time.sleep(1.5)
tts.stop()

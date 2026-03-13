import neopixel
import machine

# 32 LED strip connected to X8.
n = neopixel.NeoPixel(machine.Pin(12), 6)

# Draw a red gradient.
for i in range(6):
    n[i] = (255, 255, 255)

# Update the strip.
n.write()

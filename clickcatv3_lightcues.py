from machine import Pin
import utime

ir1 = Pin(16, Pin.IN)
ir2 = Pin(26, Pin.IN)
led1 = Pin(17, Pin.OUT)
led2 = Pin(21, Pin.OUT)

while True:
    if ir1.value() == 0:
        led1.value(1)
    else:
        led1.value(0)
    if ir2.value() == 0:
        led2.value(1)
    else:
        led2.value(0)
    print("foot1:", ir1.value(), "  foot2:", ir2.value())
    utime.sleep(0.2)
# LED1 (red) lights up; LED2 (blue) no response. Light cues removed off system.

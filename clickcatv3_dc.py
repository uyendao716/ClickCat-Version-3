from machine import Pin
import utime

# AIN1 (brown)     -> GP19 = board 1, 16j
# AIN2 (green) -> GP22 = board 1, 12j
ain1 = Pin(19, Pin.OUT)
ain2 = Pin(22, Pin.OUT)

while True:
    ain1.value(1)
    ain2.value(0)
    print("Forward")
    utime.sleep(2)

    ain1.value(0)
    ain2.value(0)
    print("Stop")
    utime.sleep(1)

    ain1.value(0)
    ain2.value(1)
    print("Reverse")
    utime.sleep(2)

    ain1.value(0)
    ain2.value(0)
    print("Stop")
    utime.sleep(1)
# Output satisfied

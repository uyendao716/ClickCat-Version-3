from machine import Pin, PWM
import utime

# Orange (signal) -> GP6 = board 1, row 9, BOOTSEL (9a-9d)
# Red (power)     -> board 2 rail + left
# Brown (GND)      -> board 2 rail - left
servo = PWM(Pin(6))
servo.freq(50)

def set_duty(percent):
    servo.duty_ns(int(percent / 100 * 20_000_000))

while True:
    set_duty(2.5)
    print("0 deg")
    utime.sleep(1)
    set_duty(7.5)
    print("90 deg")
    utime.sleep(1)
    set_duty(12.5)
    print("180 deg")
    utime.sleep(1)
# Output satisfied

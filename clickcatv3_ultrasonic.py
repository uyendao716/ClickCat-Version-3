from machine import Pin
import utime
trigger_pin = Pin(14, Pin.OUT)     # 19a
echo_pin = Pin(15, Pin.IN)         # 20a
while True:
    trigger_pin.value(1)
    utime.sleep_us(10)
    trigger_pin.value(0)
    t0 = utime.ticks_us()
    while not echo_pin.value():
        if utime.ticks_diff(utime.ticks_us(), t0) > 30000:
            break
    if not echo_pin.value():
        print("no echo")
    else:
        start = utime.ticks_us()
        while echo_pin.value():
            if utime.ticks_diff(utime.ticks_us(), start) > 60000:
                break
        t = utime.ticks_diff(utime.ticks_us(), start)
        print(round(0.948 * 0.5 * 34030 * t * 1e-6 + 2.4, 1), "cm")
    utime.sleep(0.2)
# Output satisfied

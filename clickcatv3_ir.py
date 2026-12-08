from machine import Pin
import utime
ir1 = Pin(16, Pin.IN)       # IR foot 1 OUT -> 20j
ir2 = Pin(26, Pin.IN)       # IR foot 2 OUT -> 10j
led1 = Pin(17, Pin.OUT)     # LED foot 1 -> 19j
led2 = Pin(21, Pin.OUT)     # LED foot 2 -> 14j
while True:
    led1.value(1 if ir1.value() == 0 else 0)   # LED 1 on when foot 1 is touched
    led2.value(1 if ir2.value() == 0 else 0)   # LED 2 on when foot 2 is touched
    print("foot1:", "touch" if ir1.value() == 0 else "-", "  foot2:", "touch" if ir2.value() == 0 else "-")
    utime.sleep(0.2)
    
    #foot 1 longer
    #foot 2 shorter
# Output satisfied

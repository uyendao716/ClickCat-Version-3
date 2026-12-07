from machine import Pin, I2C
import utime
led = Pin("LED", Pin.OUT)          # LED on the Pico board
i2c = I2C(0, sda=Pin(0), scl=Pin(1))
print("I2C:", i2c.scan())          # [72] = ADS1115 found
for i in range(5):
    led.toggle()
    utime.sleep(0.3)
    
# Output satisfied
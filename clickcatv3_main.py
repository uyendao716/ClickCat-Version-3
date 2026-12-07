# ClickCat - ME 3902 Open-Ended Project (Courtney Smith, Uyen Dao)
# Raspberry Pi Pico 2, MicroPython (no extra library files needed)
#
# Cat comes within 30 cm -> Play or Tricks, alternating each time
#   Play:   DC motor swings the feather for 1 min; cat stays near for 30 s -> food
#   Tricks: cat touches the button feet (IR) 10 times -> food
#           USE_LIGHTS = True: only the lit foot counts (light cues on GP17/GP21)
#           USE_LIGHTS = False: any foot counts (light cues not installed yet)

# Libraries
from machine import Pin, PWM
import utime
import random

# Constants
SPEED_OF_SOUND = 34030      # cm/s (Module 2)
CAT_DISTANCE = 30           # cm, cat detected when closer than this
SESSION_TIME = 120          # s, Tricks stops after 2 minutes
PLAY_TIME = 60              # s, feather wand plays for 1 minute
PLAY_NEAR_TIME = 30         # s, cat must stay near this long during Play to earn food
GOAL = 10                   # correct touches needed in Tricks
USE_LIGHTS = False          # change to True after the light cues are installed

# GPIO Pins
trigger_pin = Pin(14, Pin.OUT)      # GP14, ultrasonic Trig (19a)
echo_pin = Pin(15, Pin.IN)          # GP15, ultrasonic Echo (20a, through 330/470 ohm divider)
ir1 = Pin(16, Pin.IN)               # GP16, IR sensor in button foot 1 (0 = paw there)
ir2 = Pin(26, Pin.IN)               # GP26, IR sensor in button foot 2
led1 = Pin(17, Pin.OUT)             # GP17, light cue in button foot 1
led2 = Pin(21, Pin.OUT)             # GP21, light cue in button foot 2
ain1 = Pin(19, Pin.OUT)             # GP19, TB6612 AIN1 (16j), feather wand DC motor
ain2 = Pin(22, Pin.OUT)             # GP22, TB6612 AIN2 (12j)
food_servo = PWM(Pin(6))            # GP6, food hatch servo (9a)
food_servo.freq(50)

feet = [(led1, ir1), (led2, ir2)]   # each button foot = one light + one IR sensor


# Servo position, duty cycle in % (Module 3): 2.5 = 0 deg, 7.5 = 90 deg, 12.5 = 180 deg
def set_duty(servo, percent):
    servo.duty_ns(int(percent / 100 * 20_000_000))


# DC motor direction (Module 3, TB6612): 1 = one way, -1 = other way, 0 = stop
def wand(direction):
    if direction == 1:
        ain1.value(1)
        ain2.value(0)
    elif direction == -1:
        ain1.value(0)
        ain2.value(1)
    else:
        ain1.value(0)
        ain2.value(0)


# Ultrasonic distance in cm (Module 2), None if no echo
def get_reading():
    trigger_pin.value(1)
    utime.sleep_us(10)
    trigger_pin.value(0)

    wait_start = utime.ticks_us()
    while not echo_pin.value():
        if utime.ticks_diff(utime.ticks_us(), wait_start) > 30000:
            return None             # no echo
    start_time = utime.ticks_us()
    while echo_pin.value():
        if utime.ticks_diff(utime.ticks_us(), start_time) > 60000:
            return None             # nothing in range
    stop_time = utime.ticks_us()

    time_passed = utime.ticks_diff(stop_time, start_time) * 0.000001
    distance = 0.5 * SPEED_OF_SOUND * time_passed
    return 0.948 * distance + 2.4   # Module 2 calibration


def cat_near():
    d = get_reading()
    return d is not None and d < CAT_DISTANCE


# Give food
def reward():
    set_duty(food_servo, 7.5)       # open hatch
    utime.sleep(0.4)
    set_duty(food_servo, 2.5)       # close hatch
    print("Food dispensed")


# Play: feather wand on the DC motor, cat must stay near
def play():
    print("Play started")
    direction = 1
    move_time = 0.5                 # s before the wand changes direction
    last_move = utime.ticks_ms()
    last_check = utime.ticks_ms()
    start = utime.ticks_ms()
    near_ms = 0
    wand(direction)

    while utime.ticks_diff(utime.ticks_ms(), start) < PLAY_TIME * 1000:
        # change direction after a random time
        if utime.ticks_diff(utime.ticks_ms(), last_move) > move_time * 1000:
            wand(0)                 # stop first to avoid a current spike
            utime.sleep(0.15)
            direction = -direction
            wand(direction)
            move_time = random.choice([0.2, 0.3, 0.5, 0.8])
            last_move = utime.ticks_ms()

        # every 0.2 s, check if the cat is still near
        if utime.ticks_diff(utime.ticks_ms(), last_check) > 200:
            if cat_near():
                near_ms += 200
            last_check = utime.ticks_ms()
        utime.sleep(0.02)

    wand(0)
    print("Cat stayed near for", near_ms // 1000, "s")
    if near_ms >= PLAY_NEAR_TIME * 1000:
        reward()
    else:
        print("Not enough play, no food")


# Tricks: cat touches the button feet
def is_touched(target):
    if USE_LIGHTS:
        return feet[target][1].value() == 0         # only the lit foot counts
    return ir1.value() == 0 or ir2.value() == 0     # any foot counts


def light(target):
    led1.value(0)
    led2.value(0)
    if USE_LIGHTS and target >= 0:      # -1 = all lights off
        feet[target][0].value(1)


def tricks():
    print("Tricks started")
    touches = 0
    start = utime.ticks_ms()
    target = random.randint(0, 1)       # 0 = foot 1, 1 = foot 2
    light(target)
    was_touched = False

    while touches < GOAL and utime.ticks_diff(utime.ticks_ms(), start) < SESSION_TIME * 1000:
        touched = is_touched(target)
        if touched and not was_touched:
            touches += 1
            print("Touch", touches)
            light(-1)                   # lights off
            utime.sleep(0.5)
            target = random.randint(0, 1)
            light(target)               # light a new foot
            touched = is_touched(target)
        was_touched = touched
        utime.sleep(0.02)

    light(-1)
    if touches >= GOAL:
        reward()
    else:
        print("Time up")


# Start: close hatch, stop wand, lights off
set_duty(food_servo, 2.5)
wand(0)
led1.value(0)
led2.value(0)
print("ClickCat ready")

game = "play"
try:
    while True:
        if cat_near():
            print("Cat detected")
            if game == "play":
                play()
                game = "tricks"
            else:
                tricks()
                game = "play"
            utime.sleep(30)         # rest before next game
        utime.sleep(0.1)
except KeyboardInterrupt:
    wand(0)
    led1.value(0)
    led2.value(0)
    food_servo.deinit()
    print("Stopped")
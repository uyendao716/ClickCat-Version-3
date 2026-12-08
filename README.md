**ClickCat** is an interactive enrichment and feeding tower for indoor cats. It detects when a cat comes close, starts a short game, and rewards the cat with food when the game is completed.

ME 3902 Open-Ended Project, Worcester Polytechnic Institute
Team: Courtney Smith, Uyen Dao

Built on a **Raspberry Pi Pico 2 (RP2350)** running **MicroPython**, programmed in **Thonny**. The code is based of the structure of the ME 3902 course modules.

This version is final in context of the course requirement but not the best version of the model.

## How it works

1. **Cat detection:** an HC-SR04 ultrasonic sensor measures distance continuously. When something (cat) is closer than **30 cm**, a game starts.
2. **Games:** each time a cat is detected, ClickCat alternates between two games:
   - **Play (feather wand):** a DC motor swings a feather wand back and forth, changing direction at random intervals (0.2–0.8 s) for **1 minute**. If the cat stays within range for at least **30 s** in total, it earns food.
   - **Tricks (button feet):** each of the two "feet" has an IR sensor that detects a paw. The cat must touch the feet **10 times** within **2 minutes** to earn food. With light cues enabled, one foot lights up at random and only a touch on the lit foot counts. After each correct touch, a new foot lights up.
3. **Reward:** a servo opens the food hatch for 0.4 s and then closes it.
4. **Rest:** the system waits 30 s before the next game can start.

```
               cat within 30 cm
                      │ yes
           ┌──────────┴──────────┐
   (1st, 3rd, …)               (2nd, 4th, …)
      PLAY MODE                 TRICKS MODE
  wand moves 30 s           touch feet 10× in 120 s
  cat near ≥ 30 s?       (lit foot only, if lights on)
        │ yes                           │ yes
        └──────► FOOD DISPENSED ◄───────┘
                   │
              rest 30 s
```

---

## Hardware

| Part | Purpose |
|---|---|
| Raspberry Pi Pico 2 (RP2350) | Microcontroller |
| HC-SR04 ultrasonic sensor | Cat detection (distance) |
| 2 × MH-B IR obstacle sensors | Paw detection in the two button feet |
| 2 × 5 mm LEDs + 330–470 Ω resistors | Light cues in the button feet |
| Micro servo | Food hatch |
| DC motor + Adafruit TB6612 motor driver | Feather wand |
| 330 Ω + 470 Ω resistors | Voltage divider for the ultrasonic Echo signal |
| 2 breadboards, jumper wires | Prototyping |

---

## Pin map

| Pico pin | Physical pin | Connected to |
|---|---|---|
| GP6 | 9 | Servo signal (orange) |
| GP14 | 19 | HC-SR04 Trig |
| GP15 | 20 | HC-SR04 Echo, through a 330 Ω / 470 Ω voltage divider (5 V → ~3.3 V) |
| GP16 | 21 | IR sensor, foot 1 (OUT) |
| GP17 | 22 | LED light cue, foot 1 |
| GP19 | 25 | TB6612 AIN1 |
| GP21 | 27 | LED light cue, foot 2 |
| GP22 | 29 | TB6612 AIN2 |
| GP26 | 31 | IR sensor, foot 2 (OUT) |
| VSYS | 39 | 5 V rail on breadboard 2 (TB6612, servo) |
| GND | 3, 8, 13, 18, 23, 28, 33, 38 | Common ground |

### TB6612 wiring

| TB6612 pin | Connected to |
|---|---|
| VM | 5 V rail |
| VCC | 5 V rail |
| STBY | 5 V rail (driver always enabled) |
| PWMA | 5 V rail (channel A at full speed) |
| AIN1 / AIN2 | GP19 / GP22 (direction) |
| GND | Ground rail |
| MOT.A (2 pins) | DC motor |
| BIN1, BIN2, PWMB, MOT.B | Not used |

Motor direction:

| AIN1 | AIN2 | Motor |
|---|---|---|
| 1 | 0 | Forward |
| 0 | 1 | Reverse |
| 0 | 0 | Stop |

### Sensor logic

- **HC-SR04:** distance = ½ × 34 030 cm/s × echo time, then calibrated with `d = 0.948·d_raw + 2.4` (Module 2). A missing echo returns `None`.
- **MH-B IR:** OUT reads **0 (LOW)** when a paw or object is in front of the sensor and **1** otherwise. Detection range is adjusted with the blue trimpot.
- **Servo:** 50 Hz PWM. Duty 2.5 % = 0°, 7.5 % = 90°, 12.5 % = 180° (Module 3).

---

## Files

| File | Description |
|---|---|
| `clickcatv3_main.py` | Complete ClickCat program (detection + Play + Tricks + reward) |
| `clickcatv3_ultrasonic.py` | Ultrasonic sensor test |
| `clickcatv3_ir.py` | Two IR sensor (button feet) test |
| `clickcatv3_servo.py` | Servo test (0° → 90° → 180°) |
| `clickcatv3_dc.py` | DC motor test through the TB6612 (forward, stop, reverse) |
| `clickcatv3_lightcues.py` | LED light cue test |
| `clickcatv3_picoandads1115.py` | ADS1115 ADC test from an earlier design iteration |

---

## Running

1. Install MicroPython for the Pico 2 and open the files in Thonny. Set the interpreter to **MicroPython (Raspberry Pi Pico)**.
2. Test each part separately with its test file before running the main program.
3. Open `clickcatv3_main.py` and click **Run**. To start automatically on power-up, save it to the Pico as `main.py`.

### Settings

All game settings are constants at the top of `clickcatv3_main.py`:

| Constant | Default | Meaning |
|---|---|---|
| `CAT_DISTANCE` | 30 | cm, cat is detected when closer than this |
| `PLAY_TIME` | 60 | s, length of the Play game |
| `PLAY_NEAR_TIME` | 30 | s, time the cat must stay near during Play |
| `SESSION_TIME` | 120 | s, time limit for Tricks |
| `GOAL` | 10 | touches needed in Tricks |
| `USE_LIGHTS` | False | `True` = only the lit foot counts; `False` = any foot counts |

For quick bench testing, use shorter values (for example `PLAY_TIME = 20`, `PLAY_NEAR_TIME = 5`, `GOAL = 3`) and shorten the 30 s rest.

---

## Notes and troubleshooting

- **Echo voltage:** the HC-SR04 Echo pin outputs 5 V, so it goes through a voltage divider before reaching GP15.
- **RP2350 input erratum (E9):** on the Pico 2, a floating input or one using only the internal pull-down can read HIGH. Inputs need a defined level from the sensor or an external resistor.
- **USB disconnects when the motor reverses:** reversing the DC motor directly draws a current spike that can make the laptop cut the USB port. The code stops the motor for 0.15 s before every direction change. If disconnects continue, power the motor from a separate battery pack on the TB6612 **Vmotor** terminal, with its ground tied to the Pico ground.
- **Motor does not turn:** check that the jumper is on **PWMA**, not PWMB, and that STBY is HIGH. Test the motor alone by connecting it straight to 5 V and GND.
- **Servo does not move:** if the signal and power are correct and the servo still does not respond, try another servo. One servo in this build turned out to be damaged.
- **Breadboard power rails:** the left and right rails are separate, and on some breadboards each rail is split in the middle. Jumper the rails if parts on both halves need power.
- **LEDs:** the long leg (anode) goes to the GPIO side, the short leg (cathode) to the resistor and ground. In the final build, each LED is wired out to its own foot so the cat can tell the two cues apart.

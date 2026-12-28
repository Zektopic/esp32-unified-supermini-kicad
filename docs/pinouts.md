# Pin tables

Generated from `scripts/boards.py` with `python3 scripts/make_docs.py`.

The board is seen from the top with the USB connector up. Pin 1 is top left. Numbers run down the left row, then up the right row, then through the inner holes and underside pads.
Positions are in mm: x from the centre line, positive to the right, and y from the USB edge of the board. *Strapping* pins are read by the chip at reset, so do not let your circuit pull them the wrong way at power-up.

## ESP32-C3 SuperMini

Drawn from: Nologo (NologoTech) ESP32C3-SuperMini, chip ESP32-C3FN4.

![ESP32-C3 pinout](../resources/pinout-C3.png)

| Pin | Symbol name | GPIO | Symbol type | Where | x | y | Notes |
| --: | :-- | --: | :-- | :-- | --: | --: | :-- |
| 1 | `IO5` | 5 | Bidirectional | Header, left | -7.62 | 1.55 | ADC2_CH0 |
| 2 | `IO6` | 6 | Bidirectional | Header, left | -7.62 | 4.09 |  |
| 3 | `IO7` | 7 | Bidirectional | Header, left | -7.62 | 6.63 |  |
| 4 | `IO8` | 8 | Bidirectional | Header, left | -7.62 | 9.17 | Strapping; blue LED, active low |
| 5 | `IO9` | 9 | Bidirectional | Header, left | -7.62 | 11.71 | Strapping; BOOT button |
| 6 | `IO10` | 10 | Bidirectional | Header, left | -7.62 | 14.25 |  |
| 7 | `IO20/RX` | 20 | Bidirectional | Header, left | -7.62 | 16.79 | UART0 RX |
| 8 | `IO21/TX` | 21 | Bidirectional | Header, left | -7.62 | 19.33 | UART0 TX |
| 9 | `IO0` | 0 | Bidirectional | Header, right | 7.62 | 19.33 | ADC1_CH0 |
| 10 | `IO1` | 1 | Bidirectional | Header, right | 7.62 | 16.79 | ADC1_CH1 |
| 11 | `IO2` | 2 | Bidirectional | Header, right | 7.62 | 14.25 | Strapping; ADC1_CH2 |
| 12 | `IO3` | 3 | Bidirectional | Header, right | 7.62 | 11.71 | ADC1_CH3 |
| 13 | `IO4` | 4 | Bidirectional | Header, right | 7.62 | 9.17 | ADC1_CH4 |
| 14 | `3V3` |  | Power output | Header, right | 7.62 | 6.63 | 3.3 V regulator output |
| 15 | `GND` |  | Power input | Header, right | 7.62 | 4.09 | Ground |
| 16 | `5V` |  | Passive | Header, right | 7.62 | 1.55 | USB VBUS |

**Power:**

- 5V is wired straight to USB VBUS; a diode then feeds the regulator.
- No battery pads and no charger on this board.

## ESP32-S3 SuperMini

Drawn from: Nologo (NologoTech) ESP32-S3 SuperMini, chip ESP32-S3FH4R2.

![ESP32-S3 pinout](../resources/pinout-S3.png)

| Pin | Symbol name | GPIO | Symbol type | Where | x | y | Notes |
| --: | :-- | --: | :-- | :-- | --: | --: | :-- |
| 1 | `IO43/TX` | 43 | Bidirectional | Header, left | -7.73 | 1.59 | UART0 TX; labelled TX |
| 2 | `IO44/RX` | 44 | Bidirectional | Header, left | -7.73 | 4.13 | UART0 RX; labelled RX |
| 3 | `IO1` | 1 | Bidirectional | Header, left | -7.73 | 6.67 | ADC1_CH0 |
| 4 | `IO2` | 2 | Bidirectional | Header, left | -7.73 | 9.21 | ADC1_CH1 |
| 5 | `IO3` | 3 | Bidirectional | Header, left | -7.73 | 11.75 | Strapping; ADC1_CH2 |
| 6 | `IO4` | 4 | Bidirectional | Header, left | -7.73 | 14.29 | ADC1_CH3 |
| 7 | `IO5` | 5 | Bidirectional | Header, left | -7.73 | 16.83 | ADC1_CH4 |
| 8 | `IO6` | 6 | Bidirectional | Header, left | -7.73 | 19.37 | ADC1_CH5 |
| 9 | `IO7` | 7 | Bidirectional | Header, left | -7.73 | 21.91 | ADC1_CH6 |
| 10 | `IO8` | 8 | Bidirectional | Header, right | 7.73 | 21.91 | ADC1_CH7 |
| 11 | `IO9` | 9 | Bidirectional | Header, right | 7.73 | 19.37 | ADC1_CH8 |
| 12 | `IO10` | 10 | Bidirectional | Header, right | 7.73 | 16.83 | ADC1_CH9 |
| 13 | `IO11` | 11 | Bidirectional | Header, right | 7.73 | 14.29 | ADC2_CH0 |
| 14 | `IO12` | 12 | Bidirectional | Header, right | 7.73 | 11.75 | ADC2_CH1 |
| 15 | `IO13` | 13 | Bidirectional | Header, right | 7.73 | 9.21 | ADC2_CH2 |
| 16 | `3V3` |  | Power output | Header, right | 7.73 | 6.67 | 3.3 V regulator output |
| 17 | `GND` |  | Power input | Header, right | 7.73 | 4.13 | Ground |
| 18 | `5V` |  | Passive | Header, right | 7.73 | 1.59 | USB VBUS |
| 19 | `IO34` | 34 | Bidirectional | Underside pad | 5.46 | 7.59 |  |
| 20 | `IO33` | 33 | Bidirectional | Underside pad | 5.46 | 9.35 |  |
| 21 | `IO21` | 21 | Bidirectional | Underside pad | 5.46 | 11.10 |  |
| 22 | `IO18` | 18 | Bidirectional | Underside pad | 5.46 | 12.86 | ADC2_CH7 |
| 23 | `IO17` | 17 | Bidirectional | Underside pad | 5.46 | 14.62 | ADC2_CH6 |
| 24 | `IO16` | 16 | Bidirectional | Underside pad | 5.46 | 16.38 | ADC2_CH5 |
| 25 | `IO15` | 15 | Bidirectional | Underside pad | 5.46 | 18.13 | ADC2_CH4 |
| 26 | `IO14` | 14 | Bidirectional | Underside pad | 5.46 | 19.89 | ADC2_CH3 |
| 27 | `IO38` | 38 | Bidirectional | Underside pad | 2.76 | 7.59 |  |
| 28 | `IO37` | 37 | Bidirectional | Underside pad | 2.76 | 9.35 |  |
| 29 | `IO36` | 36 | Bidirectional | Underside pad | 2.76 | 11.10 |  |
| 30 | `IO35` | 35 | Bidirectional | Underside pad | 2.76 | 12.86 |  |
| 31 | `IO48` | 48 | Bidirectional | Underside pad | -5.48 | 7.59 | RGB LED and red LED |
| 32 | `IO47` | 47 | Bidirectional | Underside pad | -5.48 | 9.35 |  |
| 33 | `IO46` | 46 | Bidirectional | Underside pad | -5.48 | 11.10 | Strapping |
| 34 | `IO45` | 45 | Bidirectional | Underside pad | -5.48 | 12.86 | Strapping |
| 35 | `IO42` | 42 | Bidirectional | Underside pad | -5.48 | 14.62 | MTMS |
| 36 | `IO41` | 41 | Bidirectional | Underside pad | -5.48 | 16.38 | MTDI |
| 37 | `IO40` | 40 | Bidirectional | Underside pad | -5.48 | 18.13 | MTDO |
| 38 | `IO39` | 39 | Bidirectional | Underside pad | -5.48 | 19.89 | MTCK |
| 39 | `B+` |  | Passive | Underside battery pad | 1.88 | 1.71 | Battery + |
| 40 | `B-` |  | Passive | Underside battery pad | -1.88 | 1.71 | Battery -, same net as GND |

**Power:**

- 5V is wired straight to USB VBUS and to the regulator input.
- A diode runs from B+ to that same net, so 5V also carries battery voltage (about 3.4 to 4 V) when running from a battery.
- TP4054 charger, 100 mA as shipped. Closing the underside jumper raises it; only for cells above 500 mAh.

## ESP32-C6 SuperMini

Drawn from: Nologo (NologoTech) ESP32-C6 SuperMini, chip ESP32-C6FH4.

![ESP32-C6 pinout](../resources/pinout-C6.png)

| Pin | Symbol name | GPIO | Symbol type | Where | x | y | Notes |
| --: | :-- | --: | :-- | :-- | --: | --: | :-- |
| 1 | `IO16/TX` | 16 | Bidirectional | Header, left | -7.73 | 1.59 | UART0 TX; labelled TX |
| 2 | `IO17/RX` | 17 | Bidirectional | Header, left | -7.73 | 4.13 | UART0 RX; labelled RX |
| 3 | `IO0` | 0 | Bidirectional | Header, left | -7.73 | 6.67 | ADC1_CH0 |
| 4 | `IO1` | 1 | Bidirectional | Header, left | -7.73 | 9.21 | ADC1_CH1 |
| 5 | `IO2` | 2 | Bidirectional | Header, left | -7.73 | 11.75 | ADC1_CH2 |
| 6 | `IO3` | 3 | Bidirectional | Header, left | -7.73 | 14.29 | ADC1_CH3 |
| 7 | `IO4` | 4 | Bidirectional | Header, left | -7.73 | 16.83 | Strapping (MTMS); ADC1_CH4 |
| 8 | `IO5` | 5 | Bidirectional | Header, left | -7.73 | 19.37 | Strapping (MTDI); ADC1_CH5 |
| 9 | `IO6` | 6 | Bidirectional | Header, left | -7.73 | 21.91 | MTCK; ADC1_CH6 |
| 10 | `IO7` | 7 | Bidirectional | Header, left | -7.73 | 24.45 | MTDO |
| 11 | `IO8` | 8 | Bidirectional | Header, right | 7.73 | 24.45 | Strapping; RGB LED |
| 12 | `IO9` | 9 | Bidirectional | Header, right | 7.73 | 21.91 | Strapping; BOOT button |
| 13 | `IO14` | 14 | Bidirectional | Header, right | 7.73 | 19.37 |  |
| 14 | `IO15` | 15 | Bidirectional | Header, right | 7.73 | 16.83 | Strapping; blue LED |
| 15 | `IO18` | 18 | Bidirectional | Header, right | 7.73 | 14.29 |  |
| 16 | `IO19` | 19 | Bidirectional | Header, right | 7.73 | 11.75 |  |
| 17 | `IO20` | 20 | Bidirectional | Header, right | 7.73 | 9.21 |  |
| 18 | `3V3` |  | Power output | Header, right | 7.73 | 6.67 | 3.3 V regulator output |
| 19 | `GND` |  | Power input | Header, right | 7.73 | 4.13 | Ground |
| 20 | `5V` |  | Passive | Header, right | 7.73 | 1.59 | USB VBUS |
| 21 | `IO21` | 21 | Bidirectional | Inner hole | 2.61 | 19.01 |  |
| 22 | `IO22` | 22 | Bidirectional | Inner hole | 1.80 | 21.00 |  |
| 23 | `IO23` | 23 | Bidirectional | Inner hole | -5.87 | 19.74 |  |
| 24 | `IO12` | 12 | Bidirectional | Inner hole | 5.21 | 21.91 | USB D- |
| 25 | `IO13` | 13 | Bidirectional | Inner hole | 5.21 | 24.45 | USB D+ |
| 26 | `B+` |  | Passive | Underside battery pad | 1.87 | 1.69 | Battery + |
| 27 | `B-` |  | Passive | Underside battery pad | -1.87 | 1.69 | Battery -, same net as GND |

**Power:**

- 5V is wired straight to USB VBUS. Separate diodes from VBUS and from B+ feed the regulator, so 5V is dead when running from a battery.
- TP4054 charger, 100 mA.

## ESP32-H2 SuperMini

Drawn from: Nologo / Tenstar Robot ESP32-H2 SuperMini, chip ESP32-H2FH4.

![ESP32-H2 pinout](../resources/pinout-H2.png)

| Pin | Symbol name | GPIO | Symbol type | Where | x | y | Notes |
| --: | :-- | --: | :-- | :-- | --: | --: | :-- |
| 1 | `IO24/TX` | 24 | Bidirectional | Header, left | -7.73 | 1.59 | UART0 TX; labelled TX |
| 2 | `IO23/RX` | 23 | Bidirectional | Header, left | -7.73 | 4.13 | UART0 RX; labelled RX |
| 3 | `IO0` | 0 | Bidirectional | Header, left | -7.73 | 6.67 |  |
| 4 | `IO1` | 1 | Bidirectional | Header, left | -7.73 | 9.21 | ADC1_CH0 |
| 5 | `IO2` | 2 | Bidirectional | Header, left | -7.73 | 11.75 | ADC1_CH1 |
| 6 | `IO3` | 3 | Bidirectional | Header, left | -7.73 | 14.29 | ADC1_CH2 |
| 7 | `IO4` | 4 | Bidirectional | Header, left | -7.73 | 16.83 | ADC1_CH3 |
| 8 | `IO5` | 5 | Bidirectional | Header, left | -7.73 | 19.37 | ADC1_CH4 |
| 9 | `IO8` | 8 | Bidirectional | Header, left | -7.73 | 21.91 | Strapping; RGB LED |
| 10 | `IO9` | 9 | Bidirectional | Header, right | 7.73 | 21.91 | Strapping; BOOT button |
| 11 | `IO10` | 10 | Bidirectional | Header, right | 7.73 | 19.37 |  |
| 12 | `IO11` | 11 | Bidirectional | Header, right | 7.73 | 16.83 |  |
| 13 | `IO12` | 12 | Bidirectional | Header, right | 7.73 | 14.29 |  |
| 14 | `IO13` | 13 | Bidirectional | Header, right | 7.73 | 11.75 | Blue LED |
| 15 | `IO14` | 14 | Bidirectional | Header, right | 7.73 | 9.21 |  |
| 16 | `3V3` |  | Power output | Header, right | 7.73 | 6.67 | 3.3 V regulator output |
| 17 | `GND` |  | Power input | Header, right | 7.73 | 4.13 | Ground |
| 18 | `5V` |  | Passive | Header, right | 7.73 | 1.59 | USB VBUS |
| 19 | `IO25` | 25 | Bidirectional | Inner hole | -0.42 | 18.66 | Strapping |
| 20 | `IO22` | 22 | Bidirectional | Inner hole | 1.40 | 18.66 |  |
| 21 | `IO26` | 26 | Bidirectional | Inner hole | -5.55 | 19.37 | USB D- |
| 22 | `IO27` | 27 | Bidirectional | Inner hole | -5.55 | 21.91 | USB D+ |
| 23 | `B+` |  | Passive | Underside battery pad | 1.86 | 1.86 | Battery + |
| 24 | `B-` |  | Passive | Underside battery pad | -1.90 | 1.86 | Battery -, same net as GND |

**Power:**

- 5V is wired straight to USB VBUS. Separate diodes from VBUS and from B+ feed the regulator, so 5V is dead when running from a battery.
- TP4054 charger, 100 mA.

## ESP32-C5 SuperMini

Drawn from: NiceMCU ESP32-C5_MINI_V1.0 (sold as ESP32-C5 SuperMini), chip ESP32-C5HF4.

![ESP32-C5 pinout](../resources/pinout-C5.png)

| Pin | Symbol name | GPIO | Symbol type | Where | x | y | Notes |
| --: | :-- | --: | :-- | :-- | --: | --: | :-- |
| 1 | `IO5` | 5 | Bidirectional | Header, left | -7.62 | 1.49 | ADC1_CH4 |
| 2 | `IO6` | 6 | Bidirectional | Header, left | -7.62 | 4.03 | ADC1_CH5 |
| 3 | `IO7` | 7 | Bidirectional | Header, left | -7.62 | 6.57 | Strapping |
| 4 | `IO8` | 8 | Bidirectional | Header, left | -7.62 | 9.11 |  |
| 5 | `IO9` | 9 | Bidirectional | Header, left | -7.62 | 11.65 |  |
| 6 | `IO10` | 10 | Bidirectional | Header, left | -7.62 | 14.19 |  |
| 7 | `IO12/RXD` | 12 | Bidirectional | Header, left | -7.62 | 16.73 | UART0 RX; labelled RXD |
| 8 | `IO11/TXD` | 11 | Bidirectional | Header, left | -7.62 | 19.27 | UART0 TX; labelled TXD |
| 9 | `IO15` | 15 | Bidirectional | Header, left | -7.62 | 21.81 |  |
| 10 | `IO0` | 0 | Bidirectional | Header, right | 7.62 | 21.81 |  |
| 11 | `IO1` | 1 | Bidirectional | Header, right | 7.62 | 19.27 | ADC1_CH0 |
| 12 | `IO2` | 2 | Bidirectional | Header, right | 7.62 | 16.73 | Strapping (MTMS); ADC1_CH1 |
| 13 | `IO3` | 3 | Bidirectional | Header, right | 7.62 | 14.19 | Strapping (MTDI); ADC1_CH2 |
| 14 | `IO4` | 4 | Bidirectional | Header, right | 7.62 | 11.65 | ADC1_CH3 |
| 15 | `RST` |  | Input | Header, right | 7.62 | 9.11 | Chip enable, active low reset |
| 16 | `3V3` |  | Power output | Header, right | 7.62 | 6.57 | 3.3 V regulator output |
| 17 | `GND` |  | Power input | Header, right | 7.62 | 4.03 | Ground |
| 18 | `5V` |  | Passive | Header, right | 7.62 | 1.49 | After the USB diode |

**Power:**

- 5V sits after the USB diode, so it reads a little under USB voltage and an external supply there cannot push back into the USB port.
- No battery pads and no charger on this board.
- Blue LED on IO23 (not on the header), active low.

## ESP32-S31-Zero

Drawn from: Waveshare ESP32-S31-Zero, chip ESP32-S31NRV16 or NRV32.

![ESP32-S31 pinout](../resources/pinout-S31.png)

| Pin | Symbol name | GPIO | Symbol type | Where | x | y | Notes |
| --: | :-- | --: | :-- | :-- | --: | --: | :-- |
| 1 | `5V` |  | Passive | Header, left | -7.62 | 1.59 | After the USB diode, regulator input |
| 2 | `GND` |  | Power input | Header, left | -7.62 | 4.13 | Ground |
| 3 | `3V3` |  | Power output | Header, left | -7.62 | 6.67 | 3.3 V regulator output |
| 4 | `IO0` | 0 | Bidirectional | Header, left | -7.62 | 9.21 | Low-power IO; 32 kHz crystal N |
| 5 | `IO1` | 1 | Bidirectional | Header, left | -7.62 | 11.75 | Low-power IO; 32 kHz crystal P |
| 6 | `IO2` | 2 | Bidirectional | Header, left | -7.62 | 14.29 | Low-power IO |
| 7 | `IO3` | 3 | Bidirectional | Header, left | -7.62 | 16.83 | Low-power IO |
| 8 | `IO4` | 4 | Bidirectional | Header, left | -7.62 | 19.37 | Low-power IO; DAC_CH0 |
| 9 | `IO5` | 5 | Bidirectional | Header, left | -7.62 | 21.91 | Low-power IO; DAC_CH1 |
| 10 | `IO6` | 6 | Bidirectional | Header, right | 7.62 | 21.91 | Low-power IO; TOUCH_CH0 |
| 11 | `IO46` | 46 | Bidirectional | Header, right | 7.62 | 19.37 | ADC1_CH2_N |
| 12 | `IO47` | 47 | Bidirectional | Header, right | 7.62 | 16.83 | ADC1_CH2_P |
| 13 | `IO48` | 48 | Bidirectional | Header, right | 7.62 | 14.29 | ADC1_CH3_N |
| 14 | `IO49` | 49 | Bidirectional | Header, right | 7.62 | 11.75 | ADC1_CH3_P |
| 15 | `IO50` | 50 | Bidirectional | Header, right | 7.62 | 9.21 | ADC2_CH0_N |
| 16 | `IO51` | 51 | Bidirectional | Header, right | 7.62 | 6.67 | ADC2_CH0_P |
| 17 | `IO59/RX` | 59 | Bidirectional | Header, right | 7.62 | 4.13 | UART0 RX; labelled RX |
| 18 | `IO58/TX` | 58 | Bidirectional | Header, right | 7.62 | 1.59 | UART0 TX; labelled TX; 499 ohm in series |
| 19 | `USB_DM` |  | Bidirectional | Underside pad | -3.20 | 7.71 | USB 2.0 host D-, pad DM |
| 20 | `USB_DP` |  | Bidirectional | Underside pad | -3.20 | 10.25 | USB 2.0 host D+, pad DP |

**Numbering:** pin numbers here follow the rest of this library. Waveshare's own circuit diagram and Altium footprint count the other way round: their pin 1 is `TX` and their pin 18 is `5V`.

**Power and special pins:**

- 5V sits after the USB diode (D1), so an outside supply there cannot push back into the USB port. The regulator takes 5.5 V at most.
- 3V3 comes from an MP1605 step-down converter on the module. Do not feed it from a second regulator.
- The two `USB_DM` and `USB_DP` pads are the USB 2.0 high-speed host lines. The USB-C socket uses the other USB port of the chip (IO33 and IO34).
- RGB LED on IO60, BOOT button on IO61. Neither is on the header. IO36, IO37, IO60 and IO61 are the strapping pins, and only IO36 and IO37 reach the 40-pin connector.
- The chip antenna is in use as shipped. The IPEX-4 connector only works after moving the 0 ohm link R8.

### 40-pin connector J2

This connector is on the top side of the module and is not part of the symbol. It is a G-Switch GT-B0401FSV08-40B1101 with 0.4 mm pitch. Odd pins are on the chip side, even pins on the USB side, and pin 1 is at the end marked with a dot.

| Pin | Signal | Waveshare use | Pin | Signal | Waveshare use |
| --: | :-- | :-- | --: | :-- | :-- |
| 1 | `3V3` |  | 2 | `5V` |  |
| 3 | `GND` |  | 4 | `5V` |  |
| 5 | `IO40` | LCD_PCLK | 6 | `GND` |  |
| 7 | `GND` |  | 8 | `IO8` | LCD_B3 |
| 9 | `IO37` | LCD_RESET; strapping | 10 | `IO9` | LCD_B4 |
| 11 | `IO39` | LCD_VDD_EN | 12 | `IO10` | LCD_B5 |
| 13 | `IO42` | LCD_PWM | 14 | `IO11` | LCD_B6 |
| 15 | `IO43` | LCD_H_EN | 16 | `IO12` | LCD_B7 |
| 17 | `IO44` | LCD_H_SYNC | 18 | `IO13` | LCD_G2 |
| 19 | `IO45` | LCD_V_SYNC | 20 | `IO14` | LCD_G3 |
| 21 | `IO52` | TP_SDA | 22 | `IO15` | LCD_G4 |
| 23 | `IO53` | TP_SCL | 24 | `IO16` | LCD_G5 |
| 25 | `IO7` | TP_INT | 26 | `IO17` | LCD_G6 |
| 27 | `IO38` | TP_RESET | 28 | `IO18` | LCD_G7 |
| 29 | `IO20` | SD_D0 | 30 | `IO19` | LCD_R3 |
| 31 | `IO21` | SD_D1 | 32 | `IO33` | LCD_R4; USB-C D- |
| 33 | `IO22` | SD_D2 | 34 | `IO34` | LCD_R5; USB-C D+ |
| 35 | `IO23` | SD_D3 | 36 | `IO35` | LCD_R6 |
| 37 | `IO24` | SD_CLK | 38 | `IO36` | LCD_R7; strapping, keep high at reset |
| 39 | `IO25` | SD_CMD | 40 | `IO54` |  |

## Moving a design over from esp32-h2-supermini-kicad

The H2 symbol here numbers its pins differently from the older H2-only library. Swap symbol and footprint together, and check the nets by name.

| Signal | Old pin | New pin |
| :-- | --: | --: |
| `IO9` | 1 | 10 |
| `IO10` | 2 | 11 |
| `IO11` | 3 | 12 |
| `IO12` | 4 | 13 |
| `IO13` | 5 | 14 |
| `IO14` | 6 | 15 |
| `3V3` | 7 | 16 |
| `GND` | 8 | 17 |
| `5V` | 9 | 18 |
| `IO22` | 10 | 20 |
| `IO8` | 11 | 9 |
| `IO5` | 12 | 8 |
| `IO4` | 13 | 7 |
| `IO3` | 14 | 6 |
| `IO2` | 15 | 5 |
| `IO1` | 16 | 4 |
| `IO0` | 17 | 3 |
| `IO23` | 18 | 2 |
| `IO24` | 19 | 1 |
| `IO25` | 20 | 19 |
| `IO27` | 21 | 22 |
| `IO26` | 22 | 21 |
| `B+` | 23 | 23 |
| `B-` | 24 | 24 |

# HomeDeck

**A 7" desk touchscreen for Home Assistant that shows your home at a glance and wakes up when you walk over.**
<img width="1200" height="800" alt="image" src="https://github.com/user-attachments/assets/86897348-447b-48dc-ac6a-51900d919659" />


## What is HomeDeck?

HomeDeck is a 7" smart display that sits on a desk or bench and connects to Home Assistant over Wi-Fi. At a glance it shows the time, weather, calendar, energy use, and whether doors or windows are open. One tap controls lights, fans, air-con, scenes and music.

It's built around a Sunton ESP32-S3 7" touchscreen board, plus a **custom add-on PCB I designed in KiCad**. The add-on board provides protected USB-C power and three sensors:

- **LD2410C mmWave radar** notices when someone is in front of the panel (even sitting still) and wakes the screen
- **BH1750 light sensor** dims the screen automatically in a dark room
- **SHT40** reads room temperature and humidity and reports them back to Home Assistant

A small buzzer gives touch feedback and alerts. Everything sits in a 3D-printed enclosure I modelled in Fusion 360, tilted back 20° so it's easy to read and tap from a chair.

---

## Why I built it

I use Home Assistant at home, but controlling anything means pulling out my phone, unlocking it and opening an app, which is often slower than walking to the light switch. I wanted something that's **always on and always in the same place**: glance to see what's going on, tap once to change it.

You can buy smart displays, but most are locked to one company's ecosystem, rely on the cloud, and can't be customized. HomeDeck runs **locally** through ESPHome and Home Assistant, so it keeps working without the internet and shows exactly what I want.

I also wanted a project that would teach me real hardware skills: drawing a schematic, routing a two-layer PCB, modelling a multi-part enclosure and writing firmware, rather than just plugging modules together.

---

## Features

- 7" 800×480 capacitive touchscreen
- Controls lights, fans, AC, scenes and media through Home Assistant
- Shows time, weather, calendar, energy use and alerts
- Wakes automatically when someone walks up (mmWave presence)
- Auto-brightness from the ambient light sensor
- Reports room temperature and humidity to Home Assistant
- Buzzer for touch feedback, timers and doorbell alerts
- Fully local: ESPHome + LVGL, no cloud needed
- One USB-C cable for power

---

## How it works

The Sunton board's ESP32-S3 drives the display and runs ESPHome with an LVGL interface. The display uses almost every GPIO, so my add-on PCB connects through the few left on the board's expansion headers:

| Signal | Part | ESP32 pin | Header |
|---|---|---|---|
| I2C SDA / SCL | SHT40 + BH1750 | GPIO19 / GPIO20 | P3 (shared with touch, no address conflicts) |
| UART RX / TX | LD2410C | GPIO44 / GPIO43 | P1 |
| Presence output | LD2410C | GPIO17 | P4 |
| Buzzer (via NPN transistor) | Piezo | GPIO18 | P4 |
| 5 V power in | USB-C | n/a | P1 |

---

## Custom PCB

Designed in KiCad: a ~60 × 45 mm two-layer board with power traces on the front, signals on the back, ground fill on both sides and stitching vias. It passes DRC with **0 errors**.

**Power input:** USB-C (5.1 kΩ CC resistors) → 2 A polyfuse → SMAJ5.0CA TVS diode → 10 µF + 100 nF decoupling.

<img width="751" height="582" alt="image" src="https://github.com/user-attachments/assets/cf73ffb1-b691-4b8e-9d77-4d6d3f266f41" />
<img width="926" height="642" alt="image" src="https://github.com/user-attachments/assets/1746f53a-ca06-4d8a-ae76-c0612a7187e0" />

---

## Enclosure

Modelled in Fusion 360 as four 3D-printed parts:

1. **Front bezel** holds the screen behind a 2 mm lip and has a sensor window at the top
2. **Back shell** has vent slots so the SHT40 reads room air instead of screen heat
3. **Base** (190 × 120 × 24 mm) holds the display at 20°, with space for the PCB inside
4. **Bottom plate** mounts the add-on PCB on standoffs and has rubber feet underneath

<img width="1187" height="650" alt="image" src="https://github.com/user-attachments/assets/22c62446-e304-473a-a2d2-8882ae5dc1ef" />
<img width="1029" height="582" alt="image" src="https://github.com/user-attachments/assets/7f7fa2cd-6b7c-4f8f-86b6-ad2c9f27993c" />
<img width="919" height="752" alt="image" src="https://github.com/user-attachments/assets/35ecc35f-866f-48b0-a4f9-901a6cc68d96" />
<img width="1094" height="670" alt="image" src="https://github.com/user-attachments/assets/2a7e2eb2-e8d9-4431-ae22-f776afd30ea0" />



> Screen-related sizes are estimates and will be checked against the real Sunton board before the final print.

---

## Bill of materials

All parts are from **AliExpress** except the custom PCB, which comes from **JLCPCB**. Prices are **approximate AUD**, with USD worked out at 1 AUD = 0.658 USD (RBA rate, 7 Dec 2026), and change with sales, exchange rates and shipping. Many small parts only come in packs, so you'll have spares. Where a listing has several options (value, size, pack size), pick the one in the **Part** column.

### Electronics

| # | Part | Qty | Approx. AUD | Approx. USD | Link |
|---|---|---|---|---|---|
| 1 | Sunton ESP32-8048S070**C** (7" 800×480, ESP32-S3, capacitive touch) | 1 | A$70.00 | US$46.05 | [AliExpress](https://www.aliexpress.com/item/1005011889097794.html) |
| 2 | HLK-LD2410C 24 GHz mmWave presence sensor | 1 | A$6.00 | US$3.95 | [AliExpress](https://www.aliexpress.com/item/1005006213777827.html) |
| 3 | SHT40 temperature/humidity breakout module | 1 | A$4.50 | US$2.96 | [AliExpress](https://www.aliexpress.com/item/1005003742319869.html) |
| 4 | BH1750 (GY-302) light sensor module | 1 | A$3.00 | US$1.97 | [AliExpress](https://www.aliexpress.com/item/1005007728391642.html) |
| 5 | Passive piezo buzzer 12 mm (pack of 10) | 1 pack | A$3.00 | US$1.97 | [AliExpress](https://www.aliexpress.com/item/1005001668619619.html) |
| 6 | MMBT3904 NPN transistor, SOT-23 (pack of 100) | 1 pack | A$2.50 | US$1.64 | [AliExpress](https://www.aliexpress.com/item/4000818157950.html) |
| 7 | USB-C 6-pin power-only socket (pack of 10) | 1 pack | A$3.00 | US$1.97 | [AliExpress](https://www.aliexpress.com/item/1005005849343087.html) |
| 8 | 2 A polyfuse, 1812 (pack of 20) | 1 pack | A$3.00 | US$1.97 | [AliExpress](https://www.aliexpress.com/item/1005004104283995.html) |
| 9 | SMAJ5.0CA TVS diode (pack of 50) | 1 pack | A$3.00 | US$1.97 | [AliExpress](https://www.aliexpress.com/item/32729122390.html) |
| 10 | 0805 resistor + capacitor sample kit | 1 kit | A$8.00 | US$5.26 | [Resistors](https://www.aliexpress.com/item/32577975862.html) · [Capacitors](https://www.aliexpress.com/item/1005002770949160.html) |
| 11 | 1.25 mm 4-pin connectors + pre-crimped cables | 1 set | A$5.00 | US$3.29 | [AliExpress](https://www.aliexpress.com/item/1005005839849396.html) |
| 12 | 2.54 mm female header strips | 1 pack | A$2.50 | US$1.64 | [AliExpress](https://www.aliexpress.com/item/32685728398.html) |
| 13 | Custom PCB, 5 pcs + shipping (**JLCPCB**) | 1 order | A$18.00 | US$11.84 | [JLCPCB](https://jlcpcb.com) (upload the Gerbers in `pcb/production`) |
| | **Electronics subtotal** | | **A$131.50** | **US$86.50** | |

### Enclosure

| # | Part | Qty | Approx. AUD | Approx. USD | Link |
|---|---|---|---|---|---|
| 14 | PETG filament (~300 g of a 1 kg roll) | 1 | A$8.00 | US$5.26 | [AliExpress](https://www.aliexpress.com/item/1005004709472831.html) |
| 15 | M3 brass heat-set inserts (pack of 50) | 1 pack | A$7.00 | US$4.60 | [AliExpress](https://www.aliexpress.com/item/1005004131258993.html) |
| 16 | M3 screw assortment (M3×6, M3×16) | 1 kit | A$8.00 | US$5.26 | [AliExpress](https://www.aliexpress.com/item/1005003959415941.html) |
| 17 | Self-adhesive rubber feet | 1 pack | A$3.00 | US$1.97 | [AliExpress](https://www.aliexpress.com/item/1005003006024635.html) |
| | **Enclosure subtotal** | | **A$26.00** | **US$17.10** | |

### Power

| # | Part | Qty | Approx. AUD | Approx. USD | Link |
|---|---|---|---|---|---|
| 18 | USB-C power supply, 5 V / 3 A (AU plug) | 1 | A$10.00 | US$6.58 | [AliExpress](https://www.aliexpress.com/item/4000002681659.html) |
| 19 | USB-C cable, 1 m | 1 | A$4.00 | US$2.63 | [AliExpress](https://www.aliexpress.com/item/1005009104941748.html) |
| | **Power subtotal** | | **A$14.00** | **US$9.21** | |

### Total

| | AUD | USD |
|---|---|---|
| Electronics | A$131.50 | US$86.50 |
| Enclosure | A$26.00 | US$17.10 |
| Power | A$14.00 | US$9.21 |
| **Estimated total** | **≈ A$171.50** | **≈ US$112.81** |

> AliExpress listings change often. If a link stops working, search AliExpress for the exact part name in the table (e.g. "ESP32-8048S070C", "SMAJ5.0CA").

---

## Acknowledgements

- Sunton pinout info from [ESP3D](https://esp3d.io/esp3d-tft/version_1x/hardware/esp32-s3/sunton-70-8048/) and [Blakadder's templates](https://templates.blakadder.com/sunton_ESP32-8048S070.html)
- Built with [KiCad](https://www.kicad.org/), [Fusion 360](https://www.autodesk.com/products/fusion-360), [ESPHome](https://esphome.io/) and [Home Assistant](https://www.home-assistant.io/)
- AI assistance (Claude) was used for planning, guidance, diagrams and a reference enclosure model and code.


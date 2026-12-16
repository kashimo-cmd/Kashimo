# Bill of materials (final prototype)

What the final robot needs. Sources: the team parts list (shop references below) and [design.md](../docs/design.md) 8. Prices are in TND with VAT: from invoices where known, otherwise [EST]. The Pi 5 is owned and does not count against the 750 TND budget.

## Computer, camera, sensors
| Qty | Part | Shop ref | Role | Price |
|---|---|---|---|---|
| 1 | Raspberry Pi 5 4 GB | | Drives, streams video, runs the AI | 507.00 (owned) |
| 1 | Active cooler for Pi 5 | | No throttling with the AI (T22) | 12-20 [EST] |
| 1 | microSD 32 GB Class 10 | 0800-01000 | System disk | 38 |
| 1 | USB microSD reader | 0800-09018 | Flash and back up the card | [EST] |
| 1 | USB camera, 1280x720 | | Inspection video | 26.00 |
| 3 | HC-SR04 ultrasonic | | Front stop, left and right wall distance | 14.40 |
| 1 | MPU6050 IMU | | Heading, standstill, bumps | 9-12 [EST] |

## Drive
| Qty | Part | Shop ref | Role | Price |
|---|---|---|---|---|
| 2 | Geared motor JGB37-520, 12 V, 110 rpm, Hall encoder | 1900-74832 | Tracks and distance | [CHECK] |
| 2 | BTS7960B motor driver 43 A | 1800-00478 | One per motor | 40-48 |
| 1 | Tracks and sprockets (about 43 mm drive sprocket) | | 0.25 m/s at 110 rpm [CALC] | in chassis |

## Head, rod, light
| Qty | Part | Shop ref | Role | Price |
|---|---|---|---|---|
| 2 | MG90S micro servo, 180 degrees | | Pan and tilt | 24-30 [EST] |
| 1 | Metal-gear servo 10 kg-cm | | Rod fold | 15-30 [EST] |
| 1 | Pan-tilt bracket, aluminium rod 8 mm, hinge | | Head on a 25 cm rod | 18-35 [EST] |
| 1 | 12 V white LED module | | Light for the camera | 32 |
| 1 | IRLZ44N logic-level MOSFET | 3139-00059 | Switches the LED from GPIO 18 | 3-5 [EST] |

## Power
| Qty | Part | Shop ref | Role | Price |
|---|---|---|---|---|
| 1 | 3S LiPo 4000-5000 mAh, charger, low-voltage alarm | | Energy (about 49-61 min [CALC]) | 125-188 [EST] |
| 1 | XT60 male and female | 0500-11701 | Battery connector | in connectors |
| 1 | Fuse 15 A with holder | | Short-circuit protection | in fuse and switch |
| 1 | Switch, DC-rated, 15 A or more | 0507-00068 [CHECK DC rating] | Main power | 8-15 [EST] |
| 1 | XL4015 buck 5 A (set to 5.1 V) | 0800-95935 | Pi 5 only | 18-35 [EST] |
| 2 | LM2596 buck | 0800-01352 | Servos (5-6 V); sonars and driver logic (5.0 V) | 10-18 each [EST] |
| 2 | Electrolytic capacitor 1000 uF 35 V | 1300-00015 | Servo buck output, driver 12 V input | in passives |

## Wiring and small parts
| Qty | Part | Shop ref | Role |
|---|---|---|---|
| 3 / 3 | Resistors 1 k / 2 k | | Echo dividers (5 V to 3.3 V) |
| 3 / 2 | Resistors 220 ohm / 10 k | | MOSFET gate / motor enable pull-down |
| 6 | Ceramic capacitor 100 nF | | Across the motors, decoupling |
| 4 | Clip-on ferrite | 0700-06184 | Motor wires |
| 1 | Perfboard 5x7 single side | 0400-01144 | Divider and MOSFET board |
| 1 m | Heat-shrink 12/6 mm | 5600-00309 | Insulation |
| | 16 AWG power wire, 22-24 AWG signal wire, screw terminals | | Power and signals |

## Site equipment (borrowed)
Router at the slab opening and an Ethernet cable to the PC (60-125 [EST]).

## Totals [CALC]
Without the Pi, charger and router: about 473-632 TND (design.md 8.3), inside 750 TND. The motor price is not confirmed, so this stays provisional.

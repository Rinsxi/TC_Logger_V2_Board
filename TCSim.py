import board
import busio
import adafruit_mcp4725
import MCP4725

i2c = busio.I2C(board.SCL, board.SDA)
# dac = adafruit_mcp4725.MCP4725(i2c)
dac = MCP4725.MCP4725(i2c)

RAW_CAL = [
    (121.9,   85),
    (140.5,  121),
    (235.0,  303),
    (332.0,  484),
    (427.0,  660),
    (520.0,  838),
    (618.0, 1020),
    (716.0, 1205),
    (812.0, 1391),
    (906.0, 1578),
]


def interpolate(desired):
    if desired <= RAW_CAL[0][0]:
        t1, d1 = RAW_CAL[0]
        t2, d2 = RAW_CAL[1]
        slope = (d2 - d1) / (t2 - t1)
        raw = d1 + slope * (desired - t1)
        return int(round(raw))

    if desired >= RAW_CAL[-1][0]:
        t1, d1 = RAW_CAL[-2]
        t2, d2 = RAW_CAL[-1]
        slope = (d2 - d1) / (t2 - t1)
        raw = d2 + slope * (desired - t2)
        return int(round(raw))

    for i in range(len(RAW_CAL) - 1):
        t1, d1 = RAW_CAL[i]
        t2, d2 = RAW_CAL[i + 1]
        if t1 <= desired <= t2:
            ratio = (desired - t1) / (t2 - t1)
            raw = d1 + ratio * (d2 - d1)
            return int(round(raw))

    return RAW_CAL[-1][1]


def set_temperature(desired_f):
    raw = interpolate(desired_f)
    raw = max(0, min(4095, raw))
    dac.raw_value = raw
    print(f"Requested {desired_f:.1f} °F  →  DAC = {raw}")
    return raw




while True:
    try:
        user = input("Temperature (°F): ").strip().lower()
        if user in ("q", "quit", "exit"):
            break
        set_temperature(float(user))
    except ValueError:
        print("Please enter a number")
    except KeyboardInterrupt:
        break

print("Done.")
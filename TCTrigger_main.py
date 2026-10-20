#!/usr/bin/python

import board
import busio
import time
import os
import adafruit_mcp9600
import datetime
import digitalio
from OLED import oled

import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)        # << moved up here
GPIO.setup(5, GPIO.OUT)

i2c = busio.I2C(board.SCL, board.SDA, frequency=100000)

cnt = 0
sixchannel = int(6)
user = os.getlogin()
wdir = str('Bellwether')
tstate = str('0')
loop = int(10)
ssr = int(0)
toggle = int(0)

# GPIO 5 is active-low: LOW energizes the SSR, HIGH turns the heater off.
# J0 holds the state between these two points.
J0_SSR_OFF_F = 450.0
J0_SSR_ON_F = 400.0

def set_heater(on):
    global ssr
    if on:
        GPIO.output(5, GPIO.LOW)
        ssr = 1
    else:
        GPIO.output(5, GPIO.HIGH)
        ssr = 0

# GPIO 4 input with pull-up. Counts cycles; it does not drive the SSR.
pin4 = digitalio.DigitalInOut(board.D4)
pin4.direction = digitalio.Direction.INPUT
pin4.pull = digitalio.Pull.UP


cnt_path = f'/home/{user}/log_cnt.rin'
try:
    with open(cnt_path, 'rt') as f:
        fcnt = int(f.read().strip() or '0')
except (FileNotFoundError, ValueError):
    fcnt = 0

fcnt += 1

with open(cnt_path, 'wt') as f:
    f.write(str(fcnt))


sensor_addresses = {
            'J0': 0x60,
            'J1': 0x61,
            'J2': 0x63,
            'J3': 0x64,
            'J4': 0x66,
            'J5': 0x67,
        }
sensors = {}
for name, address in sensor_addresses.items():
    try:
        sensor = adafruit_mcp9600.MCP9600(i2c, address=address)
        sensors[name] = sensor
    except OSError:
        print(f'Error initializing sensor {name}')

y = len(sensors)

set_heater(False)
try:
    while loop != 0:
        cnt += 1
        now = datetime.datetime.now()
        ddate = (now.strftime("%m-%d-%Y"))
        ttime = (now.strftime("%H:%M:%S"))
        x = pin4.value
        if x == True:
            if toggle == 0:
                toggle = 1
                loop -= 1
        elif x == False:
            if toggle == 1:
                toggle = 0

        print (x)
        temps = {}
        for name, sensor in sensors.items():
            try:
                print(f'{name}: Temperature: {sensor.temperature}')
                temps[name] = sensor.temperature
            except OSError:
                print(f'Error reading data from sensor {name}')
                temps[name] = 'Error'
        j0_ok = False
        try:
            l1 = temps.get('J0') * 9 / 5 + 32
            if l1 == 32.0:
                l1 = 0.0
            else:
                j0_ok = True
                l1 = round(l1, 1)
        except TypeError:
            l1 = 'Error'

        if not j0_ok:
            set_heater(False)
        elif l1 >= J0_SSR_OFF_F:
            set_heater(False)
            tstate = '400'
        elif l1 <= J0_SSR_ON_F:
            set_heater(True)
            tstate = '460'

        try:
            l1b = temps.get('J1') * 9 / 5 + 32
            if l1b == 32.0:
                l1b = 0.0
            l1b = round(l1b, 1)
        except TypeError:
            l1b = 'Error'

        try:
            l2 = temps.get('J2') * 9 / 5 + 32
            if l2 == 32.0:
                l2 = 0.0
            l2 = round(l2, 1)
        except TypeError:
            l2 = 'Error'

        try:
            l2b = temps.get('J3') * 9 / 5 + 32
            if l2b == 32.0:
                l2b = 0.0
            else:
                l2b = round(l2b, 1)
        except TypeError:
            l2b = 'Error'

        try:
            l3 = temps.get('J4') * 9 / 5 + 32
            if l3 == 32.0:
                l3 = 0.0
            l3 = round(l3, 1)
        except TypeError:
            l3 = 'Error'

        try:
            l3b = temps.get('J5') * 9 / 5 + 32
            if l3b == 32.0:
                l3b = 0.0
            l3b = round(l3b, 1)
        except TypeError:
            l3b = 'Error'

        print(f'{cnt} BW TC',
                        f'J0 = {str(l1)}ºF J1 = {str(l1b)}ºF',
                        f'J2 = {str(l2)}ºF J3 = {str(l2b)}ºF',
                        f'J4 = {str(l3)}ºF J5 = {str(l3b)}ºF SSR = {str(ssr)} Count: {str(loop)}')

        # oled.GDisplay_CLR()

        oled.GDisplay(f'SSR {str(ssr)} Count: {str(loop)}',
                      f'J0 {str(l1)} J1 {str(l1b)}',
                      f'J2 {str(l2)} J3 {str(l2b)}',
                      f'J4 {str(l3)} J5 {str(l3b)}',)


        if sixchannel == 1:
            try:
                open_ = open(f'/home/{str(user)}/logs/log_{fcnt}.csv', 'a')
                open_.write(f'{cnt}, {ddate},{ttime},{l1}, {tstate}\n')
                open_.close()

            except FileNotFoundError:
                open_ = open(f'/home/{str(user)}/logs/log_{fcnt}.csv', 'rt')
                open_.write(f'{cnt}, {ddate},{ttime},{l1}, {tstate}\n')
                open_.close()
        elif sixchannel == 6:
            try:
                open_ = open(f'/home/{str(user)}/logs/log_{fcnt}.csv', 'a')
                open_.write(f'{cnt}, {ddate}, {ttime}, {l1}, {l1b}, {l2}, {l2b}, {l3}, {l3b}, {tstate}, {ssr}\n')
                open_.close()

            except FileNotFoundError:
                open_ = open(f'/home/{str(user)}/logs/log_{fcnt}.csv', 'rt')
                open_.write(f'{cnt}, {ddate}, {ttime}, {l1}, {l1b}, {l2}, {l2b}, {l3}, {l3b}, {tstate}, {ssr}\n')
                open_.close()
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    set_heater(False)

print('Complete')
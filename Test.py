import time
import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)        # << moved up here
GPIO.setup(5, GPIO.OUT)



while True:
    GPIO.output(5, GPIO.HIGH)
    input("HIGH")
    time.sleep(1)
    GPIO.output(5, GPIO.LOW)
    input("LOW")
    time.sleep(1)
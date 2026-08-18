import time
import board
import busio
import adafruit_mcp9600

i2c = busio.I2C(board.SCL, board.SDA)
mcp = adafruit_mcp9600.MCP9600(i2c, address=0x60)   # ← use 0x60

while True:
    print((mcp.ambient_temperature, mcp.temperature, mcp.delta_temperature))
    time.sleep(1)